"""Mengambil data tambahan MAGMA: statistik 30 hari dan kajian gempa bumi.

Jalankan dari folder proyek: python -m src.fetch_extra
Berhenti seketika pada error apa pun (tanpa percobaan ulang) agar tidak
memperpanjang blokir WAF. Hanya sedikit request: 1 statistik + beberapa halaman gempa.
"""
import json
import time
from pathlib import Path

from src.magma_client import get_data

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DELAY = 3
START_DATE = "2025-01-01"
END_DATE = "2026-12-13"


def simpan(nama, isi):
    tujuan = DATA_DIR / nama
    sementara = tujuan.with_suffix(".tmp")
    sementara.write_text(
        json.dumps(isi, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    sementara.replace(tujuan)
    print(f"Tersimpan: {tujuan}")


def ambil_statistik():
    print("Mengambil statistik 30 hari terakhir...")
    data = get_data("geohazard-dashboard/statistics", params={"period": 30})
    simpan("statistik_30hari.json", data)
    print(f"Hasil: {data}")


def ambil_gempa():
    print("Mengambil kajian gempa bumi...")
    semua = []
    halaman = 1
    terakhir = 1

    while halaman <= terakhir:
        time.sleep(DELAY)
        hasil = get_data(
            "earthquake-tsunami/filter",
            params={
                "start_date": START_DATE,
                "end_date": END_DATE,
                "search": "",
                "page": halaman,
            },
        )
        terakhir = hasil["meta"]["last_page"]
        semua.extend(hasil["data"])
        print(f"Halaman {halaman}/{terakhir} ({len(semua)} kajian)")
        halaman += 1

    simpan("gempa_data.json", semua)


if __name__ == "__main__":
    try:
        ambil_statistik()
        ambil_gempa()
        print("Selesai.")
    except Exception as error:
        print(f"\nBerhenti: {error}")
        print("Tidak ada percobaan ulang. Jangan jalankan ulang sebelum 30 menit.")
        raise SystemExit(1)
