
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta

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
        batas_waktu = datetime.now() - timedelta(
            minutes=ttl_minutes
        )

        if cached_at < batas_waktu:
            return None

        return cached["data"]

    except (json.JSONDecodeError, KeyError, ValueError, OSError):
        return None


def save_cached_data(endpoint, data, params=None):
    """Menyimpan respons API ke cache."""

    cache_file = _cache_path(endpoint, params)

    payload = {
        "cached_at": datetime.now().isoformat(),
        "data": data
    }

    cache_file.write_text(
        json.dumps(payload, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    return cache_file