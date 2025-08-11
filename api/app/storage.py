import os, uuid, shutil
from fastapi import UploadFile
from .config import settings

def ensure_storage():
    os.makedirs(settings.STORAGE_DIR, exist_ok=True)

def save_upload(owner_id: int, file: UploadFile) -> tuple[str, int, str]:
    ensure_storage()
    ext = os.path.splitext(file.filename)[1]
    name = f"{owner_id}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(settings.STORAGE_DIR, name)
    size = 0
    with open(path, "wb") as out:
        while True:
            chunk = file.file.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
            size += len(chunk)
    return path, size, file.content_type or "application/octet-stream"

def remove_file(path: str):
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
