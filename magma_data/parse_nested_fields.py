"""
parse_nested_fields.py
Letakkan di kenali_bumi/magma_data/. Jalankan setelah build_analysis_data.py.
Memisahkan teks deskripsi menjadi kolom terstruktur (untuk dashboard).
Input : clean_data/ven_all_clean.csv, clean_data/var_data.csv
Output: analysis_data/ven_fitur.csv, var_gempa_long.csv, var_gempa_wide.csv, var_cuaca.csv
Teks asli TIDAK diubah; semua kolom hasil ekstraksi diberi NaN jika pola tidak ditemukan.
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
CLEAN = BASE / "clean_data"
OUT = BASE / "analysis_data"
OUT.mkdir(exist_ok=True)

def num(s):
    """'1000' / '33.02' -> float; None -> NaN."""
    return float(s) if s is not None else np.nan

def first(pattern, text, flags=re.I | re.S):
    m = re.search(pattern, text, flags)
    return m.group(1).strip() if m else None

# ================================================================ VEN
ven = pd.read_csv(CLEAN / "ven_all_clean.csv", encoding="utf-8-sig")
vis = ven["deskripsi.visual"].fillna("")
ins = ven["deskripsi.instrumental"].fillna("")

f = pd.DataFrame({"id": ven["id"], "kode": ven["code_ga"], "nama": ven["nama_gunung_api"],
                  "local_datetime": ven["local_datetime"]})
f["abu_teramati"] = vis.str.contains(r"tinggi kolom abu teramati", case=False)
f["tinggi_abu_m_dari_puncak"] = vis.map(lambda t: num(first(r"tinggi kolom abu teramati\s*±\s*([\d.]+)\s*m di atas puncak", t)))
f["tinggi_abu_mdpl"] = vis.map(lambda t: num(first(r"\(±\s*([\d.]+)\s*m di atas permukaan laut\)", t)))
f["warna_abu"] = vis.map(lambda t: first(r"Kolom abu teramati berwarna\s+(.+?)\s+dengan intensitas", t))
f["intensitas_abu"] = vis.map(lambda t: first(r"dengan intensitas\s+(.+?)(?:\s+ke arah|\.)", t))
f["arah_abu"] = vis.map(lambda t: first(r"ke arah\s+(.+?)\s*\.", t))
f["amplitudo_maks_mm"] = ins.map(lambda t: num(first(r"amplitudo maksimum\s*([\d.]+)\s*mm", t)))
f["durasi_detik"] = ins.map(lambda t: num(first(r"durasi\s*([\d.]+)\s*detik", t)))
# nilai 0 pada amplitudo/durasi kemungkinan besar placeholder (data seismik belum terisi), bukan nol sungguhan
f["amplitudo_valid_mm"] = f["amplitudo_maks_mm"].where(f["amplitudo_maks_mm"] > 0)
f["durasi_valid_detik"] = f["durasi_detik"].where(f["durasi_detik"] > 0)
f["flag_nol_seismik"] = (f["amplitudo_maks_mm"] == 0) | (f["durasi_detik"] == 0)
f["flag_ekstrem"] = ((f["amplitudo_maks_mm"] >= 500) | (f["durasi_detik"] >= 1800)
                     | (f["tinggi_abu_m_dari_puncak"] >= 10000))
f["masih_berlangsung"] = vis.str.contains(r"masih berlangsung", case=False)
f["jenis_visual"] = np.where(f["abu_teramati"], "abu teramati",
                    np.where(vis.str.contains(r"tidak teramati", case=False), "visual tidak teramati", "lainnya"))

# ---- laporan cakupan ekstraksi (cek ini dulu!)
print("=== COVERAGE EKSTRAKSI VEN (dari {} baris) ===".format(len(f)))
for c in ["tinggi_abu_m_dari_puncak", "tinggi_abu_mdpl", "warna_abu", "intensitas_abu", "arah_abu",
          "amplitudo_maks_mm", "durasi_detik"]:
    print(f"{c:28s} terisi {f[c].notna().sum():5d}")
print("abu_teramati True            ", int(f["abu_teramati"].sum()),
      "| jenis_visual:", f["jenis_visual"].value_counts().to_dict())
print("masih_berlangsung True       ", int(f["masih_berlangsung"].sum()))
# konsistensi: yang abu_teramati seharusnya punya tinggi
bad = f[f["abu_teramati"] & f["tinggi_abu_m_dari_puncak"].isna()]
print("abu_teramati tapi tinggi kosong:", len(bad))
bad2 = f[f["amplitudo_maks_mm"].isna() | f["durasi_detik"].isna()]
print("amplitudo/durasi kosong        :", len(bad2))
print("amplitudo = 0 :", int((f["amplitudo_maks_mm"] == 0).sum()), "| durasi = 0 :", int((f["durasi_detik"] == 0).sum()),
      "| per gunung (flag_nol_seismik):", f[f["flag_nol_seismik"]].groupby("kode").size().to_dict())
print("flag_ekstrem   :", int(f["flag_ekstrem"].sum()), "baris -> verifikasi ke share.url, JANGAN dihapus otomatis")
print(f.loc[f["flag_ekstrem"], ["kode", "local_datetime", "amplitudo_maks_mm", "durasi_detik",
                                "tinggi_abu_m_dari_puncak"]].sort_values("amplitudo_maks_mm", ascending=False).head(15).to_string(index=False))
# konsistensi tinggi: mdpl - dari puncak = elevasi puncak (harus konstan per gunung)
sel = f[f["abu_teramati"]].copy()
sel["elev"] = sel["tinggi_abu_mdpl"] - sel["tinggi_abu_m_dari_puncak"]
print("\nElevasi puncak tersirat (mdpl - m dari puncak), jumlah nilai unik per gunung:")
print(sel.groupby("kode")["elev"].nunique().to_dict())
f.to_csv(OUT / "ven_fitur.csv", index=False, encoding="utf-8-sig")

# ================================================================ VAR: gempa dan cuaca
def rapikan(j):
    j = j.strip()
    if re.match(r"terasa", j, re.I):
        return "Terasa (skala MMI)"
    return j[:1].upper() + j[1:]

var = pd.read_csv(CLEAN / "var_data.csv", encoding="utf-8-sig")
rows, nihil = [], set()
for _, r in var.iterrows():
    teks = r["laporan_terakhir.gempa.deskripsi"]
    if pd.isna(teks):
        continue
    for item in [s.strip() for s in str(teks).split("|") if s.strip()]:
        if re.search(r"kegempaan nihil", item, re.I):
            nihil.add(r["gunung_api.code"])
            continue
        m = re.match(r"^(\d+)\s*kali\s+(?:gempa\s+)?(.+?)\s+dengan amplitudo", item, re.I)
        if not m:
            rows.append({"kode": r["gunung_api.code"], "jenis_gempa": None, "jumlah": np.nan, "teks_asli": item})
            continue
        amp = re.search(r"amplitudo\s*([\d.]+)(?:-([\d.]+))?\s*mm", item, re.I)
        dur = re.search(r"lama gempa\s*([\d.]+)(?:-([\d.]+))?\s*detik", item, re.I)
        rows.append({"kode": r["gunung_api.code"], "jenis_gempa": rapikan(m.group(2)),
                     "jumlah": int(m.group(1)),
                     "amp_min_mm": num(amp.group(1)) if amp else np.nan,
                     "amp_maks_mm": num(amp.group(2) or amp.group(1)) if amp else np.nan,
                     "durasi_min_detik": num(dur.group(1)) if dur else np.nan,
                     "durasi_maks_detik": num(dur.group(2) or dur.group(1)) if dur else np.nan,
                     "teks_asli": item})
g = pd.DataFrame(rows)
g.insert(1, "nama", g["kode"].map(var.set_index("gunung_api.code")["gunung_api.nama"]))
g.insert(2, "tanggal_laporan", g["kode"].map(var.set_index("gunung_api.code")["laporan_terakhir.tanggal"]))
print("\n=== GEMPA VAR ===")
print("item gempa terparse:", len(g), "| gagal diparse:", int(g["jumlah"].isna().sum()))
print("kegempaan nihil (", len(nihil), "gunung):", sorted(nihil))
print("jenis gempa ditemukan:", g["jenis_gempa"].value_counts().to_dict())
g.to_csv(OUT / "var_gempa_long.csv", index=False, encoding="utf-8-sig")
wide = g.pivot_table(index="kode", columns="jenis_gempa", values="jumlah", aggfunc="sum", fill_value=0)
wide = wide.reindex(var["gunung_api.code"].values, fill_value=0)      # semua 69 gunung
wide.index.name = "kode"
wide.insert(0, "nama", var["gunung_api.nama"].values)
wide.insert(1, "tanggal_laporan", var["laporan_terakhir.tanggal"].values)
wide["kegempaan_nihil"] = wide.index.isin(nihil)
wide = wide.reset_index()
wide.to_csv(OUT / "var_gempa_wide.csv", index=False, encoding="utf-8-sig")

kl = var["laporan_terakhir.klimatologi.deskripsi"].fillna("")
cuaca = pd.DataFrame({"kode": var["gunung_api.code"], "nama": var["gunung_api.nama"],
                      "suhu_min_c": kl.map(lambda t: num(first(r"Suhu udara sekitar\s*([\d.]+)-", t))),
                      "suhu_maks_c": kl.map(lambda t: num(first(r"Suhu udara sekitar\s*[\d.]+-([\d.]+)", t)))})
print("suhu terisi:", int(cuaca["suhu_min_c"].notna().sum()), "dari", len(cuaca),
      "| tanpa info suhu:", cuaca.loc[cuaca["suhu_min_c"].isna(), "kode"].tolist())
cuaca.to_csv(OUT / "var_cuaca.csv", index=False, encoding="utf-8-sig")
print("\nSelesai. Cek angka coverage di atas sebelum dipakai.")