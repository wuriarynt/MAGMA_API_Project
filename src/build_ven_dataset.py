"""Menggabungkan unduhan VEN per gunung menjadi satu CSV untuk aplikasi dan analisis.

Jalankan dari folder proyek: python -m src.build_ven_dataset

Sumber:
- data/ven_all/ven_<KODE>.json : unduhan lengkap
- data/ven_all/ven_<KODE>.tmp  : unduhan belum selesai, dimasukkan sebagai data parsial
Keluaran: data/ven_all_combined.csv
"""
import ast
import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SUMBER = BASE_DIR / "data" / "ven_all"
KELUARAN = BASE_DIR / "data" / "ven_all_combined.csv"

KOLOM = [
    "id", "code_ga", "nama_gunung_api", "latitude", "longitude", "elevation",
    "local_date", "local_time", "local_datetime", "time_zone", "iso_datetime",
    "foto", "tingkat_aktivitas", "deskripsi_visual", "deskripsi_instrumental",
    "share_url", "data_parsial",
]


def _ke_objek(nilai):
    """Mengubah nilai berbentuk teks dict menjadi dict."""
    if isinstance(nilai, dict):
        return nilai
    if isinstance(nilai, str) and nilai.strip():
        try:
            return ast.literal_eval(nilai)
        except (ValueError, SyntaxError):
            return {}
    return {}


def _baca_berkas(berkas, parsial):
    isi = json.loads(berkas.read_text(encoding="utf-8"))
    catatan = isi["data"] if isinstance(isi, dict) else isi
    for item in catatan:
        item["data_parsial"] = parsial
    return catatan, isi if isinstance(isi, dict) else {}


def main():
    catatan_semua = []

    for berkas in sorted(SUMBER.glob("ven_*.json")):
        catatan, _ = _baca_berkas(berkas, parsial=False)
        catatan_semua.extend(catatan)
        print(f"{berkas.name}: {len(catatan)} kejadian (lengkap)")

    kode_lengkap = {berkas.stem.removeprefix("ven_") for berkas in SUMBER.glob("ven_*.json")}

    for berkas in sorted(SUMBER.glob("ven_*.tmp")):
        kode = berkas.stem.removeprefix("ven_")
        if kode in kode_lengkap:
            continue
        catatan, meta = _baca_berkas(berkas, parsial=True)
        catatan_semua.extend(catatan)
        print(
            f"{berkas.name}: {len(catatan)} dari {meta.get('total_data', '?')} "
            "kejadian (PARSIAL)"
        )

    if not catatan_semua:
        raise SystemExit("Tidak ada data VEN di folder sumber.")

    df = pd.DataFrame(catatan_semua)

    sebelum = len(df)
    df = df.drop_duplicates(subset="id").reset_index(drop=True)
    print(f"Duplikat berdasarkan id dibuang: {sebelum - len(df)}")

    deskripsi = df["deskripsi"].map(_ke_objek)
    df["deskripsi_visual"] = deskripsi.map(lambda x: x.get("visual", ""))
    df["deskripsi_instrumental"] = deskripsi.map(lambda x: x.get("instrumental", ""))
    df["share_url"] = df["share"].map(lambda x: _ke_objek(x).get("url", ""))

    df = df[KOLOM].sort_values(["code_ga", "iso_datetime"]).reset_index(drop=True)
    df.to_csv(KELUARAN, index=False, encoding="utf-8")

    print(f"\nTersimpan: {KELUARAN}")
    print(f"Total kejadian: {len(df)}")
    print(df.groupby("code_ga").size().sort_values(ascending=False).to_string())


if __name__ == "__main__":
    main()
