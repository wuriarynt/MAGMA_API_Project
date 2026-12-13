"""Halaman Analisis MAGMARA.

Angka: CSV hasil olahan tim analisis di data/analisis/ (jangan dihitung ulang di sini).
Teks bahasa awam: src/penjelasan_awam.py (ambang dan kalimat diubah di modul itu saja).
Susunan halaman berbentuk piramida: kesimpulan dulu, detail teknis belakangan.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from . import penjelasan_awam as pa

DATA = Path(__file__).resolve().parent.parent / "data" / "analisis"
FIGURES = DATA / "figures"

BIRU = "#253c96"
SOROT = "#f36b2e"
BULAN_SEBAGIAN = "#9db4d9"


@st.cache_data
def _muat():
    return pa.muat_data(DATA)


@st.cache_data
def _baca(nama):
    return pd.read_csv(DATA / f"{nama}.csv", encoding="utf-8-sig")


def _grafik(fig, judul_y, tinggi=320):
    fig.update_layout(height=tinggi, margin={"l": 0, "r": 0, "t": 10, "b": 0},
                      xaxis_title=None, yaxis_title=judul_y,
                      legend={"orientation": "h", "y": -0.2, "title": ""})
    st.plotly_chart(fig, width="stretch")


def _nama_bulan(periode):
    p = pd.Period(periode)
    return f"{pa.BULAN[p.month - 1]} {p.year}"


def _arsip_belum_lengkap(cov):
    tot, n = int(cov["total_katalog"]), int(cov["n_di_file_ven"])
    return tot > 0 and n > 0 and n / tot < pa.ARSIP_LENGKAP_MIN


# ---------------------------------------------------------------- bagian halaman
def _harian(kode):
    h = _baca("ven_harian_per_gunung")
    h = h[h["kode"] == kode].copy()
    h["tanggal"] = pd.to_datetime(h["tanggal"])
    return h.sort_values("tanggal")


def _grafik_bulanan(kode, ps, parsial, akhir_global):
    bulan = _baca("ven_bulanan")
    bulan = bulan[(bulan["kode"] == kode) & bulan["dalam_jendela_gunung"]].copy()
    if bulan.empty:
        return
    sebagian = set()
    if akhir_global.day < akhir_global.days_in_month:
        sebagian.add(akhir_global.strftime("%Y-%m"))
    awal = pd.to_datetime(ps["tanggal_awal"])
    if parsial and awal.day > 1:
        sebagian.add(awal.strftime("%Y-%m"))  # arsip parsial: hari-hari awal bulan belum ada
    bulan["Keterangan"] = np.where(bulan["periode"].isin(sebagian), "Bulan belum penuh", "Bulan penuh")
    penuh = bulan[bulan["Keterangan"] == "Bulan penuh"]
    if len(penuh) > 1:
        puncak = penuh.loc[penuh["jumlah_catatan"].idxmax()]
        st.subheader("Catatan Bulanan", anchor=False)
        st.write(f"Paling banyak pada **{_nama_bulan(puncak['periode'])}**: {pa.angka(puncak['jumlah_catatan'])} catatan erupsi.")
    else:
        st.subheader("Catatan Bulanan", anchor=False)
    fig = px.bar(bulan, x="periode", y="jumlah_catatan", color="Keterangan",
                 color_discrete_map={"Bulan penuh": BIRU, "Bulan belum penuh": BULAN_SEBAGIAN})
    fig.update_xaxes(type="category")
    _grafik(fig, "Catatan per bulan")
    if sebagian:
        nama = ", ".join(_nama_bulan(p) for p in sorted(sebagian))
        st.caption(f"Bulan berwarna pucat ({nama}) belum penuh datanya sehingga tidak ikut dibandingkan.")


def _kartu_angka(ps, parsial):
    k, n = int(ps["n_hari_ada_catatan"]), int(ps["n_hari_jendela"])
    kartu = [("Total catatan" + (" (parsial)" if parsial else ""), pa.angka(ps["total_catatan"]), "catatan"),
             ("Hari ada catatan", pa.angka(k), f"dari {pa.angka(n)} hari"),
             ("Rata-rata per hari", pa.angka(ps["rata2_per_hari"], 1), "catatan"),
             ("Puncak dalam sehari", pa.angka(ps["maks"]), "catatan")]
    for kolom, (judul, nilai, satuan) in zip(st.columns(4), kartu):
        kolom.markdown(f'<div class="angka-kartu">{judul}<br><b>{nilai}</b><small>{satuan}</small></div>',
                       unsafe_allow_html=True)
    st.caption(f"{pa.tgl(ps['tanggal_awal'])} sampai {pa.tgl(ps['tanggal_akhir'])}. "
               f"Puncak harian terjadi pada {pa.tgl(ps['tanggal_maks'])}.")


def _pola_catatan(harian, dist, acf):
    st.subheader("Pola Catatan", anchor=False)
    if dist is None or acf is None:
        st.write("Data gunung ini terlalu sedikit untuk dibaca polanya.")
        return
    di, r = float(dist["indeks_dispersi"]), float(acf["r_lag1"])
    kiri, kanan = st.columns(2)

    with kiri:
        st.metric("Indeks dispersi", pa.angka(di, 2))
        if di > 1.5:
            st.write("Jumlah catatan erupsi **sangat berbeda antar-hari**: ada hari dengan banyak catatan, ada hari dengan sedikit.")
        elif di >= 0.8:
            st.write("Jumlah catatan erupsi per hari naik turun **seperti kejadian acak**.")
        else:
            st.write("Jumlah catatan erupsi per hari **hampir sama** dari hari ke hari.")
        st.markdown("#### Sebaran Harian")
        x_h = harian["jumlah_catatan"]
        bawah, atas = x_h.quantile(0.25), x_h.quantile(0.75)
        st.write(f"Sekitar separuh hari atau lebih berisi **{bawah:.0f} sampai {atas:.0f} catatan**. "
                 "Makin tinggi batang, makin sering jumlah itu terjadi.")
        fig = go.Figure(go.Histogram(x=harian["jumlah_catatan"], xbins={"size": 1}, marker_color=BIRU,
                                     hovertemplate="%{x} catatan: %{y} hari<extra></extra>"))
        fig.update_xaxes(title="Catatan dalam sehari")
        fig.update_layout(height=280, bargap=0.1, margin={"l": 0, "r": 0, "t": 10, "b": 0},
                          yaxis_title="Banyak hari")
        st.plotly_chart(fig, width="stretch")

    with kanan:
        st.metric("Korelasi dengan hari sebelumnya", pa.angka(r, 2))
        if r >= 0.5:
            st.write("**Hubungan kuat**: jika hari ini catatan erupsinya banyak, besoknya biasanya juga banyak.")
        elif r >= 0.2:
            st.write("**Hubungan sedang**: jika hari ini catatan erupsinya banyak, besoknya agak cenderung banyak juga, tetapi tidak selalu.")
        elif r > -0.2:
            st.write("**Hampir tidak berhubungan**: jumlah kemarin tidak banyak memberi gambaran.")
        else:
            st.write("**Berlawanan**: hari dengan banyak catatan cenderung diikuti hari dengan sedikit catatan.")
        x = harian["jumlah_catatan"].reset_index(drop=True)
        jeda = list(range(1, min(15, len(x) - 2)))
        st.markdown("#### Pengaruh Hari Sebelumnya")
        st.write("Batang pertama membandingkan dengan 1 hari sebelumnya, batang kedua 2 hari, dan seterusnya. "
                 "Makin tinggi batang, makin mirip jumlah catatannya.")
        fig = go.Figure(go.Bar(x=jeda, y=[x.autocorr(j) for j in jeda], marker_color=BIRU,
                               hovertemplate="Jarak %{x} hari: %{y:.2f}<extra></extra>"))
        fig.update_xaxes(title="Jarak antar-hari")
        fig.update_layout(height=280, margin={"l": 0, "r": 0, "t": 10, "b": 0}, yaxis_title="Korelasi")
        st.plotly_chart(fig, width="stretch")


def _perbandingan(D, kode):
    ps, cov = D["ps"].copy(), D["cov"]
    ps["persen"] = ps["n_hari_ada_catatan"] / ps["n_hari_jendela"] * 100
    ps["label"] = [n + (" (arsip parsial)" if k in cov.index and _arsip_belum_lengkap(cov.loc[k]) else "")
                   for k, n in zip(ps.index, ps["nama"])]
    urut = ps.sort_values("persen")
    st.subheader("Seberapa Sering Tercatat", anchor=False)
    fig = go.Figure(go.Bar(
        x=urut["persen"], y=urut["label"], orientation="h",
        marker_color=[SOROT if k == kode else BIRU for k in urut.index],
        customdata=np.stack([urut["n_hari_ada_catatan"], urut["n_hari_jendela"]], axis=-1),
        hovertemplate="%{y}: %{x:.1f}% (%{customdata[0]} dari %{customdata[1]} hari)<extra></extra>"))
    fig.update_xaxes(range=[0, 100], ticksuffix="%")
    _grafik(fig, None, tinggi=max(260, 28 * len(urut)))
    st.caption("Periode pengamatan tiap gunung api berbeda (lihat tabel di bawah), jadi bandingkan dengan hati-hati. "
               "Gunung terpilih berwarna oranye.")

    st.subheader("Ringkasan Gunung", anchor=False)
    baris = []
    for k, r in D["ps"].iterrows():
        c = cov.loc[k]
        baris.append({
            "Gunung api": r["nama"], "Jumlah catatan VEN": int(r["total_catatan"]),
            "Periode": f"{pa.tgl(r['tanggal_awal'])} – {pa.tgl(r['tanggal_akhir'])}",
            "Kelengkapan arsip": pa.badge_kelengkapan(c)["teks"],
            "Kecukupan data": pa.badge_kecukupan(r)["teks"],
            "Pola": pa.badge_pola(r)["teks"]})
    tabel = pd.DataFrame(baris).sort_values("Jumlah catatan VEN", ascending=False)
    st.dataframe(tabel, hide_index=True, width="stretch")


def _keterbatasan_arsip(D):
    cov = D["cov"]
    kalimat = []
    for k, c in cov.iterrows():
        tot, n = int(c["total_katalog"]), int(c["n_di_file_ven"])
        if tot == 0 or n == tot:
            continue
        if _arsip_belum_lengkap(c):
            kalimat.append(f"{c['nama']}: {pa.angka(n)} dari {pa.angka(tot)} catatan katalog ({pa.angka(n / tot * 100)}%)")
        else:
            kalimat.append(f"{c['nama']}: selisih {pa.angka(tot - n)} catatan dari katalog")
    if kalimat:
        st.caption("Keterbatasan arsip: " + "; ".join(kalimat) + ". Angka dapat berubah saat arsip dilengkapi.")


def _unduhan(kode, harian):
    with st.container(border=True):
        st.subheader("Unduh Data", anchor=False)
        a, b = st.columns(2)
        csv = harian[["tanggal", "jumlah_catatan"]].assign(
            tanggal=lambda d: d["tanggal"].dt.strftime("%Y-%m-%d"))
        a.download_button("Unduh tabel harian (CSV)", csv.to_csv(index=False).encode("utf-8"),
                          file_name=f"ven_harian_{kode}.csv", mime="text/csv", key=f"unduh_csv_{kode}",
                          type="primary", icon=":material/table_view:", width="stretch")
        png = FIGURES / f"harian_{kode}.png"
        if png.exists():
            b.download_button("Unduh grafik harian (PNG)", png.read_bytes(), file_name=png.name,
                              mime="image/png", key=f"unduh_png_{kode}",
                              type="primary", icon=":material/image:", width="stretch")
        st.caption("Sumber: MAGMA Indonesia, PVMBG.")


# ---------------------------------------------------------------- halaman
def tampilkan_analisis(ctx):
    D = _muat()
    kode, nama = ctx["code"], ctx["gunung"]["nama"]
    if kode not in D["ps"].index:
        if kode in D["cov"].index:
            b = pa.badge_kelengkapan(D["cov"].loc[kode])
            st.markdown(pa.badge_html(b), unsafe_allow_html=True)
            st.write(f"Belum ada analisis untuk {nama}. {b['tooltip']}")
        else:
            st.write(f"Belum ada data VEN untuk {nama}.")
        _perbandingan(D, kode)
        _keterbatasan_arsip(D)
        st.caption(pa.DISCLAIMER)
        return

    ps, cov = D["ps"].loc[kode], D["cov"].loc[kode]
    dist = D["dist"].loc[kode] if kode in D["dist"].index else None
    acf = D["acf"].loc[kode] if kode in D["acf"].index else None
    parsial = _arsip_belum_lengkap(cov)

    harian = _harian(kode)
    lencana = [pa.badge_kelengkapan(cov), pa.badge_kecukupan(ps)]
    st.caption(" | ".join(b["teks"] for b in lencana))

    _unduhan(kode, harian)
    _kartu_angka(ps, parsial)
    _grafik_bulanan(kode, ps, parsial, D["akhir_global"])
    _pola_catatan(harian, dist, acf)

    st.divider()
    _perbandingan(D, kode)
    _keterbatasan_arsip(D)
    st.caption(pa.DISCLAIMER)


def ringkasan_lanjutan(code, harian, panjang=30, blok=14, n_boot=1000, seed=0):
    """Laju rata-rata historis per `panjang` hari beserta selang 95% (moving block bootstrap).

    Block bootstrap dipakai karena deret harian berautokorelasi dan overdispersi,
    sehingga selang Poisson biasa akan terlalu sempit.
    """
    x = harian.to_numpy(dtype=float)
    n = len(x)
    if n < 4 * panjang or x.sum() == 0:
        return {}
    rng = np.random.default_rng(seed)
    k = int(np.ceil(n / blok))
    awal = rng.integers(0, n - blok + 1, size=(n_boot, k))
    indeks = (awal[:, :, None] + np.arange(blok)).reshape(n_boot, -1)[:, :n]
    rata = x[indeks].mean(axis=1)
    lo, hi = np.percentile(rata * panjang, [2.5, 97.5])
    return {"lam": float(x.mean() * panjang), "ci_low": float(lo), "ci_high": float(hi)}
