# DATA_README: Kenali Bumi (isi folder `data/`)

Dokumen ini menjelaskan setiap file data untuk dashboard, apa isinya, dan aturan pemakaiannya.
Semua file berformat CSV (encoding `utf-8-sig`). Kunci penghubung antar-file adalah kolom **`kode`** (kode gunung 3 huruf, mis. `SMR` = Semeru).

```python
import pandas as pd
df = pd.read_csv("data/ringkasan_statistik.csv", encoding="utf-8-sig")
```

Kolom tanggal dibaca dengan `parse_dates=[...]` bila perlu (mis. `tanggal`, `tanggal_laporan`).

---

## A. File untuk Halaman 1 (gambaran 69 gunung api)

| File | 1 baris = | Kolom penting | Catatan |
|---|---|---|---|
| `var_clean.csv` | 1 gunung (69 baris) | `kode`, `nama`, `latitude`, `longitude`, `elevasi_mdpl`, `status_num`, `status_label`, `tanggal_laporan`, `usia_laporan_hari`, `laporan_usang`, `laporan_terakhir_rekomendasi`, `laporan_terakhir_visual_deskripsi`, `share_url` | Sumber peta dan status. `status_num`: 1 Normal, 2 Waspada, 3 Siaga, 4 Awas (belum ada yang Level IV). `laporan_usang` = True jika laporan lebih tua dari 7 hari dari laporan terbaru; tampilkan `tanggal_laporan` di samping status. Jumlah gunung per status dihitung dari data, jangan ditulis manual. |
| `coverage_clean.csv` | 1 gunung (69 baris) | `kode`, `nama`, `total_katalog`, `n_di_file_ven`, `selisih`, `status_arsip` | `status_arsip`: `sesuai_katalog`, `tidak_ada_data` (57 gunung), `belum_diperoleh` (Ibu), `selisih_perlu_dicek` (Dukono, selisih 1). |
| `ranking_arsip.csv` | 1 gunung yang punya arsip (12 baris) | `peringkat`, `kode`, `nama`, `total_katalog`, `status_arsip` | Untuk grafik/ranking arsip terbanyak dan paling sedikit. |
| `var_gempa_wide.csv` | 1 gunung (69 baris) | `kode`, `tanggal_laporan`, satu kolom per jenis gempa (jumlah kejadian), `kegempaan_nihil` | Isi 0 berarti jenis itu tidak dilaporkan. `kegempaan_nihil` = True untuk 8 gunung yang laporannya menyatakan nihil. |
| `var_gempa_long.csv` | 1 jenis gempa pada 1 gunung (161 baris) | `kode`, `jenis_gempa`, `jumlah`, `amp_min_mm`, `amp_maks_mm`, `durasi_min_detik`, `durasi_maks_detik`, `teks_asli` | Untuk tabel rinci per gunung. |
| `var_cuaca.csv` | 1 gunung (69 baris) | `kode`, `suhu_min_c`, `suhu_maks_c` | 3 gunung tanpa info suhu (ROK, KLM, WUR): tampilkan "tidak tersedia". |

## B. File untuk Halaman 2 (analisis historis, 11 gunung)

| File | 1 baris = | Kolom penting | Catatan |
|---|---|---|---|
| `ringkasan_statistik.csv` | 1 gunung × jendela × versi data (44 baris) | `kode`, `jendela`, `data`, `tanggal_awal`, `tanggal_akhir`, `n_hari_jendela`, `n_hari_ada_catatan`, `total_catatan`, `rata2_per_hari`, `median`, `varians`, `simpangan_baku`, `min`, `maks`, `tanggal_maks`, `indeks_dispersi`, `p_overdispersi` | **Wajib filter.** Detail satu gunung: `jendela == "per_gunung"` dan `data == "semua"`. Perbandingan antar-gunung: `jendela == "global"` dan `data == "semua"`. `data == "tanpa_dup"` hanya untuk uji sensitivitas. |
| `ven_harian_per_gunung.csv` | 1 gunung × 1 hari (4.552 baris) | `kode`, `tanggal`, `jumlah_catatan` | Hari tanpa catatan sudah diisi 0, hanya di dalam rentang catatan pertama sampai terakhir tiap gunung. |
| `ven_harian_global.csv` | 1 gunung × 1 hari (7.799 baris) | `kode`, `tanggal`, `jumlah_catatan` | Rentang sama untuk semua gunung (1 Jan 2025 sampai 10 Des 2026, 709 hari). Dipakai untuk perbandingan antar-gunung. |
| `ven_bulanan.csv` | 1 gunung × 1 bulan (264 baris) | `kode`, `periode` (YYYY-MM), `jumlah_catatan`, `dalam_jendela_gunung` | Bulan di luar rentang gunung itu (`dalam_jendela_gunung == False`) jangan dibaca sebagai nol sungguhan. Bulan **2026-12 hanya berisi 10 hari**. |
| `ven_level_per_gunung.csv` | 1 gunung × 1 level (19 baris) | `kode`, `tingkat_aktivitas`, `jumlah` | Sebaran level yang tertulis pada catatan VEN. |
| `hasil_distribusi.csv` | 1 gunung (8 baris) | `kode`, `tier`, `rata2`, `varians`, `indeks_dispersi`, `alpha`, `AIC_poisson`, `AIC_nb`, `delta_AIC(P-NB)`, `p_LR`, `model_terbaik`, `nol_teramati`, `nol_harapan_poisson`, `nol_harapan_nb` | Hanya 8 gunung (SMR, LWK, DUK, LEW, MAR, KRA, KAR, RAU). Untuk DEM, SIN, BRO tampilkan "data terlalu sedikit". `tier` B = periode pendek/jarang, hasil indikatif. |
| `hasil_autokorelasi.csv` | 1 gunung (8 baris) | `kode`, `r_lag1`, `r_lag7`, `lag_signifikan_dari_30`, `p_lag7`, `p_lag14` | Gunung yang sama dengan `hasil_distribusi.csv`. |
| `ven_fitur.csv` | 1 catatan VEN (8.824 baris) | `id`, `kode`, `local_datetime`, `abu_teramati`, `tinggi_abu_m_dari_puncak`, `tinggi_abu_mdpl`, `warna_abu`, `intensitas_abu`, `arah_abu`, `amplitudo_valid_mm`, `durasi_valid_detik`, `flag_nol_seismik`, `flag_ekstrem`, `masih_berlangsung`, `jenis_visual` | Hasil ekstraksi teks deskripsi. **Pakai kolom `*_valid`, bukan `amplitudo_maks_mm`/`durasi_detik`** (nilai 0 di sana adalah placeholder). |
| `ven_analysis.csv` | 1 catatan VEN (8.824 baris) | `id`, `kode`, `local_datetime`, `tanggal`, `tingkat_aktivitas`, `level_num`, `is_dup_candidate`, `is_dup_extra`, `dup_level_konflik`, `pelapor` | Data dasar bila perlu menghitung ulang. |

## C. Tidak perlu dimasukkan ke aplikasi

- `ven_text.csv` (13 MB, teks panjang). Hanya dipakai bila dashboard ingin menampilkan teks catatan VEN individual.
- Folder `raw_data/`, `clean_data/`, semua script `.py`, dan folder `figures/` (grafik statis untuk laporan; di dashboard buat ulang dengan Plotly).

---

## D. Aturan wajib saat menampilkan data

1. **Istilah.** Gunakan "catatan VEN" atau "frekuensi catatan VEN". Jangan menulis "jumlah erupsi", "intensitas aktivitas", atau "tingkat bahaya". VEN hanya terbit saat ada kejadian, jadi hari tanpa catatan bukan berarti gunung tidak aktif.
2. **Dua jendela waktu.** `per_gunung` untuk detail satu gunung (tampilkan `tanggal_awal` sampai `tanggal_akhir` di dekat angkanya). `global` untuk perbandingan antar-gunung. Jangan membandingkan rata-rata `per_gunung` antar-gunung.
3. **Cakupan.** Arsip VEN hanya mencakup 1 Jan 2025 sampai 10 Des 2026, untuk 11 dari 69 gunung. Pemilih gunung di Halaman 2 hanya berisi 11 gunung ini. 57 gunung tanpa arsip ditampilkan sebagai "tidak ada arsip VEN"; Ibu "arsip belum diperoleh".
4. **Bulan terakhir tidak penuh.** `2026-12` berisi 10 hari. Tandai sebagai parsial atau sembunyikan dari perbandingan bulanan.
5. **Amplitudo dan durasi.** Pakai `amplitudo_valid_mm` dan `durasi_valid_detik`, gunakan median, dan keluarkan baris dengan amplitudo ≥ 500 mm (sudah dicek: nilai itu memang tertulis di sumber MAGMA, tetapi tidak wajar). Jangan tampilkan tren amplitudo untuk SMR, KAR, dan RAU karena nilainya berulang konstan di sumber (SMR 22,0 mm pada 74% catatan, KAR 50,0 mm pada 97%, RAU 0 pada 91%). Durasi di sumber berstatus "sementara".
6. **Tinggi kolom abu.** Nilai 10.000 dan 18.000 m (Lewotobi, 2025) tertulis di sumber dan tidak dibuang; beri keterangan "sesuai catatan sumber".
7. **Duplikat.** 12 pasang catatan (gunung dan waktu sama, ID berbeda) dipertahankan. Statistik utama memakai `data == "semua"`; hasil nyaris tidak berubah bila pasangan itu dikeluarkan.
8. **Dukono.** File gabungan 771 catatan, katalog 772. Satu catatan belum terverifikasi; sebutkan di keterbatasan.
9. **Model statistik.** Negative Binomial dipakai sebagai gambaran distribusi harian, bukan untuk prediksi. Catatan harian saling bergantung (autokorelasi), sehingga p-value dan selisih AIC cenderung terlalu percaya diri. Untuk Marapi tulis "dispersi ringan, belum tegas dibedakan dari Poisson".
10. **Pisahkan yang resmi dari analisis.** Status, rekomendasi, dan laporan terakhir (`var_clean.csv`) ditampilkan di bagian terpisah dari statistik buatan Kenali Bumi.

## E. Teks siap pakai

**Keterangan wajib (tampil di setiap halaman):**

> Kenali Bumi bukan kanal peringatan resmi PVMBG. Untuk status dan peringatan resmi, rujuk MAGMA Indonesia dan arahan otoritas setempat.

**Catatan cara baca (Halaman 2):**

> Angka di halaman ini adalah jumlah catatan VEN per hari, bukan ukuran tingkat bahaya atau intensitas aktivitas. VEN hanya terbit saat ada kejadian, sehingga hari tanpa catatan tidak berarti gunung tidak aktif. Satu rangkaian letusan dapat menghasilkan beberapa catatan. Rata-rata per hari dihitung pada rentang antara catatan pertama dan terakhir tiap gunung, sehingga tidak boleh dibandingkan langsung antar-gunung. Untuk perbandingan, gunakan tampilan dengan periode yang sama (1 Jan 2025 sampai 10 Des 2026).

**Keterbatasan:**

> Arsip VEN yang tersedia mencakup 1 Jan 2025 sampai 10 Des 2026 untuk 11 dari 69 gunung api. Dukono memiliki 771 catatan di berkas gabungan, sedangkan katalog mencatat 772; satu catatan belum terverifikasi. Sebanyak 12 pasang catatan memiliki gunung dan waktu yang sama dengan ID berbeda, dan statistik utama menyertakan semuanya, sementara hasilnya hampir tidak berubah bila pasangan itu dikeluarkan. Pemeriksaan distribusi dan autokorelasi menunjukkan catatan harian mengelompok dan saling bergantung antar-hari, sehingga model Poisson tidak cocok dan Negative Binomial dipakai hanya sebagai gambaran distribusi, bukan untuk prediksi. Bulan terakhir (Desember 2026) belum penuh.

## F. Membuat ulang data

Jalankan dari folder `magma_data/`, berurutan: `build_analysis_data.py`, `analyze_distribution_and_plots.py`, `check_autocorrelation.py`, `parse_nested_fields.py`. Hasilnya di `analysis_data/`; salin file CSV yang dibutuhkan (lihat bagian A dan B) ke folder `data/` aplikasi.
