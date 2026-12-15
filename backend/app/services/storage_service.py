import os
import tempfile
import uuid
from pathlib import Path

import boto3
from botocore.config import Config as BotoConfig

from app.core.config import settings
from app.core.exceptions import bad_request

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}


def _matches_magic_bytes(ext: str, data: bytes) -> bool:
    ext = ext.lower()
    if ext in {".jpg", ".jpeg"}:
        return data.startswith(b"\xff\xd8\xff")
    if ext == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if ext == ".webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if ext == ".pdf":
        return data.startswith(b"%PDF-")
    return False


def validate_upload(filename: str, data: bytes) -> str:
    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise bad_request(
            "ERR_INVALID_FILE_TYPE",
            f"Unsupported file extension '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )
    if not _matches_magic_bytes(ext, data):
        raise bad_request(
            "ERR_INVALID_FILE_SIGNATURE",
            f"File binary signature does not match extension '{ext}'. Spoofed uploads are rejected.",
        )
    return ext


class StorageService:
    def __init__(self) -> None:
        self._client = None
        base_dir = Path(tempfile.gettempdir()) / "hpms_storage"
        self._local_dir = base_dir
        try:
            self._local_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def _get_s3_client(self):
        if self._client is None:
            self._client = boto3.client(
                "s3",
                endpoint_url=settings.MINIO_ENDPOINT,
                aws_access_key_id=settings.MINIO_ACCESS_KEY,
                aws_secret_access_key=settings.MINIO_SECRET_KEY,
                region_name=settings.MINIO_REGION,
                config=BotoConfig(signature_version="s3v4"),
            )
        return self._client

    def put_object(self, folder: str, filename: str, data: bytes, content_type: str) -> str:
        ext = validate_upload(filename, data)
        key = f"{folder}/{uuid.uuid4().hex}{ext}"
        try:
            client = self._get_s3_client()
            try:
                client.head_bucket(Bucket=settings.MINIO_BUCKET)
            except Exception:
                client.create_bucket(Bucket=settings.MINIO_BUCKET)
            client.put_object(
                Bucket=settings.MINIO_BUCKET,
                Key=key,
                Body=data,
                ContentType=content_type,
            )
        except Exception:
            local_path = self._local_dir / key
            local_path.parent.mkdir(parents=True, exist_ok=True)
            local_path.write_bytes(data)
        return key

    def get_object(self, key: str) -> bytes:
        try:
            client = self._get_s3_client()
            resp = client.get_object(Bucket=settings.MINIO_BUCKET, Key=key)
            return resp["Body"].read()
        except Exception:
            local_path = self._local_dir / key
            if local_path.exists():
                return local_path.read_bytes()
            raise FileNotFoundError(f"Object not found: {key}")

    def generate_presigned_url(self, key: str, expires_seconds: int = 300) -> str:
        """Generate short-lived (default 5 min per NFR-SEC-009) AWS SigV4 presigned URL."""
        try:
            public_client = boto3.client(
                "s3",
                endpoint_url=settings.MINIO_PUBLIC_ENDPOINT,
                aws_access_key_id=settings.MINIO_ACCESS_KEY,
                aws_secret_access_key=settings.MINIO_SECRET_KEY,
                region_name=settings.MINIO_REGION,
                config=BotoConfig(signature_version="s3v4"),
            )
            return public_client.generate_presigned_url(
                "get_object",
                Params={"Bucket": settings.MINIO_BUCKET, "Key": key},
                ExpiresIn=expires_seconds,
            )
        except Exception:
            return f"/api/v1/documents/download?key={key}"

    def health_check(self) -> dict[str, str]:
        try:
            client = self._get_s3_client()
            client.list_buckets()
            return {"status": "UP", "endpoint": settings.MINIO_ENDPOINT}
        except Exception:
            return {"status": "LOCAL_FALLBACK", "endpoint": settings.LOCAL_STORAGE_DIR}


storage_service = StorageService()
