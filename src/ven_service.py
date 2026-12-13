from functools import lru_cache
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
VEN_FILE = BASE_DIR / "data" / "ven_all_combined.csv"


@lru_cache(maxsize=1)
def load_ven_data():
    """Membaca dataset VEN gabungan."""

    if not VEN_FILE.exists():
        raise FileNotFoundError(
            f"Dataset VEN tidak ditemukan: {VEN_FILE}"
        )

    df = pd.read_csv(VEN_FILE, parse_dates=["local_date", "local_datetime"])
    df["waktu_utc"] = pd.to_datetime(df["iso_datetime"], utc=True)
    df["tanggal_wib"] = (
        df["waktu_utc"].dt.tz_convert("Asia/Jakarta").dt.tz_localize(None).dt.normalize()
    )
    return df


def get_ven_volcanoes():
    """Mengambil daftar gunung api yang memiliki data VEN."""

    df = load_ven_data()

    return (
        df[["code_ga", "nama_gunung_api"]]
        .drop_duplicates()
        .sort_values("nama_gunung_api")
        .to_dict(orient="records")
    )


def get_ven_by_code(code):
    """Mengambil riwayat kejadian VEN berdasarkan kode gunung."""

    df = load_ven_data()

    result = df[df["code_ga"].str.upper() == code.upper()].copy()

    return result.sort_values(
        "local_datetime",
        ascending=False
    ).reset_index(drop=True)


def is_partial(code):
    """True jika data gunung ini hanya sebagian dari seluruh kejadian."""

    df = load_ven_data()
    sub = df[df["code_ga"].str.upper() == code.upper()]
    return bool(len(sub)) and bool(sub["data_parsial"].any())


def get_data_period():
    """Awal dan akhir periode unduhan (UTC), bukan waktu kejadian pertama/terakhir."""
    from src.dashboard_stats import rentang_data  # impor lokal agar tidak melingkar

    awal, akhir = rentang_data()

    def ke_utc(t):
        return pd.Timestamp(t).tz_localize("Asia/Jakarta").tz_convert("UTC")

    return ke_utc(awal), ke_utc(akhir + pd.Timedelta(hours=23, minutes=59))
