from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import streamlit as st

from src.dashboard_stats import ringkasan
from src.lokasi import KOTA, gunung_terdekat
from src.var_service import get_all_volcanoes, get_var_by_code, get_var_fetched_at
from src.ven_service import get_data_period, get_ven_volcanoes
import plotly.io as pio

from tampilan import analisis, beranda, darurat, peta
from tampilan.gaya import footer, hero, pasang_gaya


st.set_page_config(page_title="MAGMARA", page_icon="🌋", layout="wide")


@st.cache_data
def muat_gunung():
    return get_all_volcanoes()


@st.cache_data
def muat_kode_ven():
    return {item["code_ga"] for item in get_ven_volcanoes()}


@st.cache_data
def muat_ringkasan(code):
    return ringkasan(code)


try:
    gunung_list = muat_gunung()
    ven_codes = muat_kode_ven()
    awal_data, akhir_data = get_data_period()
except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.stop()

LANGSUNG = "Tanpa kota"
nama_gunung = [g["nama"] for g in gunung_list]

# Pilihan dari klik peta diterapkan sebelum widget dibuat.
if "tunda_label" in st.session_state:
    st.session_state["pilih_terdekat"] = st.session_state.pop("tunda_label")
if "tunda_gunung" in st.session_state:
    st.session_state["pilih_kota"] = LANGSUNG
    st.session_state["pilih_gunung"] = st.session_state.pop("tunda_gunung")

with st.sidebar:
    st.markdown(
        '<div class="sb-merek"><div class="sb-logo">🌋</div><div>'
        '<div class="sb-nama">MAGMARA</div>'
        '<div class="sb-sub">Magma Nusantara</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sb-seksi">Menu</div>', unsafe_allow_html=True)
    halaman = st.radio(
        "Menu",
        [":material/home: Beranda", ":material/map: Peta",
         ":material/analytics: Analisis"],
        label_visibility="collapsed",
    )
    akhir_wib = akhir_data.tz_convert("Asia/Jakarta")
    var_waktu = get_var_fetched_at()
    umur_jam = (datetime.now(timezone.utc) - var_waktu).total_seconds() / 3600
    var_teks = f"{var_waktu.astimezone(ZoneInfo('Asia/Jakarta')):%d %b %Y %H.%M} WIB"
    if umur_jam > 24:
        var_teks += f" (sudah {int(umur_jam // 24)} hari lalu; cek MAGMA untuk yang terbaru)"
    st.markdown(
        f'<div class="sb-kartu"><span class="sb-titik"></span><b>Riwayat erupsi hingga {akhir_wib:%d %b %Y}</b>'
        f'<br>Status resmi diambil: {var_teks}'
        '<br>Sumber: MAGMA Indonesia, PVMBG. Bukan kanal peringatan resmi; '
        'rujuk selalu informasi resmi.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(darurat.kontak_html(), unsafe_allow_html=True)

pasang_gaya()
pio.templates["plotly"].layout.font = {"size": 14}
pio.templates.default = "plotly"

st.info(f"Mode arsip (snapshot): aplikasi tidak tersambung langsung ke API MAGMA. "
        f"Status resmi diambil {var_teks}; riwayat erupsi hingga {akhir_wib:%d %b %Y}. "
        "Sumber: MAGMA Indonesia, PVMBG. Bukan kanal peringatan resmi.", icon=":material/inventory_2:")

beranda_aktif = halaman.endswith("Beranda")
tgl = f"{akhir_wib:%d} {akhir_wib:%b %Y}"
if beranda_aktif:
    hero(tgl)

with st.container(key="barlokasi"):
    kolom_kota, kolom_gunung = st.columns(2)
    with kolom_kota:
        kota = st.selectbox("Pilih kabupaten/kotamu", [LANGSUNG] + list(KOTA), key="pilih_kota")
    jarak_km = None
    with kolom_gunung:
        if kota == LANGSUNG:
            nama_terpilih = st.selectbox(
                "Gunung api", nama_gunung, key="pilih_gunung",
                index=nama_gunung.index("Semeru") if "Semeru" in nama_gunung else 0,
            )
        else:
            pilihan = {f'{g["nama"]} ({g["jarak_km"]:.0f} km)': g
                       for g in gunung_terdekat(kota, gunung_list)}
            label = st.selectbox("Gunung api terdekat", list(pilihan), key="pilih_terdekat")
            nama_terpilih = pilihan[label]["nama"]
            jarak_km = pilihan[label]["jarak_km"]
if not beranda_aktif:
    st.markdown("<style>.st-key-barlokasi{margin:0 0 14px 0 !important;width:100% !important}</style>", unsafe_allow_html=True)

gunung = next(g for g in gunung_list if g["nama"] == nama_terpilih)
var_data = get_var_by_code(gunung["code"])

if halaman.endswith("Peta"):
    st.markdown("<style>.st-key-barlokasi{display:none}</style>", unsafe_allow_html=True)

ctx = {
    "gunung": gunung,
    "code": gunung["code"],
    "gunung_list": gunung_list,
    "ven_codes": ven_codes,
    "var_data": var_data,
    "laporan": (var_data or {}).get("laporan_terakhir") or {},
    "info": muat_ringkasan(gunung["code"]),
    "awal": awal_data,
    "akhir": akhir_data,
    "kota": None if kota == LANGSUNG else kota,
    "jarak_km": jarak_km,
}

if beranda_aktif:
    beranda.tampilkan(ctx)
elif halaman.endswith("Peta"):
    peta.tampilkan(ctx)
else:
    analisis.tampilkan(ctx)

footer(tgl)
