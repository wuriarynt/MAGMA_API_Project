"""Grafik yang dipakai lebih dari satu halaman."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.dashboard_stats import bulanan_per_tingkat, hitungan_harian
from src.zona import lingkaran
from tampilan.gaya import BIRU, WARNA_STATUS, WARNA_TINGKAT_ERUPSI


def peta_status(gunung_list, terpilih=None, ukuran=None, tinggi=380, zoom_terpilih=5.2):
    """Peta gunung api. `ukuran` (dict kode -> nilai) mengatur besar penanda."""
    df = pd.DataFrame(gunung_list).dropna(subset=["latitude", "longitude"]).copy()
    if ukuran is not None:
        df["kejadian"] = df["code"].map(ukuran).fillna(0)
        df["besar"] = 4 + np.sqrt(df["kejadian"]) * 3.0
    else:
        df["kejadian"] = 0
        df["besar"] = 1

    fig = px.scatter_map(
        df, lat="latitude", lon="longitude", color="status_label",
        size="besar" if ukuran is not None else None, size_max=30,
        color_discrete_map=WARNA_STATUS,
        category_orders={"status_label": ["Normal", "Waspada", "Siaga", "Awas"]},
        hover_name="nama", custom_data=["code"],
        hover_data={"status_label": True, "kejadian": ukuran is not None,
                    "latitude": False, "longitude": False, "besar": False},
        labels={"status_label": "Status", "kejadian": "Erupsi"},
    )
    if ukuran is None:
        fig.update_traces(marker={"size": 11})
    if terpilih and terpilih.get("latitude") is not None:
        fig.add_trace(go.Scattermap(
            lat=[terpilih["latitude"]], lon=[terpilih["longitude"]], mode="markers",
            marker={"size": 38, "color": BIRU, "opacity": 0.28},
            hoverinfo="skip", showlegend=False,
        ))
        pusat, zoom = {"lat": terpilih["latitude"], "lon": terpilih["longitude"]}, zoom_terpilih
    else:
        pusat, zoom = {"lat": -2.5, "lon": 118.0}, 3.6
    fig.update_layout(
        map_style="open-street-map", map_center=pusat, map_zoom=zoom, height=tinggi,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        legend={"title": "Status", "orientation": "h", "y": 1.0, "x": 0},
    )
    return fig


def grafik_tren(deret, rata, satuan):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=deret.index, y=deret.values, mode="lines+markers", name="Jumlah kejadian",
        line={"color": BIRU, "width": 2.5, "shape": "spline", "smoothing": 0.5},
        fill="tozeroy", fillcolor="rgba(31,78,153,.12)",
    ))
    fig.add_trace(go.Scatter(
        x=[deret.index.min(), deret.index.max()], y=[rata, rata], mode="lines",
        name="Rata-rata periode data", line={"color": "#8a94a6", "dash": "dash"},
    ))
    fig.update_layout(
        height=300, margin={"l": 0, "r": 0, "t": 10, "b": 0},
        yaxis_title=f"Kejadian {satuan}", legend={"orientation": "h", "y": -0.2},
        hovermode="x unified",
    )
    return fig


def grafik_bulanan(code):
    tabel = bulanan_per_tingkat(code)
    if tabel.empty:
        return None
    fig = go.Figure()
    for tingkat in tabel.columns:
        fig.add_trace(go.Bar(
            x=tabel.index, y=tabel[tingkat], name=tingkat,
            marker_color=WARNA_TINGKAT_ERUPSI.get(tingkat, "#888"),
        ))
    fig.update_layout(
        barmode="stack", height=300, margin={"l": 0, "r": 0, "t": 10, "b": 0},
        yaxis_title="Kejadian per bulan", legend={"orientation": "h", "y": -0.2},
        hovermode="x unified",
    )
    return fig


def kalender_aktivitas(code):
    """Peta panas harian 52 minggu terakhir (baris: hari, kolom: minggu)."""
    harian = hitungan_harian(code).iloc[-364:]
    awal = harian.index[0]
    awal_senin = awal - pd.Timedelta(days=awal.weekday())
    jumlah_minggu = (harian.index[-1] - awal_senin).days // 7 + 1
    z = np.full((7, jumlah_minggu), np.nan)
    teks = np.full((7, jumlah_minggu), "", dtype=object)
    for tanggal, nilai in harian.items():
        minggu = (tanggal - awal_senin).days // 7
        z[tanggal.weekday(), minggu] = nilai
        teks[tanggal.weekday(), minggu] = f"{tanggal:%d %b %Y}: {nilai} kejadian"
    sumbu_x = [awal_senin + pd.Timedelta(weeks=i) for i in range(jumlah_minggu)]
    fig = go.Figure(go.Heatmap(
        z=z, x=sumbu_x, y=["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"],
        text=teks, hoverinfo="text", xgap=3, ygap=3,
        colorscale=[[0, "#eef3fb"], [0.25, "#a9c4ee"], [0.6, "#4b82d6"], [1, "#0f2547"]],
        colorbar={"title": "Kejadian"}, showscale=True,
    ))
    fig.update_layout(
        height=230, margin={"l": 0, "r": 0, "t": 10, "b": 0},
        yaxis={"autorange": "reversed"},
    )
    return fig


WARNA_ZONA = ["#c62828", "#e8731a", "#e6b800"]


def peta_zona(gunung, radius_list, lokasi=None, fokus="zona", tinggi=430):
    """Peta sekitar gunung api dengan lingkaran radius dari rekomendasi resmi dan lokasi pengguna."""
    fig = go.Figure()
    lat, lon = gunung["latitude"], gunung["longitude"]
    for i, km in enumerate(sorted(radius_list, reverse=True)):
        lats, lons = lingkaran(lat, lon, km)
        warna = WARNA_ZONA[min(i, len(WARNA_ZONA) - 1)]
        fig.add_trace(go.Scattermap(
            lat=lats, lon=lons, mode="lines", fill="toself", fillcolor=_rgba(warna, 0.18),
            line={"color": warna, "width": 2}, name=f"Radius {km:g} km", hoverinfo="name",
        ))
    fig.add_trace(go.Scattermap(
        lat=[lat], lon=[lon], mode="markers+text", text=[gunung["nama"]], textposition="top center",
        marker={"size": 16, "color": WARNA_STATUS.get(gunung["status_label"], BIRU)},
        name=gunung["nama"], hoverinfo="name",
    ))
    radius_maks = max(radius_list) if radius_list else 5
    pusat = {"lat": lat, "lon": lon}
    lebar_km = radius_maks * 5
    if lokasi and fokus == "lokasi":
        fig.add_trace(go.Scattermap(
            lat=[lokasi["lat"], lat], lon=[lokasi["lon"], lon], mode="lines",
            line={"color": BIRU, "width": 2}, hoverinfo="skip", showlegend=False,
        ))
        fig.add_trace(go.Scattermap(
            lat=[lokasi["lat"]], lon=[lokasi["lon"]], mode="markers+text", text=[lokasi["nama"]],
            textposition="bottom center", marker={"size": 15, "color": BIRU},
            name="Kota pilihan", hoverinfo="name",
        ))
        lebar_km = 2.6 * max(lokasi["jarak_km"], radius_maks)
        pusat = {"lat": (lat + lokasi["lat"]) / 2, "lon": (lon + lokasi["lon"]) / 2}
    zoom = float(max(4.5, min(12.5, np.log2(70444 / lebar_km))))
    fig.update_layout(
        map_style="open-street-map", map_center=pusat, map_zoom=zoom,
        height=tinggi, margin={"l": 0, "r": 0, "t": 0, "b": 0},
        legend={"orientation": "h", "y": 1.02, "x": 0},
    )
    return fig


def _rgba(hex_warna, alpha):
    h = hex_warna.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


WARNA_LINI_MASA = {
    "Level II (Waspada)": "#e6b800",
    "Level III (Siaga)": "#e8731a",
    "Level IV (Awas)": "#c62828",
    "Tidak ada erupsi": "#c9d1de",
}


def peta_lini_masa(mingguan, koordinat):
    """Animasi peta: erupsi per minggu. `koordinat` memetakan kode gunung ke (lat, lon)."""
    df = mingguan.copy()
    df["latitude"] = df["code_ga"].map(lambda c: koordinat[c][0])
    df["longitude"] = df["code_ga"].map(lambda c: koordinat[c][1])
    df["label"] = df["minggu"].dt.strftime("%d %b %Y")
    df["ukuran"] = np.sqrt(df["jumlah"]) * 4
    fig = px.scatter_map(
        df, lat="latitude", lon="longitude", size="ukuran", size_max=48, color="tingkat",
        color_discrete_map=WARNA_LINI_MASA,
        category_orders={"tingkat": list(WARNA_LINI_MASA)},
        animation_frame="label", hover_name="nama",
        hover_data={"jumlah": True, "tingkat": True, "ukuran": False, "latitude": False,
                    "longitude": False, "label": False},
        labels={"jumlah": "Erupsi pekan ini", "tingkat": "Tingkat tertinggi"},
    )
    fig.update_layout(
        map_style="open-street-map", map_center={"lat": -4.5, "lon": 120.0}, map_zoom=3.7,
        height=560, margin={"l": 0, "r": 0, "t": 0, "b": 0},
        legend={"orientation": "h", "y": 1.02, "x": 0, "title": ""},
    )
    if fig.layout.updatemenus:
        fig.layout.updatemenus[0].x = 0.02
        fig.layout.updatemenus[0].y = 0.02
        tombol = fig.layout.updatemenus[0].buttons
        tombol[0].label = "▶ Putar"
        if len(tombol) > 1:
            tombol[1].label = "⏸ Jeda"
    if fig.layout.sliders:
        fig.layout.sliders[0].currentvalue.prefix = "Pekan mulai "
    unik = df.drop_duplicates("code_ga")
    fig.add_trace(go.Scattermap(
        lat=unik["latitude"], lon=unik["longitude"], mode="markers", text=unik["nama"],
        marker={"size": 5, "color": "#8a94a6"}, name="Gunung api dengan catatan erupsi",
        hoverinfo="text",
    ))
    return fig


def peta_nusantara(gunung_list, jumlah, terpilih=None, tinggi=440):
    """Peta bergaya ilustrasi: gunung api berwarna menurut status, besar menurut erupsi 30 hari."""
    df = pd.DataFrame(gunung_list).dropna(subset=["latitude", "longitude"]).copy()
    df["n"] = df["code"].map(jumlah).fillna(0).astype(int)
    fig = go.Figure()
    for status in ["Normal", "Waspada", "Siaga", "Awas"]:
        d = df[df["status_label"] == status]
        if d.empty:
            continue
        fig.add_trace(go.Scattergeo(
            lat=d["latitude"], lon=d["longitude"], mode="markers", name=status,
            text=d["nama"], customdata=d[["code", "n"]].to_numpy(),
            marker={"size": 10 + np.sqrt(d["n"]) * 1.8, "color": WARNA_STATUS[status], "opacity": 0.95,
                    "line": {"color": "#ffffff", "width": 1.6}},
            hovertemplate="<b>%{text}</b><br>Status " + status
            + "<br>%{customdata[1]} pemberitahuan erupsi (30 hari)<extra></extra>",
        ))
    if terpilih and terpilih.get("latitude") is not None:
        fig.add_trace(go.Scattergeo(
            lat=[terpilih["latitude"]], lon=[terpilih["longitude"]], mode="markers",
            marker={"size": 34, "color": "rgba(232,83,26,0.15)", "line": {"color": "#e8531a", "width": 3}},
            hoverinfo="skip", showlegend=False,
        ))
    fig.update_geos(
        projection_type="mercator", lataxis_range=[-11.8, 7.2], lonaxis_range=[94, 142],
        showland=True, landcolor="#cfe5df", showocean=True, oceancolor="#eaf3f6",
        showcountries=True, countrycolor="#ffffff", coastlinecolor="#7fb7b2", showlakes=False,
        showframe=False, resolution=50, bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        height=tinggi, margin={"l": 0, "r": 0, "t": 0, "b": 0}, paper_bgcolor="rgba(0,0,0,0)",
        legend={"orientation": "h", "y": 0.02, "x": 0.01, "bgcolor": "rgba(255,255,255,.75)",
                "entrywidth": 95, "entrywidthmode": "pixels"},
    )
    return fig
