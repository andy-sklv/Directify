# Directify — прямые ссылки для Tilda

Дата сборки: 2025-08-11

## Быстрый старт (Ubuntu 24.04)

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-plugin
sudo usermod -aG docker $USER # перелогиньтесь
git clone <this zip unpack> directify && cd directify
cp .env.example .env
# Обязательно пропишите реальные домены и ключи ЮKassa, секреты
docker compose build
docker compose up -d

# Применить миграции БД
docker compose exec -T postgres psql -U ${POSTGRES_USER} -d ${POSTGRES_DB} -f /docker-entrypoint-initdb.d/migrations.sql || true
docker compose cp api/app/migrations.sql postgres:/docker-entrypoint-initdb.d/migrations.sql
docker compose exec -T postgres psql -U ${POSTGRES_USER} -d ${POSTGRES_DB} -f /docker-entrypoint-initdb.d/migrations.sql
```

## Домены

- Лендос: `PUBLIC_LANDING_DOMAIN`
- Приложение: `PUBLIC_APP_DOMAIN`
- Короткие ссылки: `PUBLIC_SHORT_DOMAIN` (например, `dl.example.com`)

## ЮKassa

- Запросите в личном кабинете включение автоплатежей (рекурренты).
- Заполните `YOOKASSA_SHOP_ID` и `YOOKASSA_SECRET_KEY`.
- Укажите URL вебхука: `https://{}PUBLIC_APP_DOMAIN/api/billing/webhook` и заголовок `X-Webhook-Secret: {}YOOKASSA_WEBHOOK_SECRET`.
- После первой оплаты с флагом `save_payment_method=true` метод оплаты сохранится и будет использоваться кроном для продления.

## Tilda

Вставляйте **прямую ссылку** вида `https://dl.example.com/d/<slug>` — браузер сразу начнёт скачивание (заголовок Content-Disposition: attachment).
