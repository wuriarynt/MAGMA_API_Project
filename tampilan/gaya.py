"""Gaya visual, banner, kartu, dan elemen kecil yang dipakai semua halaman."""
import base64
from pathlib import Path
from html import escape
from urllib.parse import quote

import streamlit as st

from src.penjelasan_awam import DISCLAIMER
from tampilan.lanskap import GELOMBANG, footer_svg, hero_svg

BIRU = "#253c96"
TEAL = "#253c96"
EMBER = "#f36b2e"
KRIM = "#c4e7e5"

WARNA_STATUS = {
    "Normal": "#2e9e5b",
    "Waspada": "#e6b800",
    "Siaga": "#e8731a",
    "Awas": "#c62828",
}
WARNA_TINGKAT_ERUPSI = {
    "Level II (Waspada)": "#e6b800",
    "Level III (Siaga)": "#e8731a",
    "Level IV (Awas)": "#c62828",
}
WARNA_RINGKASAN = {
    "baik": ("#e3f4ea", "#17623a"),
    "waspada": ("#fff3d6", "#7a5600"),
    "bahaya": ("#fde3e1", "#8f1d16"),
    "netral": ("#e8edf5", "#33445f"),
}

IKON_STATUS = {"Normal": "🟢", "Waspada": "🟡", "Siaga": "🟠", "Awas": "🔴"}

ARTI_STATUS = {
    "Normal": ("Tidak ada tanda peningkatan aktivitas yang berarti. Gunung api berada pada aktivitas dasar (Level I).", "baik"),
    "Waspada": ("Ada peningkatan aktivitas di atas normal (Level II). Tetap tenang, ikuti rekomendasi resmi, dan hindari wilayah yang dilarang.", "waspada"),
    "Siaga": ("Peningkatan aktivitas makin nyata dan cenderung menuju erupsi (Level III). Patuhi batas wilayah dan arahan pemerintah daerah.", "bahaya"),
    "Awas": ("Letusan akan atau sedang terjadi (Level IV). Ikuti arahan BPBD dan pemerintah daerah segera.", "bahaya"),
}

CSS = f"""
<style>

html {{ font-size: 17px; }}
html, body, .stApp, [class*="st-"] {{ font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif; }}
[data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
.stApp {{ background: {KRIM}; color: #1b2433; }}
h1, h2, h3, h4, .judul-seksi, .hero2 h1 {{ font-family: 'Fraunces', Georgia, serif !important; letter-spacing: -.01em; }}
.block-container {{ padding-top: 1.2rem; padding-bottom: 0; max-width: 100%; padding-left: 2.5rem; padding-right: 2.5rem; }}
header[data-testid="stHeader"] {{ background: transparent; }}

.stMarkdown p, .stMarkdown li, [data-testid="stMarkdownContainer"] p {{ font-size: 1.05rem; line-height: 1.65; }}
[data-testid="stCaptionContainer"] p {{ font-size: .95rem !important; opacity: .85; }}
[data-testid="stTabs"] button p {{ font-size: 1.05rem; font-weight: 600; }}
h3 {{ font-size: 1.6rem !important; }} h4 {{ font-size: 1.3rem !important; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background: linear-gradient(185deg, #19244e 0%, #1e2d66 55%, #253c96 100%); }}
section[data-testid="stSidebar"] * {{ color: #e8eefb; }}
section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,.15); }}
.sb-merek {{ display: flex; align-items: center; gap: 12px; margin: 6px 0 4px 2px; }}
.sb-logo {{
    width: 46px; height: 46px; border-radius: 13px; display: grid; place-items: center; font-size: 1.55rem;
    background: linear-gradient(135deg, #f59a1e, {EMBER}); box-shadow: 0 6px 16px rgba(232,83,26,.45);
}}
.sb-nama {{ font-size: 1.25rem; font-weight: 800; line-height: 1.1; color: #fff; font-family: 'Fraunces', serif; }}
.sb-sub {{ font-size: .88rem; opacity: .8; }}
.sb-seksi {{ font-size: .78rem; letter-spacing: .14em; text-transform: uppercase; opacity: .75; margin: 18px 0 8px 4px; font-weight: 700; }}
.sb-kartu {{
    background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.18); border-radius: 14px;
    padding: 12px 14px; font-size: .9rem; line-height: 1.5; margin-top: 14px;
}}
.sb-titik {{
    display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: #4ade80; margin-right: 7px;
    box-shadow: 0 0 0 0 rgba(74,222,128,.7);
}}
@keyframes siar {{ 70% {{ box-shadow: 0 0 0 8px rgba(74,222,128,0); }} 100% {{ box-shadow: 0 0 0 0 rgba(74,222,128,0); }} }}
section[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stRadio"]),
section[data-testid="stSidebar"] [data-testid="stRadio"] {{ width: 100% !important; }}
section[data-testid="stSidebar"] [data-testid="stRadioGroup"] {{ gap: 2px; width: 100%; }}
section[data-testid="stSidebar"] [data-testid="stRadioGroup"] > div {{ width: 100%; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] {{
    display: flex !important; width: 100% !important; box-sizing: border-box; padding: 11px 14px;
    border-radius: 13px; cursor: pointer; transition: background .15s ease, transform .15s ease;
}}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child {{ display: none; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] p {{ margin: 0; font-size: 1.1rem; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover {{ background: rgba(255,255,255,.13); transform: translateX(4px); }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] {{ background: #fff; box-shadow: 0 6px 18px rgba(0,0,0,.28); }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] * {{ color: #19244e !important; font-weight: 700; }}

/* Banner */
.hero2 {{
    position: relative; overflow: hidden; border-radius: 28px; height: 430px; color: #fff;
    box-shadow: 0 18px 40px rgba(11,29,61,.25);
}}
.hero2 .lanskap {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.hero2 .gelombang {{ position: absolute; left: 0; bottom: -1px; width: 100%; height: 80px; }}
.hero2-teks {{ position: absolute; left: 56px; top: 62px; max-width: 560px; z-index: 2; }}
.hero2 .eyebrow {{ font-size: .85rem; letter-spacing: .2em; font-weight: 700; opacity: .9; }}
.hero2 h1 {{ font-size: 3.7rem; line-height: 1.04; margin: 10px 0 14px 0; color: #fff; text-shadow: 0 4px 24px rgba(0,0,0,.35); }}
.hero2 p {{ font-size: 1.2rem; line-height: 1.55; margin: 0; opacity: .95; text-shadow: 0 2px 12px rgba(0,0,0,.4); }}
.hero2 .denyut {{
    display: inline-flex; align-items: center; gap: 8px; margin-top: 20px; padding: 7px 16px;
    border-radius: 999px; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.35);
    backdrop-filter: blur(6px); font-size: .95rem; font-weight: 600;
}}
.kop-kecil {{ margin-bottom: 4px; }}

/* Bilah lokasi */
.st-key-barlokasi {{
    position: relative; z-index: 5; background: #e9f6f5; border-radius: 22px; padding: 14px 22px 4px 22px;
    box-shadow: 0 14px 34px rgba(11,29,61,.18); margin: -52px 28px 8px 28px; width: calc(100% - 56px) !important;
}}
.st-key-barlokasi.sempit {{ margin: 0 0 12px 0; }}
.st-key-barlokasi label p {{ font-size: .85rem !important; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: {TEAL}; }}

/* Kartu dan tombol */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #e9f6f5; border: 1px solid #a5d5d2 !important; border-radius: 20px !important;
    box-shadow: 0 6px 20px rgba(60,40,10,.06);
}}
[data-testid="stMetric"] {{ background: #d8efed; border-radius: 14px; padding: 10px 14px; }}
[data-testid="stMetricLabel"] p {{ font-size: 1rem !important; }}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {{ font-size: 2rem !important; font-weight: 800; font-family: 'Fraunces', serif !important; }}
[data-testid="stMetricDelta"] * {{ font-size: .95rem !important; }}
.stButton button {{
    border-radius: 999px; background: {TEAL}; color: #fff; border: 0; font-weight: 700; padding: .45rem 1.2rem;
    transition: background .15s ease, transform .15s ease;
}}
.stButton button:hover {{ background: {EMBER}; color: #fff; transform: translateY(-2px); }}
.stButton button p {{ color: #fff !important; }}

/* Judul seksi */
.judul-seksi {{ font-size: 2.05rem; font-weight: 700; color: #19244e; line-height: 1.15; margin: 26px 0 6px 0; }}
.garis {{ display: block; width: 74px; height: 6px; border-radius: 6px; margin-top: 10px; background: linear-gradient(90deg, {TEAL}, #f59a1e); }}
.pengantar {{ max-width: 620px; opacity: .85; }}

/* Bulatan ringkasan */
.baris-bulat {{ display: flex; justify-content: space-between; gap: 12px; margin: 14px 0 4px 0; flex-wrap: wrap; }}
.bulat-item {{ text-align: center; flex: 1; min-width: 120px; }}
.bulat-item .bulat {{
    width: 78px; height: 78px; border-radius: 50%; margin: 0 auto 8px auto; display: grid; place-items: center;
    font-size: 1.9rem; color: #fff; box-shadow: 0 10px 20px rgba(15,107,115,.28);
    background: linear-gradient(145deg, #3551b8, {TEAL}); transition: transform .2s ease;
}}
.bulat-item:hover .bulat {{ transform: translateY(-4px) scale(1.05); }}
.bulat-item b {{ display: block; font-size: 1.7rem; font-family: 'Fraunces', serif; line-height: 1.1; }}
.bulat-item span {{ font-size: .92rem; opacity: .8; }}

/* Kartu foto */
.foto-kartu {{
    position: relative; height: 250px; border-radius: 20px; overflow: hidden; color: #fff; background-size: cover;
    background-position: center; background-color: #17304d; box-shadow: 0 10px 26px rgba(11,29,61,.2);
    transition: transform .2s ease, box-shadow .2s ease; margin-bottom: 8px;
}}
.foto-kartu:hover {{ transform: translateY(-5px); box-shadow: 0 18px 34px rgba(11,29,61,.3); }}
.foto-kartu .lencana {{
    position: absolute; top: 14px; left: 14px; padding: 5px 13px; border-radius: 999px; font-weight: 700;
    font-size: .88rem; box-shadow: 0 4px 12px rgba(0,0,0,.3); color: #fff;
}}
.foto-kartu .isi {{ position: absolute; left: 18px; right: 18px; bottom: 16px; }}
.foto-kartu .nm {{ font-family: 'Fraunces', serif; font-size: 1.5rem; font-weight: 700; text-shadow: 0 2px 10px rgba(0,0,0,.5); }}
.foto-kartu .sub {{ font-size: .93rem; opacity: .95; text-shadow: 0 2px 8px rgba(0,0,0,.6); line-height: 1.4; }}

.badge {{ display: inline-block; padding: 3px 14px; border-radius: 999px; font-weight: 600; font-size: .9rem; }}
.arti {{ border-radius: 14px; padding: 14px 16px; margin: 6px 0 12px 0; font-size: 1.02rem; }}
.kotak-ringkasan {{ border-radius: 12px; padding: 14px 16px; margin: 6px 0 10px 0; }}
.kotak-ringkasan b {{ font-size: 1.05rem; }}
.kecil {{ font-size: .92rem; opacity: .85; }}
.slot {{ border: 2px dashed #9db4d9; border-radius: 14px; padding: 18px 20px; background: rgba(31,78,153,.04); margin-bottom: 12px; }}
.slot h4 {{ margin: 0 0 4px 0; }}

/* Footer */
.footer-wrap {{ margin: 46px -2.5rem 0 -2.5rem; position: relative; }}
.footer-gunung {{ display: block; width: 100%; height: 70px; }}
.footer {{
    background: #19244e; color: #dbe9ee; padding: 30px 5rem 34px 5rem; display: grid;
    grid-template-columns: repeat(3, 1fr); gap: 30px; margin-top: -1px;
}}
.footer h5 {{ font-family: 'Fraunces', serif; font-size: 1.15rem; margin: 0 0 6px 0; color: #fff; }}
.footer p {{ margin: 0; font-size: .95rem; line-height: 1.55; opacity: .9; }}
.footer .ikon {{ font-size: 1.6rem; margin-bottom: 4px; }}
.footer-bawah {{ background: #121a3a; color: #9fb7c0; text-align: center; padding: 12px; font-size: .85rem; }}
@media (max-width: 800px) {{
    .hero2 {{ height: 470px; }} .hero2-teks {{ left: 24px; right: 24px; top: 40px; }} .hero2 h1 {{ font-size: 2.6rem; }}
    .footer {{ grid-template-columns: 1fr; padding: 24px 1.5rem; }} .footer-wrap {{ margin: 36px -1rem 0 -1rem; }}
    .st-key-barlokasi {{ margin: -40px 6px 8px 6px; width: calc(100% - 12px) !important; }}
}}
.st-key-barlokasi label p {{ font-size: 1.05rem !important; }}
.st-key-barlokasi [data-baseweb="select"] > div {{ min-height: 58px; font-size: 1.2rem; }}
.st-key-barlokasi {{ padding-bottom: 14px !important; }}
.angka-kartu {{ background:#d8efed; border-radius:14px; padding:10px 14px; margin-bottom:8px; }}
.angka-kartu b {{ font-size:2rem; font-family:'Fraunces',serif; }}
.angka-kartu small {{ font-size:1rem; margin-left:6px; }}
</style>
"""


def pasang_gaya():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(CSS_FONT, unsafe_allow_html=True)


def hero(info_data):
    """Banner utama dengan ilustrasi gunung api dan gelombang pemisah."""
    html = (
        '<div class="hero2">' + " ".join(hero_svg().split()) +
        '<div class="hero2-teks"><div class="eyebrow">MAGMA INDONESIA · PVMBG</div>'
        '<h1>MAGMARA</h1>'
        '<p>Pantau aktivitas gunung api di sekitarmu dan pahami artinya, agar lebih siap menghadapi bencana.</p>'
        f'<div class="denyut">🔥 Data erupsi hingga {info_data}</div></div>'
        + GELOMBANG + '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def judul_seksi(teks, pengantar=None):
    isi = f'<div class="judul-seksi">{teks}<span class="garis"></span></div>'
    if pengantar:
        isi += f'<p class="pengantar">{pengantar}</p>'
    st.markdown(isi, unsafe_allow_html=True)


def bulat_ringkasan(item):
    """Baris lingkaran ikon. `item` berisi tuple (ikon, angka, keterangan)."""
    isi = "".join(
        f'<div class="bulat-item"><div class="bulat">{ikon}</div><b>{angka}</b><span>{ket}</span></div>'
        for ikon, angka, ket in item
    )
    st.markdown(f'<div class="baris-bulat">{isi}</div>', unsafe_allow_html=True)


def kartu_foto(nama, status, foto, baris):
    warna = WARNA_STATUS.get(status, "#555")
    ikon = IKON_STATUS.get(status, "⚪")
    latar = "linear-gradient(180deg, rgba(8,20,40,.05) 25%, rgba(8,20,40,.88) 100%)"
    if foto:
        latar += f", url('{quote(foto, safe=':/?&=%#')}')"
    return (
        f'<div class="foto-kartu" style="background-image:{latar}">'
        f'<span class="lencana" style="background:{warna}">{ikon} Level {escape(status)}</span>'
        f'<div class="isi"><div class="nm">{escape(nama)}</div><div class="sub">{escape(baris)}</div></div></div>'
    )


def footer(akhir_teks):
    st.markdown(
        '<div class="footer-wrap">' + footer_svg() +
        '<div class="footer">'
        '<div><div class="ikon">🛰️</div><h5>Sumber data</h5><p>MAGMA Indonesia, PVMBG: Pusat Vulkanologi dan '
        'Mitigasi Bencana Geologi (PVMBG), Badan Geologi, Kementerian ESDM.</p></div>'
        f'<div><div class="ikon">🕒</div><h5>Pembaruan data</h5><p>Riwayat erupsi hingga {akhir_teks}. '
        'Status resmi sesuai waktu pengambilan data terakhir (lihat sidebar).</p></div>'
        '<div><div class="ikon">📢</div><h5>Bukan kanal peringatan resmi</h5><p>Untuk keputusan keselamatan, '
        'ikuti informasi resmi MAGMA Indonesia dan arahan BPBD setempat.</p></div></div>'
        f'<div class="footer-bawah">MAGMARA · MAGMA API Hackathon 2026<br>{DISCLAIMER}</div></div>',
        unsafe_allow_html=True,
    )


def badge(teks, tingkat):
    latar, huruf = WARNA_RINGKASAN[tingkat]
    return f'<span class="badge" style="background:{latar};color:{huruf}">{teks}</span>'


def _muat_font(keluarga, berkas, tebal):
    data = base64.b64encode((Path(__file__).parent / "fonts" / berkas).read_bytes()).decode()
    return (f"@font-face {{ font-family: '{keluarga}'; font-weight: {tebal}; "
            f"src: url(data:font/woff2;base64,{data}) format('woff2'); }}")


# Font lokal (lisensi OFL): Archivo Black untuk judul, Poppins untuk teks.
CSS_FONT = "<style>" + "".join([
    _muat_font("JudulMagmara", "archivo-black-latin-400-normal.woff2", 400),
    _muat_font("TeksMagmara", "poppins-latin-500-normal.woff2", 500),
    _muat_font("TeksMagmara", "poppins-latin-700-normal.woff2", 700),
]) + """
html, body, .stApp, .stApp p, .stApp li, .stApp label, .stApp button, .stApp input,
.stApp div, .stApp span:not([role="img"]):not([data-testid="stIconMaterial"]), .stApp small, .stApp a {
    font-family: 'TeksMagmara', sans-serif !important; }
.stApp p, .stApp li { font-size: .92rem; font-weight: 500; line-height: 1.65; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h1 *, .stApp h2 *, .stApp h3 *,
.stApp h4 *, .judul-seksi, .sb-nama, .angka-kartu b, [data-testid="stMetricValue"] * {
    font-family: 'JudulMagmara', sans-serif !important; font-weight: 400 !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .judul-seksi, .sb-nama {
    text-transform: uppercase; letter-spacing: .01em; }
.stApp span[role="img"][aria-label$=" icon"], .stApp [data-testid="stIconMaterial"] {
    font-family: 'Material Symbols Rounded' !important; text-transform: none; }
.stApp .foto-kartu .nm, .stApp .bulat-item b {
    font-family: 'JudulMagmara', sans-serif !important; font-weight: 400 !important; }
.stApp .foto-kartu .nm { text-transform: uppercase; }
.stApp.stApp.stApp.stApp h1, .stApp.stApp.stApp.stApp h2, .stApp.stApp.stApp.stApp h3, .stApp.stApp.stApp.stApp h4, .stApp.stApp.stApp.stApp h5, .stApp.stApp.stApp.stApp h1 *, .stApp.stApp.stApp.stApp h2 *, .stApp.stApp.stApp.stApp h3 *, .stApp.stApp.stApp.stApp h4 *,
.stApp.stApp.stApp.stApp .judul-seksi, .stApp.stApp.stApp.stApp .sb-nama, .stApp.stApp.stApp.stApp .foto-kartu .nm {
    font-family: 'JudulMagmara', sans-serif !important; font-weight: 400 !important; }
.stApp.stApp.stApp.stApp [data-testid="stMetricValue"], .stApp.stApp.stApp.stApp [data-testid="stMetricValue"] *,
.stApp.stApp.stApp.stApp .angka-kartu b, .stApp.stApp.stApp.stApp .bulat-item b {
    font-family: 'JudulMagmara', sans-serif !important; font-weight: 800 !important; }
.stApp [data-testid="stMetric"], .stApp .angka-kartu { border-left: 6px solid #f59a1e; }
.stApp h4 { border-bottom: 4px solid #f59a1e; padding-bottom: 6px !important; margin-bottom: 8px; }
.stApp [class*="st-key-tahap_"] { border-radius: 18px !important; padding: 14px 16px; }
.stApp .st-key-tahap_Sebelum { background: #e3e9fb !important; border-top: 6px solid #253c96 !important; }
.stApp .st-key-tahap_Saat { background: #fde6d8 !important; border-top: 6px solid #f36b2e !important; }
.stApp .st-key-tahap_Sesudah { background: #fdf0d3 !important; border-top: 6px solid #f59a1e !important; }
.stApp [data-testid="stExpander"] { background: #e9f6f5; border-radius: 14px; }
</style>"""
