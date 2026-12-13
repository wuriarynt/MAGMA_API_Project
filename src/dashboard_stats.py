"""Ringkasan statistik deskriptif kejadian erupsi untuk dashboard.

Ini perbandingan sederhana jumlah kejadian 30 hari terakhir dengan seluruh
jendela 30 hari pada periode data. Model statistik lanjutan (Binomial Negatif,
selang kepercayaan) berada di modul analisis terpisah.
"""
import importlib

import pandas as pd

from src.ven_service import load_ven_data

MIN_KEJADIAN = 30

# Modul analisis lanjutan (dikerjakan terpisah). Dipasang otomatis jika src/analysis.py ada.
try:
    _analisis = importlib.import_module("src.analysis")
except ModuleNotFoundError as galat:
    if galat.name != "src.analysis":
        raise
    _analisis = None

KUNCI_LANJUTAN = {"kategori", "tingkat", "pesan", "lam", "ci_low", "ci_high"}


# Batas start_date/end_date API dihitung dalam UTC (dokumentasi MAGMA), sedangkan analisis
# memakai hari WIB. Unduhan 2025-01-01..2026-12-10 UTC setara 2025-01-01 07.00 .. 2026-12-11 06.59 WIB,
# sehingga hari WIB yang tercakup penuh adalah 2025-01-02 .. 2026-12-10.
AWAL_DATA = "2025-01-02"
AKHIR_DATA = "2026-12-10"   # samakan dengan END_DATE di download_ven_all.py


def rentang_data():
    """Rentang hari WIB yang tercakup penuh oleh unduhan."""
    return pd.Timestamp(AWAL_DATA), pd.Timestamp(AKHIR_DATA)


def hitungan_harian(code):
    """Jumlah kejadian per hari (WIB) untuk satu gunung api pada seluruh periode."""
    df = load_ven_data()
    awal, akhir = rentang_data()
    sub = df[(df["code_ga"].str.upper() == code.upper())
             & df["tanggal_wib"].between(awal, akhir)]
    harian = sub.groupby("tanggal_wib").size()
    indeks = pd.date_range(awal, akhir, freq="D")
    return harian.reindex(indeks, fill_value=0).astype(int)


def peringkat_blok(harian, panjang=30, min_blok=12):
    """Bandingkan 30 hari terakhir dengan blok 30 hari sebelumnya yang tidak tumpang tindih."""
    sekarang = int(harian.iloc[-panjang:].sum())
    acuan = harian.iloc[:-panjang].to_numpy()
    n = len(acuan) // panjang
    if n < min_blok:
        return None
    blok = acuan[len(acuan) - n * panjang:].reshape(n, panjang).sum(axis=1)
    kurang = int((blok < sekarang).sum())
    sama = int((blok == sekarang).sum())
    return {"n_blok": n, "lebih_rendah": kurang, "sama": sama,
            "persentil": (kurang + 0.5 * sama) / n * 100}


def ringkasan(code):
    """Ringkasan catatan VEN dan perbandingan 30 hari terakhir dengan blok 30 hari sebelumnya."""
    df = load_ven_data()
    sub = df[df["code_ga"].str.upper() == code.upper()]
    harian = hitungan_harian(code)

    total = int(harian.sum())
    terakhir_7 = int(harian.iloc[-7:].sum())
    terakhir_30 = int(harian.iloc[-30:].sum())
    rata_30 = float(harian.mean() * 30)
    parsial = bool(len(sub)) and bool(sub["data_parsial"].any())
    pr = peringkat_blok(harian) if total else None
    persentil = pr["persentil"] if pr else None

    tingkat = "netral"  # sengaja netral: perbandingan jumlah catatan, bukan penilaian bahaya
    if total == 0:
        kategori = "Tanpa catatan"
        pesan = "Tidak ada catatan erupsi gunung api ini pada periode data."
    elif parsial:
        kategori = "Data terbatas"
        pesan = ("Data erupsi gunung api ini tidak lengkap, sehingga belum dapat "
                 "dibandingkan dengan pola historis.")
    elif total < MIN_KEJADIAN or pr is None:
        kategori = "Data terbatas"
        pesan = (f"Catatan baru {total} kejadian atau riwayatnya terlalu pendek, "
                 "sehingga belum dapat dibandingkan dengan pola historis.")
    elif terakhir_30 == 0:
        kategori = "Tidak ada catatan"
        pesan = "Tidak ada catatan erupsi dalam 30 hari terakhir."
    else:
        if persentil < 25:
            kategori = "Di bawah biasanya"
        elif persentil < 75:
            kategori = "Dalam kisaran biasa"
        elif persentil < 90:
            kategori = "Di atas biasanya"
        else:
            kategori = "Jauh di atas biasanya"
        pesan = (f"{terakhir_30} catatan dalam 30 hari terakhir, lebih tinggi dari "
                 f"{pr['lebih_rendah']} dari {pr['n_blok']} periode 30 hari sebelumnya "
                 "(periode tidak tumpang tindih).")

    if len(sub):
        kejadian_terakhir = sub["waktu_utc"].max()
        tingkat_30 = sub[sub["tanggal_wib"] > harian.index[-30] - pd.Timedelta(days=1)]
        tingkat_tertinggi = tingkat_30["tingkat_aktivitas"].max() if len(tingkat_30) else None
    else:
        kejadian_terakhir, tingkat_tertinggi = None, None

    hasil = {
        "total": total, "terakhir_7": terakhir_7, "terakhir_30": terakhir_30,
        "rata_30": rata_30, "persentil": persentil, "kategori": kategori,
        "tingkat": tingkat, "pesan": pesan, "parsial": parsial,
        "kejadian_terakhir": kejadian_terakhir, "tingkat_tertinggi_30": tingkat_tertinggi,
        "lam": None, "ci_low": None, "ci_high": None, "analisis_galat": None,
    }

    if _analisis is not None and hasattr(_analisis, "ringkasan_lanjutan") and not parsial:
        try:
            tambahan = _analisis.ringkasan_lanjutan(code, harian)
            hasil.update({k: v for k, v in tambahan.items() if k in KUNCI_LANJUTAN})
        except Exception as galat:  # modul analisis tidak boleh merusak dashboard
            hasil["analisis_galat"] = str(galat)

    return hasil


def tren(code, rentang):
    """Deret waktu untuk grafik: (indeks, nilai, rata-rata periode, satuan)."""
    harian = hitungan_harian(code)

    if rentang == "7 Hari":
        deret = harian.iloc[-7:]
        rata, satuan = harian.mean(), "per hari"
    elif rentang == "30 Hari":
        deret = harian.iloc[-30:]
        rata, satuan = harian.mean(), "per hari"
    else:
        potongan = harian.iloc[-364:]
        mingguan = potongan.groupby(
            (pd.RangeIndex(len(potongan)) // 7)
        ).sum()
        tanggal_akhir = [
            potongan.index[min(i * 7 + 6, len(potongan) - 1)] for i in mingguan.index
        ]
        deret = pd.Series(mingguan.values, index=tanggal_akhir)
        rata, satuan = harian.mean() * 7, "per minggu"

    return deret, float(rata), satuan


def hitungan_per_gunung(tanggal_akhir, hari=30):
    """Jumlah kejadian per gunung api pada jendela `hari` hari yang berakhir di tanggal tertentu."""
    df = load_ven_data()
    akhir = pd.Timestamp(tanggal_akhir)
    jendela = (df["tanggal_wib"] > akhir - pd.Timedelta(days=hari)) & (
        df["tanggal_wib"] <= akhir
    )
    return df[jendela].groupby("code_ga").size()


def bulanan_per_tingkat(code):
    """Jumlah kejadian per bulan menurut tingkat aktivitas."""
    df = load_ven_data()
    sub = df[df["code_ga"].str.upper() == code.upper()].copy()
    if sub.empty:
        return pd.DataFrame()
    sub["bulan"] = sub["tanggal_wib"].dt.to_period("M").dt.to_timestamp()
    tabel = sub.pivot_table(
        index="bulan", columns="tingkat_aktivitas", values="id",
        aggfunc="count", fill_value=0,
    )
    semua = pd.date_range(
        pd.Timestamp(rentang_data()[0]).to_period("M").to_timestamp(),
        pd.Timestamp(rentang_data()[1]).to_period("M").to_timestamp(),
        freq="MS",
    )
    return tabel.reindex(semua, fill_value=0)


_PERINGKAT_TINGKAT = {"Level II (Waspada)": 2, "Level III (Siaga)": 3, "Level IV (Awas)": 4}


def mingguan_semua():
    """Hitungan erupsi per minggu untuk setiap gunung api yang punya catatan.

    Kolom: minggu (awal minggu), code_ga, nama, jumlah, tingkat (tingkat tertinggi pada minggu itu).
    Baris dengan jumlah 0 tetap ada agar animasi memiliki kerangka yang sama setiap minggu.
    """
    df = load_ven_data().copy()
    df["minggu"] = df["tanggal_wib"].dt.to_period("W-SUN").dt.start_time
    df["peringkat"] = df["tingkat_aktivitas"].map(_PERINGKAT_TINGKAT).fillna(2)

    agregat = df.groupby(["minggu", "code_ga"]).agg(
        jumlah=("id", "size"), peringkat=("peringkat", "max")
    )
    daftar_minggu = pd.date_range(df["minggu"].min(), df["minggu"].max(), freq="7D")
    kode = sorted(df["code_ga"].unique())
    penuh = pd.MultiIndex.from_product([daftar_minggu, kode], names=["minggu", "code_ga"])
    agregat = agregat.reindex(penuh)
    agregat["jumlah"] = agregat["jumlah"].fillna(0).astype(int)
    nama = df.drop_duplicates("code_ga").set_index("code_ga")["nama_gunung_api"]
    hasil = agregat.reset_index()
    hasil["nama"] = hasil["code_ga"].map(nama)
    balik = {2: "Level II (Waspada)", 3: "Level III (Siaga)", 4: "Level IV (Awas)"}
    hasil["tingkat"] = hasil["peringkat"].map(balik).fillna("Tidak ada erupsi")
    return hasil.drop(columns="peringkat")
