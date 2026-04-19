from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings


settings = get_settings()


class FileService:
    def validate_upload(self, upload: UploadFile, file_size: int) -> None:
        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in settings.allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type. Allowed types: {', '.join(settings.allowed_extensions)}",
            )
        max_bytes = settings.max_upload_size_mb * 1024 * 1024
        if file_size > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File exceeds {settings.max_upload_size_mb} MB limit.",
            )

    def save_upload(self, upload: UploadFile, content: bytes) -> tuple[str, Path]:
        suffix = Path(upload.filename or "").suffix.lower()
        stored_filename = f"{uuid4()}{suffix}"
        destination = settings.uploads_dir / stored_filename
        destination.write_bytes(content)
        return stored_filename, destination

    def delete_upload(self, upload_path: str) -> None:
        path = Path(upload_path)
        if path.exists():
            path.unlink()
