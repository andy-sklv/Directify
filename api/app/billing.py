from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid

from yookassa import Configuration, Payment
from yookassa.domain.common.user_agent import UserAgent
from .config import settings
from .database import get_db
from .models import User
from .schemas import SubscriptionCreateIn

Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_SECRET_KEY
Configuration.configure_user_agent(UserAgent("Directify", "1.0.0", "api"))

router = APIRouter(prefix="/billing", tags=["billing"])

PRICES = {
    ("month","lite"): settings.PRICE_MONTH_LITE,
    ("year","lite"): settings.PRICE_YEAR_LITE,
    ("month","pro"): settings.PRICE_MONTH_PRO,
    ("year","pro"): settings.PRICE_YEAR_PRO,
}

def trial_until():
    return datetime.utcnow() + timedelta(days=7)

@router.post("/create-subscription")
def create_subscription(body: SubscriptionCreateIn, request: Request, db: Session = Depends(get_db), user: User = Depends()):
    # user dependency injected via wrapper in main
    amount = PRICES[(body.period, body.tier)]
    idempotence_key = str(uuid.uuid4())
    desc = f"Directify {body.tier.upper()} {body.period} subscription"
    # Create a one-time payment with save_payment_method=true
    payment = Payment.create({
        "amount": {"value": f"{amount}.00", "currency": "RUB"},
        "capture": True,
        "confirmation": {"type": "redirect", "return_url": settings.YOOKASSA_RETURN_URL},
        "description": desc,
        "save_payment_method": True,
        "metadata": {
            "user_id": user.id,
            "period": body.period,
            "tier": body.tier
        }
    }, idempotence_key)
    return payment.confirmation.confirmation_url

@router.post("/webhook")
async def webhook(req: Request, db: Session = Depends(get_db)):
    if req.headers.get("X-Webhook-Secret") != settings.YOOKASSA_WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="invalid signature")
    payload = await req.json()
    obj = payload.get("object", {})
    event = payload.get("event")
    if event == "payment.succeeded":
        metadata = obj.get("metadata", {})
        user_id = metadata.get("user_id")
        period = metadata.get("period", "month")
        tier = metadata.get("tier", "lite")
        payment_method = obj.get("payment_method", {})
        pm_id = payment_method.get("id")
        if user_id:
            user = db.query(User).get(user_id)
            if user:
                user.subscription_status = "active"
                user.plan = tier
                if pm_id:
                    user.yookassa_payment_method_id = pm_id
                # Extend subscription
                now = datetime.utcnow()
                extend = timedelta(days=30) if period == "month" else timedelta(days=365)
                # reuse trial_ends_at as "paid until"
                user.trial_ends_at = (user.trial_ends_at or now) + extend if (user.trial_ends_at or now) > now else now + extend
                db.add(user); db.commit()
    elif event == "payment.canceled":
        pass
    return {"ok": True}

@router.post("/run-renewals")
def run_renewals(request: Request, db: Session = Depends(get_db)):
    # simple scheduler endpoint protected by token
    if request.headers.get("X-Cron-Token") != settings.CRON_INTERNAL_TOKEN:
        raise HTTPException(status_code=401, detail="not allowed")
    now = datetime.utcnow()
    due = db.query(User).filter(User.subscription_status=="active", User.trial_ends_at != None, User.trial_ends_at < now).all()
    for u in due:
        # charge same plan monthly by default if year wasn't set; for simplicity charge monthly
        tier = u.plan or "lite"
        amount = PRICES[("month", tier)]
        if not u.yookassa_payment_method_id:
            u.subscription_status = "past_due"
            db.add(u); db.commit()
            continue
        idempotence_key = str(uuid.uuid4())
        desc = f"Directify {tier.upper()} monthly renewal"
        p = Payment.create({
            "amount": {"value": f"{amount}.00", "currency": "RUB"},
            "capture": True,
            "payment_method_id": u.yookassa_payment_method_id,
            "description": desc,
            "metadata": {"user_id": u.id, "period": "month", "tier": tier}
        }, idempotence_key)
        if p.status == "succeeded":
            u.trial_ends_at = now + timedelta(days=30)
            u.subscription_status = "active"
        else:
            u.subscription_status = "past_due"
        db.add(u); db.commit()
    return {"processed": len(due)}
