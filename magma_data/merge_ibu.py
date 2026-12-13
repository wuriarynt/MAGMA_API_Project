"""
merge_ibu.py
Letakkan di kenali_bumi/magma_data/ (sejajar dengan prepare_data.py).
Menggabungkan arsip Ibu (JSON, boleh berekstensi .tmp/.json) ke raw_data/ven_all_combined.csv.
- Backup otomatis: raw_data/ven_all_combined_BACKUP_sebelum_ibu.csv (hanya dibuat sekali)
- Aman dijalankan berulang: baris IBU lama dibuang dulu, lalu diganti isi file terbaru
  (jadi kalau nanti dikirim versi Ibu yang lebih lengkap, tinggal jalankan lagi).
Pemakaian:  python merge_ibu.py raw_data/ven_IBU.tmp
"""
import json, shutil, sys
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw_data"
COMBINED = RAW / "ven_all_combined.csv"
BACKUP = RAW / "ven_all_combined_BACKUP_sebelum_ibu.csv"

src = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW / "ven_IBU.tmp"
with open(src, "r", encoding="utf-8") as f:
    j = json.load(f)
ibu = pd.DataFrame(j["data"])
print(f"File Ibu: {len(ibu)} catatan | halaman_terunduh {j.get('halaman_terunduh')} dari {j.get('total_halaman')} "
      f"| total_data katalog {j.get('total_data')}")

comb = pd.read_csv(COMBINED)
if not BACKUP.exists():
    shutil.copy(COMBINED, BACKUP)
    print("Backup dibuat:", BACKUP.name)
else:
    print("Backup sudah ada (tidak ditimpa):", BACKUP.name)

# samakan format kolom bersarang dengan CSV lama (teks dictionary Python)
for c in ["deskripsi", "share"]:
    ibu[c] = ibu[c].apply(lambda x: str(x) if isinstance(x, dict) else x)
ibu = ibu[comb.columns.tolist()]                         # urutan kolom sama persis
ibu = ibu.drop_duplicates("id")                          # hanya ID identik; duplikat lain TIDAK dibuang

lama = comb[comb["code_ga"] == "IBU"]
comb = comb[comb["code_ga"] != "IBU"]
out = pd.concat([comb, ibu], ignore_index=True)
assert out["id"].is_unique, "ID duplikat setelah penggabungan!"
out.to_csv(COMBINED, index=False)
print(f"IBU lama di CSV: {len(lama)} -> sekarang: {len(ibu)}")
print(f"Total baris ven_all_combined.csv: {len(out)}")
print(out["code_ga"].value_counts().to_string())