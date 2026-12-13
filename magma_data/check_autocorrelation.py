"""
check_autocorrelation.py
Letakkan di kenali_bumi/magma_data/. Jalankan setelah build_analysis_data.py.
Menguji ketergantungan antar-hari pada jumlah catatan VEN harian (jendela per_gunung).
Output: analysis_data/hasil_autokorelasi.csv, analysis_data/figures/acf_harian.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import math

BASE = Path(__file__).resolve().parent
AN = BASE / "analysis_data"
FIG = AN / "figures"
FIG.mkdir(parents=True, exist_ok=True)

MIN_HARI_ADA = 25      # sama dengan script sebelumnya
MAX_LAG = 30
LB_LAGS = (7, 14)      # lag untuk uji Ljung-Box

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

ring = pd.read_csv(AN / "ringkasan_statistik.csv")
harian = pd.read_csv(AN / "ven_harian_per_gunung.csv", parse_dates=["tanggal"])
nama = ring.drop_duplicates("kode").set_index("kode")["nama"].to_dict()
ps = ring[(ring["jendela"] == "per_gunung") & (ring["data"] == "semua")].set_index("kode")
layak = [k for k in ps.sort_values("total_catatan", ascending=False).index
         if ps.loc[k, "n_hari_ada_catatan"] >= MIN_HARI_ADA]

def acf(x, nlags):
    """r_k = sum_{t}(x_t - xbar)(x_{t+k} - xbar) / sum_t (x_t - xbar)^2"""
    d = x - x.mean()
    den = (d ** 2).sum()
    return np.array([(d[:len(d) - k] * d[k:]).sum() / den for k in range(1, nlags + 1)])

def ljung_box(r, n, h):
    """Q = n(n+2) * sum_{k=1..h} r_k^2 / (n-k) ~ chi2(h) di bawah H0 tidak ada autokorelasi."""
    k = np.arange(1, h + 1)
    q = n * (n + 2) * np.sum(r[:h] ** 2 / (n - k))
    return q, stats.chi2.sf(q, h)

rows, acfs = [], {}
for k in layak:
    x = harian.loc[harian["kode"] == k, "jumlah_catatan"].to_numpy(dtype=float)
    n = len(x)
    r = acf(x, MAX_LAG)
    acfs[k] = (r, n)
    batas = 1.96 / np.sqrt(n)
    row = {"kode": k, "nama": nama[k], "n_hari": n, "r_lag1": r[0], "r_lag7": r[6],
           "batas_95%": batas, "lag_signifikan_dari_30": int((np.abs(r) > batas).sum())}
    for h in LB_LAGS:
        q, p = ljung_box(r, n, h)
        row[f"Q_lag{h}"], row[f"p_lag{h}"] = q, p
    rows.append(row)
hasil = pd.DataFrame(rows)
hasil.to_csv(AN / "hasil_autokorelasi.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print("=== AUTOKORELASI HARIAN (jendela per_gunung) ===")
print(hasil.round(4).to_string(index=False))

nr = math.ceil(len(layak) / 2)
fig, axes = plt.subplots(nr, 2, figsize=(10, 2.75 * nr))
for ax in axes.ravel()[len(layak):]:
    ax.set_visible(False)
for ax, k in zip(axes.ravel(), layak):
    r, n = acfs[k]
    ax.bar(range(1, MAX_LAG + 1), r, color="0.3", width=0.7)
    b = 1.96 / np.sqrt(n)
    ax.axhline(b, ls="--", color="0.5", lw=1); ax.axhline(-b, ls="--", color="0.5", lw=1)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_title(f"{nama[k]} ({k}), n = {n} hari", fontsize=9)
    ax.set_xlabel("Lag (hari)", fontsize=8); ax.set_ylabel("Autokorelasi", fontsize=8)
fig.suptitle("Autokorelasi jumlah catatan VEN harian (garis putus-putus = batas 95% jika tidak ada autokorelasi)",
             fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "acf_harian.png", dpi=200); plt.close(fig)
print(f"\nSelesai. Grafik: {FIG / 'acf_harian.png'}")