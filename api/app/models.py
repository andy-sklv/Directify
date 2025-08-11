from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime, timedelta
from .database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    trial_ends_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    plan: Mapped[str] = mapped_column(String(16), default="lite")  # lite | pro
    subscription_status: Mapped[str] = mapped_column(String(32), default="trial")  # trial | active | past_due | canceled
    yookassa_customer_id: Mapped[str] = mapped_column(String(128), nullable=True)
    yookassa_payment_method_id: Mapped[str] = mapped_column(String(128), nullable=True)

    files = relationship("File", back_populates="owner")
    domains = relationship("Domain", back_populates="owner")

class File(Base):
    __tablename__ = "files"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    filename: Mapped[str] = mapped_column(String(255))
    stored_path: Mapped[str] = mapped_column(Text)  # absolute path inside STORAGE_DIR
    size_bytes: Mapped[int] = mapped_column(Integer)
    mime_type: Mapped[str] = mapped_column(String(128))
    is_test: Mapped[bool] = mapped_column(Boolean, default=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="files")
    short = relationship("ShortLink", back_populates="file", uselist=False)

class ShortLink(Base):
    __tablename__ = "short_links"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("files.id"), index=True)
    slug: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    domain: Mapped[str] = mapped_column(String(255))  # host to serve on

    file = relationship("File", back_populates="short")

class DownloadEvent(Base):
    __tablename__ = "download_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("files.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ip: Mapped[str] = mapped_column(String(64))
    ua: Mapped[str] = mapped_column(String(255))
    referer: Mapped[str] = mapped_column(String(255))

class Domain(Base):
    __tablename__ = "domains"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    host: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    verify_token: Mapped[str] = mapped_column(String(64), nullable=False)

    owner = relationship("User", back_populates="domains")
