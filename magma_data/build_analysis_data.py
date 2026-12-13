"""
build_analysis_data.py
Letakkan di kenali_bumi/magma_data/ (sejajar dengan folder clean_data).
Input : clean_data/var_data.csv, ven_coverage.csv, ven_all_clean.csv
Output: analysis_data/*.csv  (data asli di clean_data TIDAK diubah)
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

BASE = Path(__file__).resolve().parent
CLEAN = BASE / "clean_data"
OUT = BASE / "analysis_data"
OUT.mkdir(exist_ok=True)

LEVEL_LABEL = {1: "Level I (Normal)", 2: "Level II (Waspada)",
               3: "Level III (Siaga)", 4: "Level IV (Awas)"}
STALE_HARI = 7  # laporan VAR dianggap usang jika lebih tua dari ini

def save(df, name):
    df.to_csv(OUT / name, index=False, encoding="utf-8-sig")
    print(f"  -> {name}: {df.shape[0]} baris x {df.shape[1]} kolom")

# ---------------------------------------------------------------- baca
var = pd.read_csv(CLEAN / "var_data.csv", encoding="utf-8-sig")
cov = pd.read_csv(CLEAN / "ven_coverage.csv", encoding="utf-8-sig")
ven = pd.read_csv(CLEAN / "ven_all_clean.csv", encoding="utf-8-sig")

# ---------------------------------------------------------------- VAR
var.columns = [c.replace(".", "_") for c in var.columns]
var = var.drop(columns=["laporan_terakhir_gempa_grafik"])  # kosong 100%
var = var.rename(columns={
    "gunung_api_code": "kode", "gunung_api_nama": "nama",
    "gunung_api_deskripsi": "deskripsi_lokasi", "gunung_api_status": "status_num",
    "gunung_api_koordinat_latitude": "latitude",
    "gunung_api_koordinat_longitude": "longitude",
    "gunung_api_elevation": "elevasi_mdpl",
    "laporan_terakhir_tanggal": "tanggal_laporan",
})
var["tanggal_laporan"] = pd.to_datetime(var["tanggal_laporan"])
var["status_label"] = var["status_num"].map(LEVEL_LABEL)
snapshot = var["tanggal_laporan"].max()
var["usia_laporan_hari"] = (snapshot - var["tanggal_laporan"]).dt.days
var["laporan_usang"] = var["usia_laporan_hari"] > STALE_HARI
var["tanggal_snapshot"] = snapshot

# ---------------------------------------------------------------- VEN
ven["local_datetime"] = pd.to_datetime(ven["local_datetime"])
ven["tanggal"] = ven["local_datetime"].dt.normalize()
ven["level_num"] = (ven["tingkat_aktivitas"].str.extract(r"Level (\w+)")[0]
                    .map({"I": 1, "II": 2, "III": 3, "IV": 4}))

key = ["code_ga", "local_datetime"]
ven["is_dup_candidate"] = ven.duplicated(key, keep=False)   # semua anggota pasangan
ven["is_dup_extra"] = ven.duplicated(key, keep="first")     # salah satu anggota saja
ven["dup_level_konflik"] = (ven["is_dup_candidate"] &
                            (ven.groupby(key)["tingkat_aktivitas"].transform("nunique") > 1))
ven["has_foto"] = ven["foto"].notna()

# ---------------------------------------------------------------- validasi silang
print("=== VALIDASI ===")
print("ID duplikat      :", ven["id"].duplicated().sum())
print("Tanggal gagal    :", ven["tanggal"].isna().sum())
print("Kode VAR == Coverage:", set(var["kode"]) == set(cov["code"]))
print("Kode VEN subset VAR :", set(ven["code_ga"]) <= set(var["kode"]))
ref = ven.groupby("code_ga")[["nama_gunung_api", "latitude", "longitude", "elevation"]].first().reset_index()
m = ref.merge(var[["kode", "nama", "latitude", "longitude", "elevasi_mdpl"]],
              left_on="code_ga", right_on="kode", suffixes=("_ven", "_var"))
beda = m[(m["nama_gunung_api"] != m["nama"])
         | ~np.isclose(m["latitude_ven"], m["latitude_var"])
         | ~np.isclose(m["longitude_ven"], m["longitude_var"])
         | ~np.isclose(m["elevation"], m["elevasi_mdpl"])]
print("Gunung dgn nama/koordinat/elevasi VEN != VAR:", len(beda))
print("Pasangan duplikat (gunung+waktu sama):", int(ven["is_dup_extra"].sum()),
      "| level konflik:", int(ven.loc[ven["is_dup_extra"], "dup_level_konflik"].sum()))

# ---------------------------------------------------------------- coverage
n_file = ven.groupby("code_ga").size()
cov = cov.rename(columns={"code": "kode", "nama": "nama", "total_data": "total_katalog",
                          "total_halaman": "total_halaman"})
cov["n_di_file_ven"] = cov["kode"].map(n_file).fillna(0).astype(int)
cov["selisih"] = cov["total_katalog"] - cov["n_di_file_ven"]
cov["status_arsip"] = np.select(
    [cov["total_katalog"] == 0, cov["n_di_file_ven"] == 0, cov["selisih"] == 0],
    ["tidak_ada_data", "belum_diperoleh", "sesuai_katalog"],
    default="selisih_perlu_dicek")

# ---------------------------------------------------------------- file dasar
kolom = ["id", "code_ga", "nama_gunung_api", "local_datetime", "tanggal", "time_zone",
         "tingkat_aktivitas", "level_num", "is_dup_candidate", "is_dup_extra",
         "dup_level_konflik", "has_foto", "pelapor"]
ven_an = ven[kolom].rename(columns={"code_ga": "kode", "nama_gunung_api": "nama"})
ven_txt = ven[["id", "code_ga", "local_datetime", "rekomendasi", "deskripsi.visual",
               "deskripsi.instrumental", "foto", "share.url"]].rename(columns={"code_ga": "kode"})

# ---------------------------------------------------------------- harian, bulanan, ringkasan
GLOBAL_START, GLOBAL_END = ven["tanggal"].min(), ven["tanggal"].max()

def harian(df, start, end):
    idx = pd.date_range(start, end, freq="D")
    return df.groupby("tanggal").size().reindex(idx, fill_value=0)

def deskripsi(s):
    n = len(s)
    mean = s.mean()
    var_ = s.var(ddof=1) if n > 1 else np.nan
    disp = var_ / mean if (n > 1 and mean > 0) else np.nan
    if pd.notna(disp):
        chi = (n - 1) * disp                       # (n-1)S^2/mean ~ chi2(n-1) di bawah H0 Poisson
        p_over, p_under = stats.chi2.sf(chi, n - 1), stats.chi2.cdf(chi, n - 1)
    else:
        chi = p_over = p_under = np.nan
    return {
        "n_hari_jendela": n, "n_hari_ada_catatan": int((s > 0).sum()),
        "total_catatan": int(s.sum()), "rata2_per_hari": mean, "median": s.median(),
        "varians": var_, "simpangan_baku": np.sqrt(var_) if n > 1 else np.nan,
        "min": int(s.min()), "maks": int(s.max()),
        "tanggal_maks": s.idxmax().date() if s.sum() > 0 else None,
        "indeks_dispersi": disp, "chi2": chi, "p_overdispersi": p_over, "p_underdispersi": p_under,
    }

harian_rows, ringkas_rows = [], []
for kode, g in ven_an.groupby("kode"):
    nama = g["nama"].iloc[0]
    jendela = {"global": (GLOBAL_START, GLOBAL_END),
               "per_gunung": (g["tanggal"].min(), g["tanggal"].max())}
    data = {"semua": g, "tanpa_dup": g[~g["is_dup_extra"]]}
    for jn, (a, b) in jendela.items():
        for dn, d in data.items():
            s = harian(d, a, b)
            ringkas_rows.append({"kode": kode, "nama": nama, "jendela": jn, "data": dn,
                                 "tanggal_awal": a.date(), "tanggal_akhir": b.date(),
                                 **deskripsi(s)})
            if jn == "per_gunung" and dn == "semua":
                harian_rows.append(pd.DataFrame({"kode": kode, "nama": nama,
                                                 "tanggal": s.index, "jumlah_catatan": s.values}))
ringkas = pd.DataFrame(ringkas_rows)
harian_df = pd.concat(harian_rows, ignore_index=True)

# harian jendela global (zero-fill) untuk perbandingan antar-gunung
glob = []
for kode, g in ven_an.groupby("kode"):
    s = harian(g, GLOBAL_START, GLOBAL_END)
    glob.append(pd.DataFrame({"kode": kode, "nama": g["nama"].iloc[0],
                              "tanggal": s.index, "jumlah_catatan": s.values}))
harian_glob = pd.concat(glob, ignore_index=True)

# bulanan (jendela global, zero-fill) + penanda apakah bulan itu masuk jendela gunung
bulan = pd.period_range(GLOBAL_START, GLOBAL_END, freq="M")
bul = []
for kode, g in ven_an.groupby("kode"):
    c = g.groupby(g["tanggal"].dt.to_period("M")).size().reindex(bulan, fill_value=0)
    a, b = g["tanggal"].min().to_period("M"), g["tanggal"].max().to_period("M")
    bul.append(pd.DataFrame({"kode": kode, "nama": g["nama"].iloc[0], "periode": bulan.astype(str),
                             "jumlah_catatan": c.values,
                             "dalam_jendela_gunung": [(p >= a) and (p <= b) for p in bulan]}))
bulanan = pd.concat(bul, ignore_index=True)

level = (ven_an.groupby(["kode", "nama", "tingkat_aktivitas"]).size()
         .rename("jumlah").reset_index())

# ---------------------------------------------------------------- simpan
print("=== OUTPUT ===")
save(var, "var_clean.csv")
save(cov, "coverage_clean.csv")
save(ven_an, "ven_analysis.csv")
save(ven_txt, "ven_text.csv")
save(harian_df, "ven_harian_per_gunung.csv")
save(harian_glob, "ven_harian_global.csv")
save(bulanan, "ven_bulanan.csv")
save(level, "ven_level_per_gunung.csv")
save(ringkas, "ringkasan_statistik.csv")
print("\nSelesai. Cek ringkasan_statistik.csv (jendela=per_gunung, data=semua) dulu.")