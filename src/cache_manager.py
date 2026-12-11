
import json
import hashlib
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone

CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _cache_path(endpoint, params=None):
    """Membuat nama file cache berdasarkan endpoint dan parameter."""

    payload = {
        "endpoint": endpoint,
        "params": params or {}
    }

    raw_key = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False
    )

    cache_key = hashlib.sha256(
        raw_key.encode("utf-8")
    ).hexdigest()

    return CACHE_DIR / f"{cache_key}.json"


def get_cached_data(endpoint, params=None, ttl_minutes=60):
    """Mengambil cache jika masih berlaku."""

    cache_file = _cache_path(endpoint, params)

    if not cache_file.exists():
        return None

    try:
        cached = json.loads(
            cache_file.read_text(encoding="utf-8")
        )

        cached_at = datetime.fromisoformat(cached["cached_at"])

        # Menyesuaikan cache lama yang belum memiliki zona waktu.
        if cached_at.tzinfo is None:
            cached_at = cached_at.astimezone()

        cached_at = cached_at.astimezone(timezone.utc)

        batas_waktu = datetime.now(timezone.utc) - timedelta(
            minutes=ttl_minutes
        )

        if cached_at < batas_waktu:
            return None

        return cached["data"]

    except (json.JSONDecodeError, KeyError, ValueError, OSError, TypeError):
        return None


def save_cached_data(endpoint, data, params=None):
    """Menyimpan respons API ke cache secara aman."""

    cache_file = _cache_path(endpoint, params)

    payload = {
        "cached_at": datetime.now(timezone.utc).isoformat(),
        "data": data
    }

    # Menulis ke file sementara terlebih dahulu.
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=CACHE_DIR,
        suffix=".tmp",
        delete=False
    ) as temp_file:
        json.dump(
            payload,
            temp_file,
            indent=4,
            ensure_ascii=False
        )
        temp_path = Path(temp_file.name)

    try:
        # Mengganti file cache setelah penulisan berhasil.
        temp_path.replace(cache_file)
    finally:
        # Membersihkan file sementara jika masih tersisa.
        temp_path.unlink(missing_ok=True)

    return cache_file
