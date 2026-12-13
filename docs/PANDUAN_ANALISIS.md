# Panduan Memasang Modul Analisis

Bagian analisis dipasang lewat satu berkas: `src/analysis.py`. Tidak perlu mengubah
`app.py` maupun berkas di folder `tampilan`. Begitu berkas ini ada, halaman Analisis dan
ringkasan di Beranda terisi otomatis.

## Fungsi yang disediakan modul

### 1. `tampilkan_analisis(ctx)` (halaman Analisis)

Menggambar seluruh isi halaman Analisis dengan perintah `st.*` dan Plotly. Kunci `ctx`
yang tersedia:

| Kunci | Isi |
|---|---|
| `code`, `gunung["nama"]` | Kode dan nama gunung api terpilih |
| `info` | Ringkasan sederhana (hitungan 7/30 hari, rata-rata, kategori) |
| `ven_codes` | Himpunan kode gunung api yang punya catatan erupsi |
| `awal`, `akhir` | Awal dan akhir periode data (UTC) |

Data mentah diambil langsung dari:

- `from src.dashboard_stats import hitungan_harian` memberi `Series` hitungan erupsi
  per hari (tanggal WIB) untuk satu gunung api, tanpa hari yang bolong.
- `from src.ven_service import load_ven_data` memberi seluruh kejadian. Kolom
  `data_parsial` bernilai True untuk gunung api yang datanya tidak lengkap (Ibu).
  Analisis laju sebaiknya mengecualikan baris ini.

### 2. `ringkasan_lanjutan(code, harian)` (opsional, untuk Beranda)

Menerima kode gunung dan `Series` hitungan harian. Mengembalikan kamus dengan kunci
berikut (semuanya opsional, kunci lain diabaikan):

| Kunci | Isi |
|---|---|
| `lam` | Estimasi laju per 30 hari |
| `ci_low`, `ci_high` | Batas bawah dan atas selang kepercayaan 95% |
| `kategori` | Menggantikan kategori sederhana ("Biasa", "Meningkat", dan seterusnya) |
| `tingkat` | `baik`, `waspada`, `bahaya`, atau `netral` (menentukan warna kotak) |
| `pesan` | Kalimat ringkasan di kotak berwarna |

Jika fungsi ini melempar galat, Beranda tetap tampil memakai ringkasan sederhana dan
galatnya dimunculkan di halaman Analisis.

## Kerangka awal

```python
import streamlit as st
from src.dashboard_stats import hitungan_harian


def ringkasan_lanjutan(code, harian):
    # hitung model di sini
    return {"lam": 0.0, "ci_low": 0.0, "ci_high": 0.0}


def tampilkan_analisis(ctx):
    harian = hitungan_harian(ctx["code"])
    st.write("Isi analisis di sini")
```

## Temuan data yang perlu diperhatikan

- Hitungan harian overdispersi pada hampir semua gunung api (indeks dispersi 2 sampai 11).
- Aktivitas bersifat episodik (misalnya Lewotobi Laki-laki: 300 kejadian pada Juni 2026,
  nol pada Oktober 2026), sehingga laju rata-rata 23 bulan bukan kondisi normal.
- Hanya 11 gunung api yang punya catatan erupsi, dan beberapa di antaranya sangat sedikit
  (Bromo 1, Sinabung 2, Dempo 8). Beri penanda data terbatas bila kurang dari 30 kejadian.
- Tambahkan `scipy` dan `statsmodels` ke `requirements.txt` bila dipakai.
