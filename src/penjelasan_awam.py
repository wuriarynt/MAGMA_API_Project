"""
penjelasan_awam.py  --  Penerjemah angka statistik -> kalimat bahasa awam (MAGMARA)

Letakkan di folder yang sama dengan file dashboard (atau di folder `utils/`).
Semua fungsi:
  * murni (tidak membaca file, tidak memakai Streamlit) -> mudah dites
  * menerima baris data (pandas Series / dict) dari CSV hasil analisis
  * mengembalikan teks / dict sederhana, jadi tampilannya bebas diatur di Streamlit

CSV sumber (folder magma_data/analysis_data):
  ringkasan_statistik.csv   -> filter jendela == "per_gunung" dan data == "semua"   (baris `ps`)
  hasil_distribusi.csv      -> baris `dist` (hanya gunung yang layak diuji)
  hasil_autokorelasi.csv    -> baris `acf`  (hanya gunung yang layak diuji)
  coverage_clean.csv        -> baris `cov`

Semua ambang batas ada di bagian KONSTANTA agar mudah diubah di satu tempat.
"""
from __future__ import annotations
import math
from typing import Optional

import pandas as pd

# =============================================================== KONSTANTA
MIN_HARI_ADA = 25          # < ini  -> "data terlalu sedikit" (sama dengan script analisis)
TIER_A_HARI = 100          # >= ini -> "data cukup"; di bawahnya "terbatas"
PERIODE_PENDEK_HARI = 180  # periode pengamatan < ini -> beri peringatan tidak sebanding
ARSIP_LENGKAP_MIN = 0.99   # n_di_file / total_katalog >= ini dianggap "lengkap"
ID_MERATA = 0.9            # indeks dispersi < ini (dan signifikan) -> lebih merata dari acak
ID_SEDIKIT, ID_SEDANG = 1.5, 3.0   # batas tingkat "bergerombol"
R_LEMAH, R_KUAT = 0.2, 0.5          # batas kekuatan korelasi antar-hari (lag 1)
ALPHA = 0.05

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# =============================================================== PEMBANTU FORMAT
def angka(x, desimal: int = 0) -> str:
    """Format Indonesia: 5531 -> '5.531' ; 7.8011 -> '7,8'."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

def tgl(x) -> str:
    """'2025-01-29' / Timestamp -> '29 Jan 2025'."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    d = pd.to_datetime(x)
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"

def nilai_p(p) -> str:
    if p is None or pd.isna(p):
        return "-"
    return "p < 0,001" if p < 0.001 else f"p = {angka(p, 3)}"

def _ada(x) -> bool:
    return x is not None and not pd.isna(x)

# =============================================================== KLASIFIKASI POLA
def kategori_pola(ps) -> str:
    """Mengembalikan salah satu kode:
    data_sedikit | merata | mendekati_acak | bergerombol_sedikit | bergerombol_sedang | bergerombol_kuat
    `ps` = baris ringkasan_statistik (per_gunung, semua)."""
    if ps["n_hari_ada_catatan"] < MIN_HARI_ADA or not _ada(ps.get("indeks_dispersi")):
        return "data_sedikit"
    idx = ps["indeks_dispersi"]
    if ps["p_overdispersi"] < ALPHA:
        if idx < ID_SEDIKIT:
            return "bergerombol_sedikit"
        return "bergerombol_sedang" if idx < ID_SEDANG else "bergerombol_kuat"
    if idx < ID_MERATA and _ada(ps.get("p_underdispersi")) and ps["p_underdispersi"] < ALPHA:
        return "merata"
    return "mendekati_acak"

# label badge, kalimat pendek (untuk ringkasan), kalimat penjelas (tooltip)
POLA = {
    "data_sedikit":        ("Data terlalu sedikit", "datanya terlalu sedikit untuk dibaca polanya",
                            "Jumlah hari yang memiliki catatan terlalu sedikit untuk menyimpulkan pola."),
    "merata":              ("Pola relatif merata", "relatif merata dari hari ke hari",
                            "Jumlah catatan per hari lebih seragam daripada kejadian acak biasa."),
    "mendekati_acak":      ("Pola mendekati acak", "bervariasi dalam batas wajar dari hari ke hari",
                            "Variasi jumlah catatan antar-hari sebanding dengan kejadian acak biasa."),
    "bergerombol_sedikit": ("Sedikit bergerombol", "sedikit bergerombol: ada hari yang lebih ramai dari biasanya",
                            "Ada hari yang lebih ramai dari yang diharapkan jika acak, tetapi selisihnya kecil."),
    "bergerombol_sedang":  ("Cenderung bergerombol", "cenderung bergerombol: hari ramai dan hari sepi berselang-seling",
                            "Catatan cenderung menumpuk pada hari tertentu, bukan tersebar rata."),
    "bergerombol_kuat":    ("Sangat bergerombol", "sangat bergerombol: sebagian besar catatan menumpuk pada hari-hari tertentu",
                            "Sebagian besar catatan terkumpul pada sedikit hari; selebihnya sepi."),
}

# =============================================================== BADGE
def badge_kelengkapan(cov) -> dict:
    """`cov` = baris coverage_clean (butuh total_katalog, n_di_file_ven)."""
    tot, n = int(cov["total_katalog"]), int(cov["n_di_file_ven"])
    if tot == 0:
        return dict(teks="Tidak ada arsip", warna="abu", ikon="⚪",
                    tooltip="Katalog MAGMA tidak mencatat arsip VEN untuk gunung ini.")
    if n == 0:
        return dict(teks="Arsip belum diperoleh", warna="abu", ikon="⚪",
                    tooltip=f"Katalog mencatat {angka(tot)} catatan, tetapi arsipnya belum kami peroleh.")
    r = n / tot
    if r >= ARSIP_LENGKAP_MIN:
        return dict(teks="Arsip lengkap", warna="hijau", ikon="🟢",
                    tooltip=f"{angka(n)} dari {angka(tot)} catatan di katalog tersedia.")
    return dict(teks=f"Arsip parsial ({angka(r * 100)}%)", warna="kuning", ikon="🟡",
                tooltip=f"Baru {angka(n)} dari {angka(tot)} catatan di katalog yang kami miliki. "
                        "Angka dapat berubah saat arsip dilengkapi.")

def badge_kecukupan(ps) -> dict:
    k = int(ps["n_hari_ada_catatan"])
    if k >= TIER_A_HARI:
        return dict(teks="Data cukup", warna="hijau", ikon="🟢",
                    tooltip=f"Ada catatan pada {angka(k)} hari berbeda; cukup untuk membaca pola.")
    if k >= MIN_HARI_ADA:
        return dict(teks="Data terbatas", warna="kuning", ikon="🟡",
                    tooltip=f"Ada catatan pada {angka(k)} hari berbeda; pola dapat dibaca tetapi kurang kuat.")
    return dict(teks="Data terlalu sedikit", warna="abu", ikon="⚪",
                tooltip=f"Hanya ada catatan pada {angka(k)} hari berbeda; pola tidak dapat disimpulkan.")

def badge_pola(ps) -> dict:
    kode = kategori_pola(ps)
    label, _, tip = POLA[kode]
    warna = {"data_sedikit": "abu", "merata": "biru", "mendekati_acak": "biru",
             "bergerombol_sedikit": "biru", "bergerombol_sedang": "biru", "bergerombol_kuat": "biru"}[kode]
    return dict(teks=label, warna=warna, ikon="📊", tooltip=tip)

WARNA_HEX = {"hijau": ("#e8f5e9", "#1b5e20"), "kuning": ("#fff8e1", "#8a5a00"),
             "biru": ("#e3f2fd", "#0d47a1"), "abu": ("#eeeeee", "#424242")}

def badge_html(b: dict) -> str:
    """HTML satu badge. Pakai: st.markdown(badge_html(b), unsafe_allow_html=True)"""
    bg, fg = WARNA_HEX[b["warna"]]
    tip = b["tooltip"].replace('"', "&quot;")
    return (f'<span title="{tip}" style="background:{bg};color:{fg};padding:3px 10px;'
            f'border-radius:12px;font-size:0.85rem;font-weight:600;margin-right:6px;'
            f'display:inline-block;white-space:nowrap;">{b["ikon"]} {b["teks"]}</span>')

def semua_badge_html(ps, cov) -> str:
    """Tiga badge sekaligus. Badge pola disembunyikan bila data terlalu sedikit (sudah tercermin di badge kecukupan)."""
    bs = [badge_kelengkapan(cov), badge_kecukupan(ps)]
    if kategori_pola(ps) != "data_sedikit":
        bs.append(badge_pola(ps))
    return "".join(badge_html(b) for b in bs)

# =============================================================== RINGKASAN SATU KALIMAT
def _frasa_sebaran_hari(persen: float) -> str:
    if persen >= 99.99: return "setiap hari"
    if persen >= 90: return "hampir setiap hari"
    if persen >= 50: return "pada sebagian besar hari"
    if persen >= 20: return "pada sebagian kecil hari"
    return "hanya pada sedikit hari"

def ringkasan_satu_kalimat(ps) -> str:
    """Satu kalimat ringkasan otomatis. `ps` = baris ringkasan_statistik (per_gunung, semua)."""
    nama = ps["nama"]
    total = int(ps["total_catatan"]); k = int(ps["n_hari_ada_catatan"]); n = int(ps["n_hari_jendela"])
    awal, akhir = tgl(ps["tanggal_awal"]), tgl(ps["tanggal_akhir"])
    periode = awal if awal == akhir else f"{awal} – {akhir}"
    if k < MIN_HARI_ADA:
        return (f"{nama} hanya memiliki {angka(total)} catatan VEN pada {angka(k)} hari berbeda "
                f"({periode}), sehingga datanya terlalu sedikit untuk dibaca polanya.")
    persen = k / n * 100
    pola = POLA[kategori_pola(ps)][1]
    return (f"{nama} memiliki {angka(total)} catatan VEN dalam {angka(n)} hari pengamatan ({periode}); "
            f"catatan muncul {_frasa_sebaran_hari(persen)} ({angka(persen)}% hari), "
            f"rata-rata {angka(ps['rata2_per_hari'], 1)} per hari dan tertinggi {angka(ps['maks'])} catatan "
            f"pada {tgl(ps['tanggal_maks'])}; jumlahnya {pola}.")

# =============================================================== PERINGATAN / "YANG PERLU DIPERHATIKAN"
def peringatan_data(ps, cov, akhir_global=None) -> list[str]:
    """Daftar kalimat peringatan khusus gunung ini (tampilkan sebagai st.warning / daftar poin)."""
    out = []
    tot, n = int(cov["total_katalog"]), int(cov["n_di_file_ven"])
    if tot > 0 and n > 0 and n / tot < ARSIP_LENGKAP_MIN:
        out.append(f"Arsip {ps['nama']} belum lengkap: baru {angka(n)} dari {angka(tot)} catatan katalog "
                   f"({angka(n / tot * 100)}%), mencakup {tgl(ps['tanggal_awal'])} – {tgl(ps['tanggal_akhir'])}. "
                   "Semua angka di halaman ini dapat berubah saat arsip dilengkapi.")
    if ps["n_hari_jendela"] < PERIODE_PENDEK_HARI:
        out.append(f"Periode pengamatan hanya {angka(ps['n_hari_jendela'])} hari, jadi angka gunung ini "
                   "tidak bisa dibandingkan langsung dengan gunung berperiode panjang.")
    if akhir_global is not None:
        selisih = (pd.to_datetime(akhir_global) - pd.to_datetime(ps["tanggal_akhir"])).days
        if selisih > 30:
            out.append(f"Catatan terakhir di arsip bertanggal {tgl(ps['tanggal_akhir'])}. Setelah itu tidak ada "
                       "catatan; ini bisa berarti memang tidak ada kejadian, atau arsip belum diperoleh.")
    out.append("Satu catatan VEN belum tentu satu kejadian erupsi, dan jumlah catatan bukan ukuran "
               "tingkat bahaya. Untuk status resmi, rujuk MAGMA Indonesia.")
    return out

# =============================================================== INTERPRETASI PEMERIKSAAN STATISTIK
def _korelasi_signifikan(acf) -> bool:
    return bool(acf["p_lag7"] < ALPHA and acf["p_lag14"] < ALPHA)

def interpretasi_statistik(ps, dist=None, acf=None) -> list[dict]:
    """Mengembalikan list {judul, isi, tingkat} -- tingkat: 'info' | 'perhatian'.
    dist / acf boleh None (gunung tidak diuji) -> satu catatan 'data terlalu sedikit'."""
    nama = ps["nama"]
    if dist is None or acf is None:
        return [dict(judul="Pemeriksaan statistik",
                     isi=f"Data {nama} terlalu sedikit (catatan hanya pada {angka(ps['n_hari_ada_catatan'])} hari) "
                         "sehingga pemeriksaan statistik tidak dilakukan.", tingkat="info")]
    out = []
    idx, kode = dist["indeks_dispersi"], kategori_pola(ps)

    # 1. Merata atau bergerombol?
    if kode == "bergerombol_sedikit":
        isi = (f"Jumlah catatan per hari di {nama} **sedikit tidak merata**: variasi antar-hari sekitar "
               f"{angka(idx, 1)} kali rata-ratanya (jika acak dan seragam, nilainya sekitar 1). "
               "Ada hari yang sedikit lebih ramai dari biasanya, tetapi perbedaannya kecil.")
    elif kode.startswith("bergerombol"):
        isi = (f"Jumlah catatan per hari di {nama} **tidak merata**. Jika catatan muncul acak dan seragam, "
               f"variasi antar-hari akan kira-kira sama dengan rata-ratanya; di sini variasinya sekitar "
               f"{angka(idx, 1)} kali lipat ({POLA[kode][0].lower()}). Artinya ada hari-hari yang jauh lebih ramai "
               f"daripada hari lain.")
    elif kode == "merata":
        isi = (f"Jumlah catatan per hari di {nama} **lebih seragam** daripada kejadian acak biasa "
               f"(variasi hanya sekitar {angka(idx, 2)} kali rata-rata). Hampir setiap hari memiliki jumlah catatan yang mirip.")
    else:
        isi = (f"Variasi jumlah catatan per hari di {nama} masih dalam batas wajar untuk kejadian acak "
               f"(sekitar {angka(idx, 2)} kali rata-rata).")
    out.append(dict(judul="Apakah catatan tersebar merata antar-hari?", isi=isi, tingkat="info"))

    # 2. Model hitung
    mb = dist["model_terbaik"]
    if mb == "Negative Binomial":
        tipis = dist["delta_AIC(P-NB)"] < 10
        isi = (f"Model hitung yang {'sedikit ' if tipis else ''}lebih cocok adalah **Negative Binomial**, yang mengizinkan "
               "variasi antar-hari lebih besar. Model **Poisson** yang mengandaikan kejadian acak dan seragam "
               f"{'sedikit ' if tipis else ''}kurang cocok untuk gunung ini.")
    elif mb == "Poisson":
        isi = "Tidak ada bukti bahwa model sederhana (**Poisson**) perlu diganti; variasi berlebih tidak ditemukan."
        if kode == "merata":
            isi += (" Namun karena pola harian justru lebih seragam dari acak, model ini pun tidak menggambarkan "
                    "gunung ini dengan sempurna.")
    else:
        isi = "Model **Poisson** dan **Negative Binomial** sama-sama cocok; tidak ada yang jelas lebih baik."
    out.append(dict(judul="Model statistik mana yang cocok?", isi=isi, tingkat="info"))

    # 3. Hari tanpa catatan
    nol_o, nol_h = dist["nol_teramati"], dist["nol_harapan_poisson"]
    if nol_o > nol_h + 0.05 and nol_o > 1.5 * nol_h:
        out.append(dict(judul="Hari tanpa catatan",
                        isi=f"Hari tanpa catatan sebanyak {angka(nol_o * 100)}% dari seluruh hari, jauh lebih banyak daripada "
                            f"yang diharapkan jika acak ({angka(nol_h * 100)}%). Catatan memang menumpuk pada hari tertentu.",
                        tingkat="info"))

    # 4. Keterkaitan antar-hari
    r1 = acf["r_lag1"]
    if _korelasi_signifikan(acf) and r1 >= R_LEMAH:
        kuat = "kuat" if r1 >= R_KUAT else "sedang"
        isi = (f"Ada keterkaitan **{kuat}** antar-hari (korelasi hari berurutan = {angka(r1, 2)}): "
               "hari yang ramai cenderung diikuti hari yang ramai, dan hari sepi diikuti hari sepi.")
        if acf["r_lag7"] >= 0.3:
            isi += " Keterkaitan ini masih terasa setelah seminggu."
    elif _korelasi_signifikan(acf):
        isi = (f"Ada keterkaitan antar-hari yang **lemah** (korelasi hari berurutan = {angka(r1, 2)}); "
               "secara statistik terdeteksi, tetapi pengaruhnya kecil.")
    else:
        isi = "Tidak ditemukan keterkaitan yang jelas antara jumlah catatan hari ini dan hari-hari sebelumnya."
    out.append(dict(judul="Apakah hari ramai diikuti hari ramai?", isi=isi, tingkat="info"))

    # 5. Batasan
    batas = []
    if _korelasi_signifikan(acf):
        batas.append("Karena hari-hari saling terkait, nilai-p uji statistik sebaiknya dibaca sebagai indikasi, bukan bukti pasti.")
    if dist["tier"].startswith("B"):
        batas.append("Data gunung ini terbatas, sehingga kesimpulan kurang kokoh.")
    batas.append("Ini gambaran historis arsip VEN, bukan prediksi dan bukan peringatan dini.")
    out.append(dict(judul="Batasan", isi=" ".join(batas), tingkat="perhatian"))
    return out

# =============================================================== GLOSARIUM
GLOSARIUM = {
    "Catatan VEN": "Satu laporan 'Volcano Eruption Notice' dari PVMBG di MAGMA Indonesia. Satu catatan belum tentu satu kejadian erupsi yang berdiri sendiri.",
    "Hari ada catatan": "Jumlah hari yang memiliki sedikitnya satu catatan VEN, dibanding seluruh hari pengamatan.",
    "Rata-rata per hari": "Total catatan dibagi jumlah hari pengamatan (hari tanpa catatan ikut dihitung sebagai nol).",
    "Median": "Nilai tengah. Median 0 berarti lebih dari separuh hari tidak memiliki catatan.",
    "Periode pengamatan": "Rentang tanggal dari catatan pertama sampai catatan terakhir di arsip. Gunung dengan periode pendek tidak adil dibandingkan dengan yang panjang.",
    "Arsip parsial": "Arsip yang kami miliki lebih sedikit dari jumlah di katalog MAGMA, sehingga angka dapat berubah saat arsip dilengkapi.",
    "Bergerombol": "Catatan menumpuk pada hari-hari tertentu, bukan tersebar rata. Analogi: hujan yang deras seharian lalu kering beberapa hari.",
    "Indeks dispersi": "Variasi jumlah catatan harian dibagi rata-ratanya. Sekitar 1 berarti seperti kejadian acak; jauh di atas 1 berarti bergerombol; di bawah 1 berarti lebih merata.",
    "Poisson": "Model untuk jumlah kejadian acak yang seragam dari waktu ke waktu. Dipakai sebagai pembanding, bukan sebagai klaim.",
    "Negative Binomial": "Model hitung yang mengizinkan variasi antar-hari lebih besar dari Poisson; cocok untuk data yang bergerombol.",
    "Autokorelasi": "Seberapa mirip jumlah catatan hari ini dengan hari-hari sebelumnya. Tinggi berarti hari ramai cenderung diikuti hari ramai.",
    "Nilai-p": "Ukuran seberapa mungkin hasil teramati muncul hanya karena kebetulan. Makin kecil (< 0,05), makin kuat indikasi bahwa polanya nyata.",
    "Data terbatas": "Catatan ada pada 25–99 hari berbeda: pola bisa dibaca tetapi kurang kuat.",
    "Bukan prediksi": "Seluruh analisis menggambarkan arsip masa lalu. MAGMARA tidak memprediksi erupsi dan bukan kanal peringatan resmi.",
}

DISCLAIMER = ("MAGMARA bukan kanal peringatan resmi PVMBG. Untuk status dan peringatan resmi, "
              "rujuk MAGMA Indonesia dan arahan otoritas setempat.")

# =============================================================== PEMUAT DATA (opsional)
def muat_data(folder_analisis) -> dict:
    """Baca CSV hasil analisis -> dict berisi DataFrame berindeks `kode`. Bungkus dengan @st.cache_data di dashboard."""
    from pathlib import Path
    p = Path(folder_analisis)
    ring = pd.read_csv(p / "ringkasan_statistik.csv")
    ps = ring[(ring["jendela"] == "per_gunung") & (ring["data"] == "semua")].set_index("kode")
    ps = ps.reset_index().set_index("kode", drop=False)
    return dict(
        ps=ps,
        dist=pd.read_csv(p / "hasil_distribusi.csv").set_index("kode", drop=False),
        acf=pd.read_csv(p / "hasil_autokorelasi.csv").set_index("kode", drop=False),
        cov=pd.read_csv(p / "coverage_clean.csv").set_index("kode", drop=False),
        akhir_global=pd.to_datetime(ps["tanggal_akhir"]).max(),
    )
