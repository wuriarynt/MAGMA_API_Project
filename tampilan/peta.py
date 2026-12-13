import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard_stats import hitungan_per_gunung
from src.var_service import get_var_by_code
from tampilan.gaya import BIRU, WARNA_STATUS
from tampilan.komponen import peta_status


def _pilih_dari_peta(ctx, peristiwa):
    titik = (peristiwa or {}).get("selection", {}).get("points", [])
    if not titik or not titik[0].get("customdata"):
        return
    kode = titik[0]["customdata"][0]
    if kode == st.session_state.get("kode_peta_terakhir"):
        return
    st.session_state["kode_peta_terakhir"] = kode
    nama = next((g["nama"] for g in ctx["gunung_list"] if g["code"] == kode), None)
    if nama and kode != ctx["code"]:
        st.session_state["tunda_gunung"] = nama
        st.rerun()


def tampilkan(ctx):
    st.markdown("### Peta Erupsi")
    st.write(
        "Geser penanda waktu untuk melihat jumlah erupsi 30 hari sebelum tanggal yang dipilih. "
        "Ukuran lingkaran menunjukkan jumlah erupsi, warna menunjukkan status resmi saat data diambil (lihat waktu di sidebar)."
    )

    awal = (ctx["awal"].tz_convert("Asia/Jakarta").tz_localize(None).normalize()
            + pd.Timedelta(days=59)).date()
    akhir = ctx["akhir"].tz_convert("Asia/Jakarta").tz_localize(None).normalize().date()

    kol1, kol2 = st.columns([2, 1])
    with kol1:
        tanggal = st.slider("Tanggal akhir jendela 30 hari", min_value=awal, max_value=akhir,
                            value=akhir, format="DD MMM YYYY")
    with kol2:
        status_dipilih = st.multiselect(
            "Status resmi", ["Normal", "Waspada", "Siaga", "Awas"],
            default=["Normal", "Waspada", "Siaga", "Awas"],
        )

    jumlah = hitungan_per_gunung(tanggal, 30)
    daftar = [g for g in ctx["gunung_list"] if g["status_label"] in status_dipilih]

    sebelum = hitungan_per_gunung(pd.Timestamp(tanggal) - pd.Timedelta(days=30), 30)
    kini_total, lalu_total = int(jumlah.sum()), int(sebelum.sum())
    a, b, c = st.columns(3)
    a.metric("Erupsi tercatat, 30 hari", kini_total,
             delta=f"{kini_total - lalu_total:+d} dibanding 30 hari sebelumnya", delta_color="off")
    b.metric("Gunung yang erupsi", f"{int((jumlah > 0).sum())} gunung")
    c.metric("Berstatus Siaga atau Awas",
             f"{sum(g['status_label'] in ('Siaga', 'Awas') for g in ctx['gunung_list'])} gunung")

    with st.container(border=True):
        if daftar:
            peristiwa = st.plotly_chart(
                peta_status(daftar, terpilih=ctx["gunung"], ukuran=jumlah.to_dict(), tinggi=520, zoom_terpilih=4.2),
                width="stretch", key="peta_penuh", on_select="rerun", selection_mode="points",
            )
            st.caption("Klik sebuah gunung api untuk memilihnya, lalu buka Beranda untuk detailnya.")
            _pilih_dari_peta(ctx, peristiwa)
        else:
            st.info("Tidak ada gunung api yang sesuai dengan filter.")

    with st.container(border=True):
        st.markdown("#### Erupsi terbanyak")
        nama = {g["code"]: g["nama"] for g in ctx["gunung_list"]}
        status = {g["code"]: g["status_label"] for g in ctx["gunung_list"]}
        teratas = jumlah.sort_values(ascending=False).head(10)
        if teratas.empty:
            st.info("Tidak ada erupsi tercatat pada jendela ini.")
        else:
            urut = teratas.sort_values()
            fig = go.Figure(go.Bar(
                x=urut.values, y=[nama.get(c, c) for c in urut.index], orientation="h",
                marker_color=[WARNA_STATUS.get(status.get(c), BIRU) for c in urut.index],
                hovertemplate="%{y}: %{x} erupsi<extra></extra>",
            ))
            fig.update_layout(height=470, margin={"l": 0, "r": 0, "t": 10, "b": 0},
                              xaxis_title="Erupsi dalam 30 hari")
            st.plotly_chart(fig, width="stretch")
        st.caption("Data parsial (Ibu) ikut dihitung dan dapat tampak lebih rendah dari kenyataan.")

    st.markdown("#### Gunung yang Perlu Diperhatikan")
    st.write("Berisi gunung berstatus Siaga atau Awas, serta gunung yang erupsi pada 30 hari terpilih. "
             "Status mengikuti waktu pengambilan data, bukan tanggal pada penanda waktu.")
    urutan = {"Awas": 0, "Siaga": 1, "Waspada": 2, "Normal": 3}
    penting = [g for g in daftar
               if g["status_label"] in ("Siaga", "Awas") or jumlah.get(g["code"], 0) > 0]
    penting.sort(key=lambda g: (urutan.get(g["status_label"], 9), -int(jumlah.get(g["code"], 0))))
    baris = []
    for g in penting:
        var = get_var_by_code(g["code"]) or {}
        baris.append({
            "Gunung api": g["nama"] + (" (data parsial)" if g["nama"] == "Ibu" else ""),
            "Status resmi": g["status_label"],
            "Erupsi 30 hari": int(jumlah.get(g["code"], 0)),
            "30 hari sebelumnya": int(sebelum.get(g["code"], 0)),
            "Laporan resmi": (var.get("share") or {}).get("url"),
        })
    if baris:
        st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch", column_config={
            "Laporan resmi": st.column_config.LinkColumn(display_text="Baca rekomendasi")})
    else:
        st.info("Tidak ada gunung api yang sesuai dengan filter.")
    st.caption("Sumber: MAGMA Indonesia, PVMBG. Bukan kanal peringatan resmi.")
