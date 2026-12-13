import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
VAR_FILE = BASE_DIR / "data" / "var_data.json"
META_FILE = BASE_DIR / "data" / "var_meta.json"

STATUS_LABEL = {1: "Normal", 2: "Waspada", 3: "Siaga", 4: "Awas"}


@lru_cache(maxsize=1)
def load_var_data():
    """Membaca seluruh data VAR dari file JSON."""
    if not VAR_FILE.exists():
        raise FileNotFoundError(
            f"File VAR tidak ditemukan: {VAR_FILE}"
        )

    with open(VAR_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_all_volcanoes():
    """Mengambil daftar gunung api beserta koordinat."""
    data = load_var_data()

    hasil = []
    for item in data:
        gunung = item["gunung_api"]
        koordinat = gunung.get("koordinat") or {}
        hasil.append(
            {
                "code": gunung["code"],
                "nama": gunung["nama"],
                "status": gunung.get("status"),
                "status_label": STATUS_LABEL.get(gunung.get("status"), "Tidak diketahui"),
                "latitude": koordinat.get("latitude"),
                "longitude": koordinat.get("longitude"),
                "elevation": gunung.get("elevation"),
                "foto": ((item.get("laporan_terakhir") or {}).get("visual") or {}).get("foto"),
            }
        )
    return hasil


def get_var_by_code(code):
    """Mengambil laporan VAR berdasarkan kode gunung api."""
    for item in load_var_data():
        if item["gunung_api"]["code"].upper() == code.upper():
            return item

    return None


def get_latest_report_date():
    """Tanggal laporan VAR terbaru di seluruh data."""
    tanggal = [
        (item.get("laporan_terakhir") or {}).get("tanggal", "")
        for item in load_var_data()
    ]
    return max(tanggal) if tanggal else None


def get_var_fetched_at():
    """Waktu data VAR diambil dari API (UTC). Cadangan: waktu modifikasi berkas."""
    try:
        meta = json.loads(META_FILE.read_text(encoding="utf-8"))
        return datetime.fromisoformat(meta["fetched_at"]).astimezone(timezone.utc)
    except (OSError, ValueError, KeyError, TypeError):
        return datetime.fromtimestamp(VAR_FILE.stat().st_mtime, tz=timezone.utc)
