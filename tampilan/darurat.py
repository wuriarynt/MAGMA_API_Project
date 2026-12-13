"""Panduan tindakan, kontak darurat, dan tombol bagikan ke WhatsApp."""
import os
from html import escape
from urllib.parse import quote

import streamlit as st

# Isi dengan alamat aplikasi setelah dipublikasikan (atau set variabel lingkungan KENALI_BUMI_URL).
APP_URL = os.getenv("KENALI_BUMI_URL", "")

KONTAK = [
    ("112", "Darurat nasional"),
    ("117", "BNPB (Pusdalops)"),
    ("115", "Basarnas"),
]

PANDUAN = {
    "Hujan abu": {
        "Sebelum": [
            "Siapkan masker (N95/KN95 lebih baik daripada masker kain) dan kacamata pelindung.",
            "Siapkan plastik atau terpal untuk menutup penampungan air dan makanan.",
            "Siapkan tas siaga: air minum, senter, power bank, obat pribadi, salinan dokumen penting.",
        ],
        "Saat": [
            "Tetap di dalam ruangan; tutup pintu, jendela, dan lubang ventilasi.",
            "Jika harus keluar, pakai masker, kacamata, dan pakaian lengan panjang. "
            "Tanpa masker, tutup hidung dan mulut dengan kain basah.",
            "Hindari berkendara: jarak pandang menurun, jalan licin, dan mesin dapat rusak.",
            "Tutup sumber air bersih dan lindungi hewan peliharaan.",
        ],
        "Sesudah": [
            "Bersihkan abu dari atap dengan hati-hati. Abu yang menumpuk, apalagi saat basah, berat dan dapat membuat atap runtuh.",
            "Percikkan sedikit air sebelum menyapu agar abu tidak beterbangan, dan pakai masker.",
            "Jangan membuang abu ke saluran air. Cuci bahan makanan, dan masak air sebelum diminum jika sumbernya tertutup abu.",
            "Segera ke fasilitas kesehatan bila sesak napas, batuk berat, atau mata sangat perih.",
        ],
    },
    "Awan panas": {
        "Sebelum": [
            "Kenali kawasan rawan dan radius yang tertulis di rekomendasi resmi (lihat bagian Zona dan Rekomendasi).",
            "Tentukan jalur dan titik evakuasi yang menjauhi lembah dan alur sungai, lalu sepakati titik temu keluarga.",
            "Jangan menunggu kondisi memburuk bila pemerintah daerah sudah meminta mengungsi.",
        ],
        "Saat": [
            "Awan panas bergerak sangat cepat dan sulit dihindari bila sudah terjadi. Karena itu evakuasi harus dilakukan saat ada imbauan, bukan setelahnya.",
            "Ikuti arahan petugas dan BPBD. Jangan kembali ke zona terlarang untuk mengambil barang atau ternak.",
            "Lindungi pernapasan dengan kain basah atau masker.",
        ],
        "Sesudah": [
            "Tetap di pengungsian sampai ada pernyataan resmi bahwa kawasan boleh dimasuki.",
            "Endapan material panas tetap berbahaya, dan awan panas susulan masih mungkin terjadi.",
        ],
    },
    "Lahar": {
        "Sebelum": [
            "Kenali sungai yang berhulu di gunung api; lahar mengalir lewat alur sungai.",
            "Hindari beraktivitas di alur sungai (termasuk menambang pasir) saat musim hujan.",
            "Ketahui titik tinggi terdekat yang jauh dari sungai.",
        ],
        "Saat": [
            "Jika hujan lebat turun di sekitar puncak, jauhi alur sungai walau di tempatmu cerah.",
            "Bila terdengar gemuruh atau air sungai tiba-tiba keruh dan naik, segera menuju tempat yang lebih tinggi, menjauhi sungai.",
            "Jangan menyeberangi jembatan atau alur yang sedang dialiri.",
        ],
        "Sesudah": [
            "Lahar dapat berulang setiap hujan deras; jangan kembali ke alur sungai.",
            "Waspadai jembatan dan tanggul yang rusak.",
        ],
    },
}


def kontak_html():
    baris = "".join(
        f'<a href="tel:{no}" style="display:inline-block;margin:3px 6px 3px 0;padding:5px 12px;'
        f'border-radius:999px;background:#fff;color:#0b1d3d;font-weight:700;text-decoration:none">'
        f'📞 {no}</a><span style="font-size:.8rem;opacity:.85">{escape(ket)}</span><br>'
        for no, ket in KONTAK
    )
    return ('<div class="sb-kartu"><b>🆘 Kontak darurat</b><br>' + baris +
            '<span style="font-size:.8rem;opacity:.85">Untuk BPBD daerahmu, lihat situs pemerintah daerah.</span></div>')


def ringkasan_wa(ctx):
    g, laporan = ctx["gunung"], ctx["laporan"]
    info = ctx["info"]
    baris = [
        f"*Gunung {g['nama']}*: Level {g['status_label']} (status resmi PVMBG)",
        f"Laporan resmi terakhir: {laporan.get('tanggal', 'tidak tersedia')}",
    ]
    if info["total"]:
        baris.append(f"Catatan erupsi: {info['terakhir_7']} dalam 7 hari, {info['terakhir_30']} dalam 30 hari terakhir.")
    if ctx.get("kota") and ctx.get("jarak_km") is not None:
        baris.append(f"Jarak ke {ctx['kota'].split(',')[0]}: sekitar {ctx['jarak_km']:.0f} km (garis lurus).")
    baris.append("Bukan peringatan resmi. Cek MAGMA Indonesia dan arahan BPBD setempat.")
    if APP_URL:
        baris.append(APP_URL)
    return "\n".join(baris)


def tombol_bagikan(ctx):
    st.link_button("📲 Bagikan ringkasan ke WhatsApp",
                   "https://wa.me/?text=" + quote(ringkasan_wa(ctx)))


def panduan(ctx):
    status = ctx["gunung"]["status_label"]
    if status in ("Siaga", "Awas"):
        st.warning(f"{ctx['gunung']['nama']} berstatus Level {status}. Kenali jalur evakuasi dan "
                   "titik kumpulmu sekarang, dan ikuti arahan BPBD.")
    st.markdown("#### Apa yang harus dilakukan?")
    st.caption("Panduan umum untuk bahaya gunung api. Arahan resmi PVMBG, BNPB, dan BPBD setempat "
               "selalu didahulukan.")
    bahaya = st.radio("Jenis bahaya", list(PANDUAN), horizontal=True, label_visibility="collapsed",
                      key="bahaya_panduan")
    kolom = st.columns(3)
    for k, tahap in zip(kolom, ("Sebelum", "Saat", "Sesudah")):
        with k.container(border=True, key=f"tahap_{tahap}"):
            st.markdown(f"**{tahap}**")
            st.markdown("\n".join(f"- {t}" for t in PANDUAN[bahaya][tahap]))
    st.markdown("#### Kontak darurat")
    st.markdown(" ".join(
        f'<a href="tel:{no}" style="display:inline-block;margin:2px 8px 2px 0;padding:8px 16px;'
        f'border-radius:999px;background:#0f6b73;color:#fff;font-weight:700;text-decoration:none">'
        f'📞 {no} · {escape(ket)}</a>' for no, ket in KONTAK
    ), unsafe_allow_html=True)
    tautan = ((ctx["var_data"] or {}).get("share") or {}).get("url")
    st.caption("Nomor BPBD berbeda tiap daerah; cari lewat situs pemerintah kabupaten/kotamu."
               + (f" Laporan resmi: {tautan}" if tautan else ""))
    tombol_bagikan(ctx)
