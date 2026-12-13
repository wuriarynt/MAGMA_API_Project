"""Halaman Analisis. Isi sebenarnya berasal dari src/analysis.py (dikerjakan Chindy).

Cara kerja: jika src/analysis.py memiliki fungsi tampilkan_analisis(ctx), fungsi itu
dipanggil di halaman ini. Jika belum ada, yang tampil hanya kerangka rencana analisis.
Lihat docs/PANDUAN_ANALISIS.md untuk kontrak lengkapnya.
"""
import importlib

import streamlit as st

try:
    _analisis = importlib.import_module("src.analysis")
except ModuleNotFoundError as galat:
    if galat.name != "src.analysis":
        raise
    _analisis = None

PANEL_RENCANA = [
    ("Estimasi laju kejadian", "Laju erupsi per hari atau per minggu beserta selang kepercayaan 95%."),
    ("Perbandingan 7 dan 30 hari terakhir", "Hitungan terkini dibandingkan dengan laju historis."),
    ("Pemeriksaan overdispersi", "Indeks dispersi dan pemilihan model Poisson atau Binomial Negatif."),
    ("Sebaran hitungan historis", "Distribusi jumlah kejadian per periode dan posisi periode terkini."),
]


def tampilkan(ctx):
    st.markdown(f"### Analisis {ctx['gunung']['nama']}")
    st.write("Ringkasan seberapa sering erupsi gunung ini tercatat dan bagaimana polanya dari waktu ke waktu.")

    if _analisis is not None and hasattr(_analisis, "tampilkan_analisis"):
        if ctx["info"]["analisis_galat"]:
            st.warning(f"Ringkasan lanjutan gagal dihitung: {ctx['info']['analisis_galat']}")
        _analisis.tampilkan_analisis(ctx)
        return

    st.info("Modul analisis belum terpasang. Bagian ini akan terisi otomatis setelah modul tersedia.")
    kolom = st.columns(2)
    for i, (judul, isi) in enumerate(PANEL_RENCANA):
        with kolom[i % 2]:
            st.markdown(
                f'<div class="slot"><h4>{judul}</h4><span class="kecil">{isi}</span><br>'
                '<span class="kecil">Menunggu modul analisis.</span></div>',
                unsafe_allow_html=True,
            )
