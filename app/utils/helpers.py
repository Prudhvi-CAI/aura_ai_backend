import hashlib
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import UploadFile

from app.core.config import get_settings

settings = get_settings()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def sanitize_filename(filename: str) -> str:
    name = Path(filename).name
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    return name or "upload"


def save_upload(file: UploadFile, folder: str = "uploads") -> str:
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = sanitize_filename(file.filename or "upload")
    unique_name = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{hashlib.md5(filename.encode()).hexdigest()[:8]}_{filename}"
    destination = upload_dir / unique_name
    with destination.open("wb") as buffer:
        while chunk := file.file.read(1024 * 1024):
            buffer.write(chunk)
    return str(destination)


def to_camel_case(value: str) -> str:
    parts = re.split(r"[_\s-]+", value)
    return parts[0] + "".join(word.capitalize() for word in parts[1:]) if parts else value


def ensure_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {}
