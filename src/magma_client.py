import json
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

from src.config import MAGMA_APP_ID, MAGMA_SECRET_KEY
from src.cache_manager import get_cached_data, save_cached_data

BASE_URL = "https://vsi.esdm.go.id/data/api"
TOKEN_FILE = Path(__file__).resolve().parent.parent / ".token.json"

WIB = ZoneInfo("Asia/Jakarta")


def login_magma():
    """Login ke MAGMA API dan menyimpan token secara lokal."""

    url = f"{BASE_URL}/login/stakeholder"

    params = {
        "app_id": MAGMA_APP_ID,
        "secret_key": MAGMA_SECRET_KEY
    }

    response = requests.post(url, params=params, timeout=30)

    if response.status_code == 429:
        retry_after = response.headers.get("Retry-After", "tidak diketahui")
        raise RuntimeError(
            f"Batas login tercapai. Coba lagi setelah {retry_after} detik."
        )

    response.raise_for_status()

    result = response.json()

    if "token" not in result or "expired_at" not in result:
        raise ValueError("Respons login tidak memiliki token atau expired_at.")

    token_data = {
        "token": result["token"],
        "type": result.get("type", "Bearer"),
        "expired_at": result["expired_at"]
    }

    temp_file = TOKEN_FILE.with_suffix(".tmp")

    temp_file.write_text(
        json.dumps(token_data, indent=4),
        encoding="utf-8"
    )

    temp_file.replace(TOKEN_FILE)

    return token_data


def is_token_valid(token_data):
    """Memeriksa masa berlaku token berdasarkan ketentuan MAGMA."""

    try:
        expired_at = datetime.strptime(
            token_data["expired_at"],
            "%Y-%m-%d %H:%M:%S"
        ).replace(tzinfo=WIB)

        # Token berlaku sampai pukul 07.00 WIB hari berikutnya.
        batas_akhir = (
            expired_at.date() + timedelta(days=1)
        )

        batas_akhir = datetime.combine(
            batas_akhir,
            datetime.min.time(),
            tzinfo=WIB
        ) + timedelta(hours=7)

        return (
            bool(token_data.get("token"))
            and datetime.now(WIB) < batas_akhir
        )

    except (KeyError, ValueError, TypeError):
        return False



def get_token():
    """Menggunakan token tersimpan jika masih berlaku."""

    if not TOKEN_FILE.exists():
        raise RuntimeError(
            "File token tidak ditemukan. "
            "Login harus dilakukan secara manual setelah memastikan "
            "batas login MAGMA API."
        )

    try:
        token_data = json.loads(
            TOKEN_FILE.read_text(encoding="utf-8")
        )

    except (json.JSONDecodeError, OSError):
        raise RuntimeError(
            "File token tidak dapat dibaca. Periksa file .token.json."
        )

    if is_token_valid(token_data):
        return token_data["token"]

    raise RuntimeError(
        "Token tersimpan sudah kedaluwarsa. "
        "Pastikan batas login API sebelum melakukan login kembali."
    )

def get_data(endpoint, params=None, use_cache=False, ttl_minutes=60):
    """Mengambil data MAGMA API dengan dukungan cache."""

    if use_cache:
        cached_data = get_cached_data(
            endpoint,
            params,
            ttl_minutes
        )

        if cached_data is not None:
            print(f"Menggunakan cache: {endpoint}")
            return cached_data

    token = get_token()

    url = f"{BASE_URL}/v2/{endpoint.lstrip('/')}"

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=60
    )

    if response.status_code == 429:
        retry_after = response.headers.get("Retry-After", "tidak diketahui")
        raise RuntimeError(
            f"Rate limit API tercapai. Retry-After: {retry_after}"
        )

    if response.status_code == 401:
        raise RuntimeError(
            "HTTP 401: Token ditolak oleh API."
        )

    if response.status_code == 403:
        content_type = response.headers.get(
            "Content-Type",
            "tidak diketahui"
        )

        body_start = response.text[:500].lower()

        if (
            "text/html" in content_type.lower()
            or "request rejected" in body_start
        ):
            raise RuntimeError(
                "HTTP 403: Permintaan ditolak oleh sistem keamanan "
                "atau WAF MAGMA. "
                f"Content-Type: {content_type}. "
                "Periksa status akses melalui pengelola API."
            )

        raise RuntimeError(
            "HTTP 403: Akses ditolak oleh API. "
            f"Content-Type: {content_type}."
        )

    response.raise_for_status()

    data = response.json()

    if use_cache:
        save_cached_data(endpoint, data, params)

    return data