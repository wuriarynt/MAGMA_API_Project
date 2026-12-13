"""
analyze_distribution_and_plots.py
Letakkan di kenali_bumi/magma_data/ (sejajar dengan build_analysis_data.py).
Jalankan SETELAH build_analysis_data.py.
Input : analysis_data/*.csv
Output: analysis_data/hasil_distribusi.csv, ranking_arsip.csv, figures/*.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats, optimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import math

BASE = Path(__file__).resolve().parent
AN = BASE / "analysis_data"
FIG = AN / "figures"
FIG.mkdir(parents=True, exist_ok=True)

# ---- kriteria gunung yang dianalisis (ubah di sini jika mau) ----
MIN_HARI_ADA = 25      # minimal jumlah hari yang punya catatan (jendela per_gunung)
TIER_A = 100           # >= ini = "cukup", di bawahnya = "terbatas"
DELTA_AIC_SETARA = 2   # selisih AIC <= 2 dianggap setara

plt.rcParams.update({"font.family": "serif",
                     "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 110})

ring = pd.read_csv(AN / "ringkasan_statistik.csv", parse_dates=["tanggal_awal", "tanggal_akhir"])
harian = pd.read_csv(AN / "ven_harian_per_gunung.csv", parse_dates=["tanggal"])
bulanan = pd.read_csv(AN / "ven_bulanan.csv")
cov = pd.read_csv(AN / "coverage_clean.csv")

nama = ring.drop_duplicates("kode").set_index("kode")["nama"].to_dict()
ps = ring[(ring["jendela"] == "per_gunung") & (ring["data"] == "semua")].set_index("kode")
gl = ring[(ring["jendela"] == "global") & (ring["data"] == "semua")].set_index("kode")
urut = ps.sort_values("total_catatan", ascending=False).index.tolist()
layak = [k for k in urut if ps.loc[k, "n_hari_ada_catatan"] >= MIN_HARI_ADA]
tier = {k: ("A (cukup)" if ps.loc[k, "n_hari_ada_catatan"] >= TIER_A else "B (terbatas)") for k in layak}
print("Gunung dianalisis :", layak)
print("Tidak dianalisis  :", [k for k in urut if k not in layak], "(data terlalu sedikit)")

# ================================================================ A. Poisson vs Negative Binomial
def fit_poisson_nb(x):
    """Model hanya intersep, data harian jendela per_gunung (hari kosong = 0).
    Poisson : Y ~ Poisson(mu)
    NB2     : Y ~ NB(mu, alpha), Var(Y) = mu + alpha*mu^2
    MLE mu = rata-rata sampel untuk kedua model; alpha dicari 1 dimensi."""
    mu = x.mean()
    ll_p = stats.poisson.logpmf(x, mu).sum()

    def nll(log_a):
        a = np.exp(log_a); n = 1.0 / a
        return -stats.nbinom.logpmf(x, n, n / (n + mu)).sum()

    res = optimize.minimize_scalar(nll, bounds=(-8, 4), method="bounded")
    alpha, ll_nb = np.exp(res.x), -res.fun
    di_batas = bool(res.x < -7.9)       # alpha ~ 0 -> NB menyatu dengan Poisson
    lr = max(2 * (ll_nb - ll_p), 0.0)
    p_lr = 0.5 * stats.chi2.sf(lr, 1) if lr > 0 else 1.0   # alpha=0 ada di batas -> campuran 0.5
    aic_p, aic_nb = 2 * 1 - 2 * ll_p, 2 * 2 - 2 * ll_nb
    d = aic_p - aic_nb
    terbaik = "Negative Binomial" if d > DELTA_AIC_SETARA else ("Poisson" if d < -DELTA_AIC_SETARA else "setara")
    return {"mu": mu, "alpha": alpha, "alpha_di_batas": di_batas,
            "logLik_poisson": ll_p, "logLik_nb": ll_nb, "AIC_poisson": aic_p, "AIC_nb": aic_nb,
            "delta_AIC(P-NB)": d, "LR": lr, "p_LR": p_lr, "model_terbaik": terbaik,
            "nol_teramati": (x == 0).mean(), "nol_harapan_poisson": np.exp(-mu),
            "nol_harapan_nb": (1 + alpha * mu) ** (-1 / alpha)}, alpha

rows, alphas = [], {}
for k in layak:
    x = harian.loc[harian["kode"] == k, "jumlah_catatan"].to_numpy()
    r, a = fit_poisson_nb(x)
    alphas[k] = (r["mu"], a)
    rows.append({"kode": k, "nama": nama[k], "tier": tier[k], "n_hari": len(x),
                 "total_catatan": int(x.sum()), "rata2": r.pop("mu"),
                 "varians": x.var(ddof=1), "indeks_dispersi": ps.loc[k, "indeks_dispersi"], **r})
hasil = pd.DataFrame(rows)
hasil.to_csv(AN / "hasil_distribusi.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print("\n=== POISSON vs NEGATIVE BINOMIAL (jendela per_gunung) ===")
print(hasil[["kode", "tier", "n_hari", "rata2", "indeks_dispersi", "alpha", "AIC_poisson", "AIC_nb",
             "delta_AIC(P-NB)", "p_LR", "model_terbaik", "nol_teramati",
             "nol_harapan_poisson", "nol_harapan_nb"]].round(4).to_string(index=False))

# ================================================================ B. Ranking arsip
ada = cov[cov["total_katalog"] > 0].sort_values("total_katalog", ascending=False).copy()
ada["peringkat"] = range(1, len(ada) + 1)
ada.to_csv(AN / "ranking_arsip.csv", index=False, encoding="utf-8-sig")
print(f"\nGunung dgn arsip di katalog: {len(ada)} dari {len(cov)}; tanpa arsip: {(cov['total_katalog']==0).sum()}")

fig, ax = plt.subplots(figsize=(8, 4.8))
lab = [f"{n} ({k})" for n, k in zip(ada["nama"], ada["kode"])]
ax.barh(lab[::-1], ada["total_katalog"][::-1], color="0.35")
for i, (v, st) in enumerate(zip(ada["total_katalog"][::-1], ada["status_arsip"][::-1])):
    ax.text(v * 1.08, i, f"{v:,}" + ("  (arsip belum diperoleh)" if st == "belum_diperoleh" else ""),
            va="center", fontsize=8)
ax.set_xscale("log"); ax.set_xlabel("Jumlah catatan VEN di katalog (skala log)")
ax.set_title(f"Ketersediaan arsip VEN: {len(ada)} dari {len(cov)} gunung api memiliki arsip")
ax.set_xlim(right=ada["total_katalog"].max() * 8)
fig.tight_layout(); fig.savefig(FIG / "ranking_arsip.png", dpi=200); plt.close(fig)

# ================================================================ C. Grafik harian per gunung (11 gunung)
for k in urut:
    d = harian[harian["kode"] == k].set_index("tanggal")["jumlah_catatan"]
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.bar(d.index, d.values, width=1.0, color="0.25")
    if len(d) >= 60:
        ax.plot(d.index, d.rolling(30, min_periods=1).mean(), color="0.6", lw=1.6,
                label="Rata-rata bergerak 30 hari")
        ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.set_ylabel("Catatan VEN per hari")
    ax.set_title(f"{nama[k]} ({k}) | {d.index.min():%d %b %Y} sampai {d.index.max():%d %b %Y} | "
                 f"{int(d.sum()):,} catatan", fontsize=10)
    fig.tight_layout(); fig.savefig(FIG / f"harian_{k}.png", dpi=200); plt.close(fig)

# ================================================================ D. Bulanan antar-gunung
per = sorted(bulanan["periode"].unique())
nr = math.ceil(len(layak) / 2)
fig, axes = plt.subplots(nr, 2, figsize=(11, 2.25 * nr), sharex=True)
for ax in axes.ravel()[len(layak):]:
    ax.set_visible(False)
for ax, k in zip(axes.ravel(), layak):
    b = bulanan[bulanan["kode"] == k].set_index("periode").loc[per]
    xs = np.arange(len(per))
    ax.bar(xs, b["jumlah_catatan"], color="0.25")
    for i, dalam in enumerate(b["dalam_jendela_gunung"]):
        if not dalam:
            ax.axvspan(i - 0.5, i + 0.5, color="0.9", zorder=0)
    ax.set_title(f"{nama[k]} ({k})", fontsize=9)
    ax.set_xticks(xs[::3]); ax.set_xticklabels(per[::3], rotation=60, fontsize=7)
fig.suptitle("Catatan VEN per bulan (skala sumbu-y berbeda tiap gunung; area abu-abu = di luar rentang catatan gunung tsb)",
             fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "bulanan_small_multiples.png", dpi=200); plt.close(fig)

hm = bulanan[bulanan["kode"].isin(urut)].copy()
hm["nilai"] = np.where(hm["dalam_jendela_gunung"], np.log1p(hm["jumlah_catatan"]), np.nan)
pv = hm.pivot(index="kode", columns="periode", values="nilai").loc[urut]
cmap = plt.get_cmap("Greys").copy(); cmap.set_bad("0.93")
fig, ax = plt.subplots(figsize=(11, 4))
im = ax.imshow(pv.values, aspect="auto", cmap=cmap)
ax.set_yticks(range(len(urut))); ax.set_yticklabels([f"{nama[k]} ({k})" for k in urut], fontsize=8)
ax.set_xticks(range(0, len(per), 2)); ax.set_xticklabels(per[::2], rotation=60, fontsize=7)
fig.colorbar(im, ax=ax, label="log(1 + jumlah catatan)")
ax.set_title("Pola bulanan catatan VEN antar-gunung (abu-abu muda = di luar rentang catatan gunung tsb)", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "bulanan_heatmap.png", dpi=200); plt.close(fig)

# ================================================================ E. Perbandingan global (jendela sama)
g = gl.copy()
g["persen_hari_ada"] = g["n_hari_ada_catatan"] / g["n_hari_jendela"] * 100
g = g.sort_values("rata2_per_hari")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
lab = [f"{nama[k]} ({k})" for k in g.index]
a1.barh(lab, g["rata2_per_hari"], color="0.35"); a1.set_xscale("log")
a1.set_xlabel("Rata-rata catatan VEN per hari (skala log)")
a2.barh(lab, g["persen_hari_ada"], color="0.35"); a2.set_xlabel("% hari yang memiliki catatan VEN")
n_h = int(g["n_hari_jendela"].iloc[0])
fig.suptitle(f"Perbandingan antar-gunung pada jendela yang sama ({n_h} hari). "
             "Gunung dengan catatan pendek akan tampak rendah.", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "perbandingan_global.png", dpi=200); plt.close(fig)

# ================================================================ F. Observasi vs Poisson vs NB
import math
nr = math.ceil(len(layak) / 2)
fig, axes = plt.subplots(nr, 2, figsize=(10, 3 * nr))
for ax in axes.ravel()[len(layak):]:
    ax.set_visible(False)
for ax, k in zip(axes.ravel(), layak):
    x = harian.loc[harian["kode"] == k, "jumlah_catatan"].to_numpy()
    mu, a = alphas[k]; n = 1 / a
    kmax = int(min(x.max(), 25)); ks = np.arange(0, kmax + 1)
    obs = np.bincount(np.minimum(x, kmax), minlength=kmax + 1) / len(x)
    ax.scatter(ks[obs > 0], obs[obs > 0], color="black", s=14, label="Teramati", zorder=3)
    ax.plot(ks, stats.poisson.pmf(ks, mu), "--", color="0.5", label="Poisson")
    ax.plot(ks, stats.nbinom.pmf(ks, n, n / (n + mu)), "-", color="0.2", label="Neg. Binomial")
    ax.set_yscale("log"); ax.set_ylim(0.5 / len(x), 1)
    ax.set_title(f"{nama[k]} ({k})", fontsize=9)
    ax.set_xlabel("Jumlah catatan per hari" + (f" (>= {kmax} digabung)" if x.max() > kmax else ""), fontsize=8)
    ax.set_ylabel("Proporsi hari", fontsize=8)
axes.ravel()[0].legend(frameon=False, fontsize=8)
fig.suptitle("Distribusi jumlah catatan harian: teramati vs Poisson vs Negative Binomial (sumbu-y log)", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "distribusi_obs_vs_model.png", dpi=200); plt.close(fig)

print(f"\nSelesai. Grafik ada di {FIG}")