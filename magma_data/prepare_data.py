import ast
import glob
import json
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw_data")
CLEAN_DIR = os.path.join(BASE_DIR, "clean_data")

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(CLEAN_DIR, exist_ok=True)

# 1. Ubah var_data.json dan ven_coverage.json -> CSV bersih di clean_data/
for file_path in glob.glob(os.path.join(RAW_DIR, "*.json")):
    nama = os.path.splitext(os.path.basename(file_path))[0]
    with open(file_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    df = pd.json_normalize(raw["data"] if isinstance(raw, dict) and "data" in raw else raw)

    # Rapikan kolom list gempa & simbol derajat
    if "laporan_terakhir.gempa.deskripsi" in df.columns:
        df["laporan_terakhir.gempa.deskripsi"] = df["laporan_terakhir.gempa.deskripsi"].apply(
            lambda x: " | ".join([i.strip() for i in x]) if isinstance(x, list) else x
        )
    df = df.replace({"&deg;": "°"}, regex=True)

    df.to_csv(os.path.join(CLEAN_DIR, f"{nama}.csv"), index=False, encoding="utf-8-sig")
    print(f"[OK] {nama}.json -> clean_data/{nama}.csv ({len(df)} baris)")

# 2. Rapikan ven_all_combined.csv -> clean_data/ven_all_clean.csv
ven_path = os.path.join(RAW_DIR, "ven_all_combined.csv")
if os.path.exists(ven_path):
    df_ven = pd.read_csv(ven_path)

    # Pecah kolom 'deskripsi' dan 'share' yang masih berbentuk teks dictionary
    desc = pd.json_normalize(df_ven["deskripsi"].apply(ast.literal_eval)).add_prefix("deskripsi.")
    share = pd.json_normalize(df_ven["share"].apply(ast.literal_eval)).add_prefix("share.")

    df_ven_clean = pd.concat([df_ven.drop(columns=["deskripsi", "share"]), desc, share], axis=1)
    df_ven_clean.to_csv(os.path.join(CLEAN_DIR, "ven_all_clean.csv"), index=False, encoding="utf-8-sig")
    print(f"[OK] ven_all_combined.csv -> clean_data/ven_all_clean.csv ({len(df_ven_clean)} baris)")

print("\nSelesai! Semua data siap dipakai di folder clean_data/")