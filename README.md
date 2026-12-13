# MAGMARA (Magma Nusantara)

Aplikasi web untuk memahami aktivitas gunung api Indonesia berbasis data MAGMA Indonesia, PVMBG.
Dibuat untuk MAGMA API Hackathon 2026. Bukan kanal peringatan resmi PVMBG.

## Masalah
Informasi teknis kegunungapian sulit dipahami masyarakat awam.

## Fitur
- Beranda: status resmi, rekomendasi, gunung terdekat, panduan darurat.
- Peta: erupsi per 30 hari dan daftar gunung yang perlu diperhatikan.
- Analisis: ringkasan dan pola catatan erupsi, unduh CSV/PNG.

## Mode arsip (snapshot)
Aplikasi berjalan dari arsip di folder `data` dan tidak memanggil API saat dijalankan.
Setiap halaman menampilkan label waktu arsip. Peta dan foto tetap memerlukan internet.

## Pemanfaatan API MAGMA
VAR (status dan laporan aktivitas) dan VEN (pemberitahuan erupsi), diambil di sisi server
lalu disimpan sebagai arsip.

## Menjalankan
1. `pip install -r requirements.txt`
2. `streamlit run app.py`

Memperbarui arsip (opsional): salin `.env.example` menjadi `.env`, isi kredensial,
lalu jalankan skrip `src.export_data` (perlu token yang masih berlaku).

## Keterbatasan
- Arsip erupsi Januari 2025 sampai 10 Desember 2026; data Gunung Ibu tidak lengkap.

## Letak bahan pengumpulan
- Kode sumber: `app.py`, `src/`, `tampilan/`
- Arsip data: `data/`
- Dependensi: `requirements.txt`; hasil pindai: `docs/pip-audit.txt`
- Komponen dan lisensi: `docs/KOMPONEN.md`
- Demonstrasi: ISI_TAUTAN_ATAU_LOKASI
- Repositori: ISI_TAUTAN

## Komponen
Python, Streamlit, Pandas, NumPy, Plotly, Requests, python-dotenv; OpenStreetMap (ODbL);
koordinat kota dari github.com/cahyadsn/wilayah (MIT); font Archivo Black dan Poppins (OFL 1.1).

## Asisten AI
Claude (Anthropic): peninjauan kode, perbaikan tampilan, dan penyusunan dokumentasi.
ISI_ASISTEN_LAIN_JIKA_ADA
