import pandas as pd
import streamlit as st

from src.dashboard_stats import hitungan_per_gunung, tren
from src.lokasi import KOTA, gunung_terdekat
from src.ven_service import get_ven_by_code, is_partial
from src.zona import radius_tertulis, tebalkan_jarak
from tampilan import darurat, tentang
from tampilan.gaya import (
    ARTI_STATUS, IKON_STATUS, WARNA_RINGKASAN, badge, bulat_ringkasan, judul_seksi, kartu_foto,
)
from tampilan.komponen import (
    grafik_bulanan, grafik_tren, kalender_aktivitas, peta_nusantara, peta_zona,
)
from tampilan.peta import _pilih_dari_peta


def format_waktu(waktu):
    return waktu.tz_convert("Asia/Jakarta").strftime("%d %b %Y %H.%M WIB")


def _bagian_chips(ctx, jumlah):
    siaga_awas = sum(g["status_label"] in ("Siaga", "Awas") for g in ctx["gunung_list"])
    waspada = sum(g["status_label"] == "Waspada" for g in ctx["gunung_list"])
    bulat_ringkasan([
        ("🌋", len(ctx["gunung_list"]), "Gunung api dipantau"),
        ("🟠", siaga_awas, "Berstatus Siaga atau Awas"),
        ("🟡", waspada, "Berstatus Waspada"),
        ("💥", int(jumlah.sum()), "Pemberitahuan erupsi, 30 hari terakhir"),
    ])


def _bagian_peta(ctx, jumlah):
    kiri, kanan = st.columns([1, 1.45], vertical_alignment="center")
    with kiri:
        judul_seksi(
            "Gunung api Indonesia dalam satu peta",
            "Setiap titik adalah gunung api. Warna menunjukkan status resmi saat data diambil dan ukuran "
            "menunjukkan banyaknya pemberitahuan erupsi dalam 30 hari terakhir. "
            "Klik sebuah titik untuk membuka detailnya.",
        )
        st.caption("Sumber: MAGMA Indonesia, PVMBG. Waktu pengambilan data ada di sidebar.")
    with kanan:
        peristiwa = st.plotly_chart(
            peta_nusantara(ctx["gunung_list"], jumlah.to_dict(), ctx["gunung"]),
            width="stretch", key="peta_nusantara", on_select="rerun", selection_mode="points",
        )
        _pilih_dari_peta(ctx, peristiwa)


def _bagian_kartu(ctx, jumlah):
    urut = {"Awas": 0, "Siaga": 1, "Waspada": 2, "Normal": 3}
    if ctx["kota"]:
        judul_seksi(f"Gunung api terdekat dari {ctx['kota'].split(',')[0]}",
                    "Tiga gunung api terdekat dari pusat kota pilihan, diukur garis lurus.")
        daftar = gunung_terdekat(ctx["kota"], ctx["gunung_list"], 3)
    else:
        judul_seksi("Yang sedang perlu dipantau",
                    "Gunung api berstatus Siaga dan Awas, disusul yang Waspada dengan erupsi terbanyak.")
        daftar = sorted(
            ctx["gunung_list"],
            key=lambda g: (urut.get(g["status_label"], 9), -int(jumlah.get(g["code"], 0)), g["nama"]),
        )[:6]

    for awal in range(0, len(daftar), 3):
        baris = daftar[awal:awal + 3]
        kolom = st.columns(3)
        for k, g in zip(kolom, baris):
            n = int(jumlah.get(g["code"], 0))
            jarak = f"{g['jarak_km']:.0f} km dari {ctx['kota'].split(',')[0]} · " if ctx["kota"] else ""
            with k:
                st.markdown(
                    kartu_foto(g["nama"], g["status_label"], g.get("foto"),
                               f"{jarak}{n} pemberitahuan erupsi (30 hari)"),
                    unsafe_allow_html=True,
                )
    st.caption("Foto: pengamatan terbaru MAGMA Indonesia, PVMBG.")


def _bagian_ringkasan(ctx):
    gunung, info = ctx["gunung"], ctx["info"]
    status = gunung["status_label"]
    arti, tingkat = ARTI_STATUS.get(status, ("", "netral"))
    latar, huruf = WARNA_RINGKASAN[tingkat]

    kiri, kanan = st.columns([1.2, 1])
    with kiri:
        st.markdown(
            f"""<div class="arti" style="background:{latar};color:{huruf}">
            <b style="font-size:1.25rem">{IKON_STATUS.get(status, '')} Status resmi: Level {status}</b><br>{arti}
            <br><span class="kecil">Ringkasan arti level berdasarkan klasifikasi Badan Geologi.</span></div>""",
            unsafe_allow_html=True,
        )
        latar2, huruf2 = WARNA_RINGKASAN[info["tingkat"]]
        st.markdown(
            f"""<div class="kotak-ringkasan" style="background:{latar2};color:{huruf2}">
            <b>Perbandingan catatan 30 hari terakhir: {info['kategori']}</b><br>{info['pesan']}</div>""",
            unsafe_allow_html=True,
        )
        if info["lam"] is not None:
            st.markdown(
                f"**Rata-rata biasanya:** sekitar **{info['lam']:.0f} catatan erupsi setiap 30 hari** "
                f"(perkiraan kisarannya {info['ci_low']:.0f} sampai {info['ci_high']:.0f})."
            )
        st.caption("Perbandingan jumlah pemberitahuan erupsi, bukan penilaian keselamatan. "
                   "Ikuti status dan rekomendasi resmi PVMBG.")
    with kanan:
        c1, c2 = st.columns(2)
        selisih = info["terakhir_30"] - info["rata_30"]
        c1.metric("Erupsi 30 hari", info["terakhir_30"],
                  delta=f"{selisih:+.0f} vs rata-rata" if info["total"] else None, delta_color="off")
        c2.metric("Erupsi 7 hari", info["terakhir_7"])
        if info["kejadian_terakhir"] is not None:
            st.write(f"**Erupsi terakhir:** {format_waktu(info['kejadian_terakhir'])}")
            st.write(f"**Tingkat tertinggi 30 hari terakhir:** "
                     f"{info['tingkat_tertinggi_30'] or 'Tidak ada erupsi'}")
        else:
            st.write("Tidak ada catatan erupsi pada periode data.")
        elevasi = gunung.get("elevation")
        if elevasi:
            st.write(f"**Ketinggian:** {elevasi:,.0f} mdpl".replace(",", "."))
        st.write(f"**Laporan resmi terakhir:** {ctx['laporan'].get('tanggal', 'tidak tersedia')}")
        tautan = ((ctx["var_data"] or {}).get("share") or {}).get("url")
        if tautan:
            st.markdown(f"[Buka laporan di MAGMA Indonesia]({tautan})")
        darurat.tombol_bagikan(ctx)


def _bagian_zona(ctx):
    gunung = ctx["gunung"]
    rekomendasi = ctx["laporan"].get("rekomendasi")
    radius = radius_tertulis(rekomendasi)

    lokasi = None
    if ctx["kota"]:
        lat, lon = KOTA[ctx["kota"]]
        lokasi = {"lat": lat, "lon": lon, "nama": ctx["kota"], "jarak_km": ctx["jarak_km"]}

    if gunung.get("latitude") is None:
        st.info("Koordinat gunung api ini belum tersedia.")
    else:
        fokus = "zona"
        if lokasi:
            pilihan_fokus = st.radio(
                "Tampilan peta", ["Zona di sekitar gunung api", "Dengan kota pilihan"],
                horizontal=True, label_visibility="collapsed",
            )
            fokus = "lokasi" if pilihan_fokus == "Dengan kota pilihan" else "zona"
        st.plotly_chart(peta_zona(gunung, radius, lokasi, fokus), width="stretch")
        if radius:
            teks = ", ".join(f"{km:g} km" for km in radius)
            st.write(f"**Radius yang tertulis di rekomendasi resmi:** {teks} dari pusat erupsi atau kawah.")
        else:
            st.write("Rekomendasi resmi tidak menyebut radius dengan jelas. Baca teks lengkap di bawah.")
        if lokasi:
            st.write(f"**Jarak {ctx['kota']} ke puncak:** sekitar {lokasi['jarak_km']:.0f} km (garis lurus).")
        st.warning(
            "Lingkaran hanya menggambarkan radius yang tertulis. Zona bahaya menurut arah (sektor) "
            "dan aliran sungai, serta sebaran abu, bisa menjangkau lebih jauh. Bacalah rekomendasi "
            "lengkap dan ikuti arahan BPBD. Peta ini bukan penentu aman atau tidaknya suatu lokasi."
        )
    st.markdown("#### Rekomendasi resmi")
    if rekomendasi:
        st.markdown(tebalkan_jarak(rekomendasi))
    else:
        st.write("Tidak tersedia")


def _bagian_tren(ctx):
    code, info = ctx["code"], ctx["info"]
    tampilan_tren = st.radio("Tampilan", ["7 Hari", "30 Hari", "1 Tahun", "Per Bulan"], index=1,
                             horizontal=True, label_visibility="collapsed")
    if tampilan_tren == "Per Bulan":
        figur = grafik_bulanan(code)
        if figur is None:
            st.info("Tidak ada catatan erupsi untuk gunung api ini.")
        else:
            st.plotly_chart(figur, width="stretch")
    else:
        deret, rata, satuan = tren(code, tampilan_tren)
        st.plotly_chart(grafik_tren(deret, rata, satuan), width="stretch")
    st.markdown("#### Kalender aktivitas 52 minggu terakhir")
    if info["total"]:
        st.plotly_chart(kalender_aktivitas(code), width="stretch")
        st.caption("Setiap kotak adalah satu hari; warna lebih gelap berarti lebih banyak erupsi.")
    else:
        st.info("Tidak ada catatan erupsi untuk gunung api ini.")


def _bagian_riwayat(ctx):
    code, laporan, var_data = ctx["code"], ctx["laporan"], ctx["var_data"]
    visual = laporan.get("visual") or {}
    st.markdown("#### Pengamatan terbaru")
    if var_data:
        st.write(var_data["gunung_api"].get("deskripsi", ""))
    st.write(visual.get("deskripsi", "Tidak tersedia"))
    if visual.get("foto"):
        st.image(visual["foto"], caption="Foto pengamatan gunung api", width=520)
    st.write((laporan.get("klimatologi") or {}).get("deskripsi", ""))
    daftar = (laporan.get("gempa") or {}).get("deskripsi", [])
    if daftar:
        st.markdown("**Aktivitas kegempaan**")
        for item in daftar:
            st.write(f"- {item}")

    st.markdown("#### Riwayat kejadian erupsi")
    if code in ctx["ven_codes"]:
        ven = get_ven_by_code(code)
        if is_partial(code):
            st.warning(
                "Data erupsi gunung api ini tidak lengkap. Pengunduhan dari MAGMA API terhenti, "
                "sehingga hanya tersedia sebagian kejadian "
                f"({format_waktu(ven['waktu_utc'].min())} sampai {format_waktu(ven['waktu_utc'].max())})."
            )
        tabel = ven[["local_date", "local_time", "time_zone", "tingkat_aktivitas",
                     "deskripsi_visual"]].rename(columns={
            "local_date": "Tanggal", "local_time": "Waktu", "time_zone": "Zona",
            "tingkat_aktivitas": "Tingkat", "deskripsi_visual": "Keterangan"})
        tabel["Tanggal"] = tabel["Tanggal"].dt.strftime("%d-%m-%Y")
        st.dataframe(tabel.head(200), width="stretch", hide_index=True)
        if len(tabel) > 200:
            st.caption(f"Menampilkan 200 kejadian terbaru dari {len(tabel)}.")
    else:
        st.info("Tidak ada catatan erupsi untuk gunung api ini pada periode Januari 2025 "
                "sampai Desember 2026.")


@st.fragment
def _bagian_detail(ctx):
    """Fragment: ganti bagian detail tidak menjalankan ulang seluruh halaman."""
    bagian = {
        "📋 Ringkasan": _bagian_ringkasan,
        "🧭 Zona dan Rekomendasi": _bagian_zona,
        "📈 Tren dan Kalender": _bagian_tren,
        "🗂️ Pengamatan dan Riwayat": _bagian_riwayat,
        "🆘 Panduan dan Darurat": darurat.panduan,
    }
    pilihan = st.radio("Bagian detail", list(bagian), horizontal=True,
                       label_visibility="collapsed", key="bagian_detail")
    bagian[pilihan](ctx)


def _bagian_dekatmu(ctx):
    """Jawaban cepat: gunung di dekatmu sedang apa, dan apa yang perlu dilakukan."""
    if not ctx["kota"]:
        st.info("📍 Pilih kotamu di atas untuk melihat gunung api terdekat, statusnya, dan rekomendasi resminya.")
        return
    gunung, laporan = ctx["gunung"], ctx["laporan"]
    kota = ctx["kota"].split(",")[0]
    status = gunung["status_label"]
    arti, tingkat = ARTI_STATUS.get(status, ("Status tidak diketahui.", "netral"))
    latar, huruf = WARNA_RINGKASAN[tingkat]

    with st.container(border=True):
        st.markdown(f"#### 📍 {gunung['nama']}, sekitar {ctx['jarak_km']:.0f} km dari {kota}")
        st.markdown(
            f'<div class="arti" style="background:{latar};color:{huruf}">'
            f'<b style="font-size:1.25rem">{IKON_STATUS.get(status, "")} Level {status}</b><br>{arti}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("**Rekomendasi resmi PVMBG**")
        rekomendasi = laporan.get("rekomendasi")
        st.markdown(tebalkan_jarak(rekomendasi) if rekomendasi else "Tidak tersedia.")
        st.caption(f"Laporan tanggal {laporan.get('tanggal', 'tidak tersedia')}. Data tidak diperbarui otomatis; "
                   "cek MAGMA Indonesia dan BPBD untuk kondisi terkini. Jarak garis lurus, bukan penentu aman.")

        lain = [g for g in gunung_terdekat(ctx["kota"], ctx["gunung_list"], 3) if g["code"] != gunung["code"]]
        st.write("**Gunung api lain di sekitar:** " + " · ".join(
            f"{IKON_STATUS.get(g['status_label'], '')} {g['nama']} ({g['jarak_km']:.0f} km, {g['status_label']})"
            for g in lain))


def tampilkan(ctx):
    jumlah = hitungan_per_gunung(
        ctx["akhir"].tz_convert("Asia/Jakarta").tz_localize(None).normalize(), 30
    )
    _bagian_dekatmu(ctx)
    _bagian_peta(ctx, jumlah)
    _bagian_chips(ctx, jumlah)
    gunung = ctx["gunung"]
    judul_seksi(f"{IKON_STATUS.get(gunung['status_label'], '')} {gunung['nama']}",
                "Detail status, zona rekomendasi, tren, dan riwayat erupsi gunung api terpilih.")
    _bagian_detail(ctx)
    _bagian_kartu(ctx, jumlah)

    with st.expander("ℹ️ Tentang aplikasi dan keterbatasan data"):
        tentang.tampilkan()
