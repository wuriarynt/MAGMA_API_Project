import streamlit as st

from src.dashboard_stats import mingguan_semua
from tampilan.komponen import peta_lini_masa


@st.cache_data
def _data():
    return mingguan_semua()


@st.cache_resource
def _figur(koordinat):
    mingguan = _data()
    return peta_lini_masa(mingguan[mingguan["code_ga"].isin(koordinat)], koordinat)


def tampilkan(ctx):
    st.write(
        "Tekan **Putar** untuk melihat erupsi gunung api di Indonesia pekan demi pekan sejak "
        "Januari 2025. Lingkaran muncul saat ada erupsi dan makin besar bila makin sering. "
        "Warna menunjukkan tingkat aktivitas tertinggi pada pekan itu."
    )
    mingguan = _data()
    koordinat = {g["code"]: (g["latitude"], g["longitude"]) for g in ctx["gunung_list"]
                 if g.get("latitude") is not None}
    mingguan = mingguan[mingguan["code_ga"].isin(koordinat)]

    total = int(mingguan["jumlah"].sum())
    sibuk = mingguan.groupby("minggu")["jumlah"].sum().idxmax()
    teratas = mingguan.groupby("nama")["jumlah"].sum().idxmax()
    c1, c2, c3 = st.columns(3)
    c1.metric("Erupsi tercatat", f"{total:,}".replace(",", "."))
    c2.metric("Pekan tersibuk", f"{sibuk:%d %b %Y}")
    c3.metric("Gunung api teraktif", teratas)

    with st.container(border=True):
        st.plotly_chart(_figur(koordinat), width="stretch")
    st.caption(
        "Data Gunung Ibu tidak lengkap (hanya 28 September sampai 10 Desember 2026), sehingga "
        "tampak sepi sebelum periode itu. Hanya gunung api dengan catatan erupsi yang tampil."
    )
