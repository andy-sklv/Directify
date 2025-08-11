from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, Response, PlainTextResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import os

from .config import settings
from .database import Base, engine, get_db
from . import models, schemas, auth, storage
from .utils import slug as gen_slug
from .billing import router as billing_router

app = FastAPI(title="Directify API", version="1.0.0")

origins = settings.CORS_ALLOW_ORIGINS or ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

# --------------- Auth ---------------
@app.post("/api/auth/register", response_model=schemas.UserOut)
def register(body: schemas.RegisterIn, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email==body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    u = models.User(
        email=body.email,
        password_hash=auth.hash_password(body.password),
        trial_ends_at=datetime.utcnow() + timedelta(days=7),
        subscription_status="trial",
        plan="lite"
    )
    db.add(u); db.commit(); db.refresh(u)
    return u

@app.post("/api/auth/login")
def login(body: schemas.LoginIn, db: Session = Depends(get_db)):
    u = db.query(models.User).filter(models.User.email==body.email).first()
    if not u or not auth.verify_password(body.password, u.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = auth.create_token(u)
    return {"token": token, "user": schemas.UserOut.model_validate(u).model_dump()}

def authed_user(request: Request, db: Session = Depends(get_db)) -> models.User:
    return auth.get_current_user(request, db)

# --------------- Files ---------------
@app.post("/api/files/upload", response_model=schemas.FileOut)
def upload(user: models.User = Depends(authed_user),
           upload: UploadFile = File(...),
           db: Session = Depends(get_db)):
    # size limits
    max_mb = settings.PLAN_PRO_MAX_MB if user.plan == "pro" else settings.PLAN_LITE_MAX_MB
    # test mode always allowed under TEST_FILE limit
    # save file to disk first to know size
    path, size, mime = storage.save_upload(user.id, upload)
    size_mb = size / (1024*1024)
    is_test = False
    expires_at = None
    # Check subscription status
    now = datetime.utcnow()
    if user.subscription_status in ["trial", "active"] and (not user.trial_ends_at or user.trial_ends_at > now):
        pass
    else:
        storage.remove_file(path)
        raise HTTPException(status_code=402, detail="Subscription inactive or expired")
    if size_mb > max_mb:
        storage.remove_file(path)
        raise HTTPException(status_code=400, detail=f"File too large for plan (>{max_mb}MB)")
    f = models.File(owner_id=user.id, filename=upload.filename, stored_path=path, size_bytes=size, mime_type=mime, is_test=is_test, expires_at=expires_at)
    db.add(f); db.commit(); db.refresh(f)
    # create short link on our short domain
    s = models.ShortLink(file_id=f.id, slug=gen_slug(), domain=settings.PUBLIC_SHORT_DOMAIN)
    db.add(s); db.commit()
    direct = f"https://{settings.PUBLIC_SHORT_DOMAIN}/d/{s.slug}"
    return schemas.FileOut(id=f.id, filename=f.filename, size_bytes=f.size_bytes, mime_type=f.mime_type, is_test=f.is_test, expires_at=f.expires_at, short_url=f"https://{s.domain}/s/{s.slug}", direct_url=direct)

# --------------- Test Mode (no auth) ---------------
@app.post("/api/test/upload", response_model=schemas.FileOut)
def test_upload(upload: UploadFile = File(...), db: Session = Depends(get_db)):
    path, size, mime = storage.save_upload(0, upload)
    size_mb = size / (1024*1024)
    if size_mb > settings.MAX_TEST_FILE_MB:
        storage.remove_file(path)
        raise HTTPException(status_code=400, detail=f"Test mode allows up to {settings.MAX_TEST_FILE_MB}MB")
    expires_at = datetime.utcnow() + timedelta(days=settings.TEST_FILE_TTL_DAYS)
    f = models.File(owner_id=0, filename=upload.filename, stored_path=path, size_bytes=size, mime_type=mime, is_test=True, expires_at=expires_at)
    db.add(f); db.commit(); db.refresh(f)
    s = models.ShortLink(file_id=f.id, slug=gen_slug(), domain=settings.PUBLIC_SHORT_DOMAIN)
    db.add(s); db.commit()
    return schemas.FileOut(id=f.id, filename=f.filename, size_bytes=f.size_bytes, mime_type=f.mime_type, is_test=True, expires_at=expires_at, short_url=f"https://{s.domain}/s/{s.slug}", direct_url=f"https://{settings.PUBLIC_SHORT_DOMAIN}/d/{s.slug}")

# --------------- Links & Downloads ---------------
@app.post("/api/links/create")
def create_short_link(body: schemas.CreateShortIn, user: models.User = Depends(authed_user), db: Session = Depends(get_db)):
    f = db.query(models.File).get(body.file_id)
    if not f or f.owner_id != user.id:
        raise HTTPException(status_code=404, detail="file not found")
    # choose domain
    domain = body.domain or settings.PUBLIC_SHORT_DOMAIN
    if domain != settings.PUBLIC_SHORT_DOMAIN:
        dom = db.query(models.Domain).filter(models.Domain.host==domain, models.Domain.owner_id==user.id, models.Domain.verified==True).first()
        if not dom:
            raise HTTPException(status_code=400, detail="domain not verified")
    # create new slug
    s = models.ShortLink(file_id=f.id, slug=gen_slug(), domain=domain)
    db.add(s); db.commit(); db.refresh(s)
    return {"short_url": f"https://{s.domain}/s/{s.slug}", "direct_url": f"https://{s.domain}/d/{s.slug}"}

@app.get("/s/{slug}")
def redirect_short(slug: str, db: Session = Depends(get_db)):
    s = db.query(models.ShortLink).filter(models.ShortLink.slug==slug).first()
    if not s: raise HTTPException(status_code=404, detail="Not found")
    return RedirectResponse(url=f"/d/{s.slug}", status_code=302)

@app.get("/d/{slug}")
def direct_download(slug: str, request: Request, db: Session = Depends(get_db)):
    s = db.query(models.ShortLink).filter(models.ShortLink.slug==slug).first()
    if not s: raise HTTPException(status_code=404, detail="Not found")
    f = db.query(models.File).get(s.file_id)
    if not f: raise HTTPException(status_code=404, detail="Not found")
    # expiry check for test files
    if f.expires_at and f.expires_at < datetime.utcnow():
        storage.remove_file(f.stored_path)
        raise HTTPException(status_code=410, detail="Expired")
    # log event
    ev = models.DownloadEvent(file_id=f.id, ip=request.client.host, ua=request.headers.get("user-agent",""), referer=request.headers.get("referer",""))
    db.add(ev); db.commit()
    filename = f.filename or os.path.basename(f.stored_path)
    # Force attachment
    resp = FileResponse(f.stored_path, media_type=f.mime_type, filename=filename)
    resp.headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    return resp

@app.get("/api/files/list", response_model=list[schemas.FileOut])
def list_files(user: models.User = Depends(authed_user), db: Session = Depends(get_db)):
    out = []
    files = db.query(models.File).filter(models.File.owner_id==user.id).order_by(models.File.id.desc()).all()
    for f in files:
        s = db.query(models.ShortLink).filter(models.ShortLink.file_id==f.id).first()
        short = f"https://{s.domain}/s/{s.slug}" if s else None
        direct = f"https://{settings.PUBLIC_SHORT_DOMAIN}/d/{s.slug}" if s else None
        out.append(schemas.FileOut(id=f.id, filename=f.filename, size_bytes=f.size_bytes, mime_type=f.mime_type, is_test=f.is_test, expires_at=f.expires_at, short_url=short, direct_url=direct))
    return out

# --------------- Domains ---------------
@app.get("/api/domains/check")
def domain_check(host: str, db: Session = Depends(get_db)):
    # used by Caddy on_demand_tls to allow cert issuance
    dom = db.query(models.Domain).filter(models.Domain.host==host, models.Domain.verified==True).first()
    return PlainTextResponse("ok" if dom else "deny")

@app.post("/api/domains/add", response_model=schemas.DomainOut)
def add_domain(host: str = Form(...), user: models.User = Depends(authed_user), db: Session = Depends(get_db)):
    import secrets
    token = secrets.token_hex(8)
    dom = models.Domain(owner_id=user.id, host=host, verify_token=token, verified=False)
    db.add(dom); db.commit(); db.refresh(dom)
    return schemas.DomainOut(host=host, verified=False, verify_token=token)

@app.post("/api/domains/verify", response_model=schemas.DomainOut)
def verify_domain(host: str = Form(...), token: str = Form(...), user: models.User = Depends(authed_user), db: Session = Depends(get_db)):
    # The user must create TXT record _directify.<host> with the token
    import dns.resolver
    try:
        answers = dns.resolver.resolve(f"_directify.{host}", "TXT", lifetime=3.0)
        txts = [b"".join(r.strings).decode() for r in answers]
    except Exception:
        txts = []
    dom = db.query(models.Domain).filter(models.Domain.host==host, models.Domain.owner_id==user.id).first()
    if not dom: raise HTTPException(status_code=404, detail="domain not found")
    if dom.verify_token in txts:
        dom.verified = True
        db.add(dom); db.commit(); db.refresh(dom)
    return schemas.DomainOut(host=dom.host, verified=dom.verified, verify_token=dom.verify_token)

# --------------- Stats ---------------
@app.get("/api/files/{file_id}/stats")
def file_stats(file_id: int, user: models.User = Depends(authed_user), db: Session = Depends(get_db)):
    f = db.query(models.File).get(file_id)
    if not f or f.owner_id != user.id:
        raise HTTPException(status_code=404, detail="not found")
    total = db.query(models.DownloadEvent).filter(models.DownloadEvent.file_id==file_id).count()
    today = datetime.utcnow().date()
    day = db.query(models.DownloadEvent).filter(models.DownloadEvent.file_id==file_id, models.DownloadEvent.ts >= datetime(today.year, today.month, today.day)).count()
    return {"total": total, "today": day}

# --------------- Billing ---------------
# Wrap create_subscription to have user dependency
@app.post("/api/billing/create-subscription")
def _create_sub(body: schemas.SubscriptionCreateIn, user: models.User = Depends(authed_user), db: Session = Depends(get_db), request: Request = None):
    from .billing import create_subscription as inner
    return inner(body, request, db, user)

app.include_router(billing_router, prefix="/api")

@app.get("/api/healthz")
def healthz():
    return {"ok": True, "ts": datetime.utcnow().isoformat()}
