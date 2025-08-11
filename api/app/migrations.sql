-- Basic schema for Directify
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    trial_ends_at TIMESTAMP NULL,
    plan VARCHAR(16) DEFAULT 'lite',
    subscription_status VARCHAR(32) DEFAULT 'trial',
    yookassa_customer_id VARCHAR(128),
    yookassa_payment_method_id VARCHAR(128)
);
CREATE TABLE IF NOT EXISTS files (
    id SERIAL PRIMARY KEY,
    owner_id INTEGER REFERENCES users(id),
    filename VARCHAR(255),
    stored_path TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    mime_type VARCHAR(128),
    is_test BOOLEAN DEFAULT FALSE,
    expires_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_files_owner ON files(owner_id);
CREATE TABLE IF NOT EXISTS short_links (
    id SERIAL PRIMARY KEY,
    file_id INTEGER REFERENCES files(id),
    slug VARCHAR(16) UNIQUE NOT NULL,
    domain VARCHAR(255) NOT NULL
);
CREATE TABLE IF NOT EXISTS download_events (
    id SERIAL PRIMARY KEY,
    file_id INTEGER REFERENCES files(id),
    ts TIMESTAMP DEFAULT NOW(),
    ip VARCHAR(64),
    ua VARCHAR(255),
    referer VARCHAR(255)
);
CREATE INDEX IF NOT EXISTS idx_dl_file ON download_events(file_id);
CREATE TABLE IF NOT EXISTS domains (
    id SERIAL PRIMARY KEY,
    owner_id INTEGER REFERENCES users(id),
    host VARCHAR(255) UNIQUE NOT NULL,
    verified BOOLEAN DEFAULT FALSE,
    verify_token VARCHAR(64) NOT NULL
);
