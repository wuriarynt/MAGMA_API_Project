import streamlit as st


def tampilkan(ctx=None):
    st.write(
        "MAGMARA membantu masyarakat memahami aktivitas gunung api di sekitarnya dengan "
        "membandingkan kejadian terkini terhadap pola historis, berdasarkan data MAGMA Indonesia "
        "milik PVMBG, Badan Geologi, Kementerian ESDM."
    )
    st.markdown("**Sumber data**")
    st.write("- **VAR** (Volcano Activity Report): status dan laporan aktivitas 69 gunung api.\n"
             "- **VEN** (Volcano Eruption Notice): pemberitahuan erupsi, Januari 2025 sampai Desember 2026.")
    st.markdown("**Keterbatasan**")
    st.write(
        "- Riwayat hanya sekitar 23 bulan, sehingga tidak cukup untuk menyimpulkan tren jangka panjang atau musiman.\n"
        "- Gunung api tanpa catatan erupsi tidak mengalami erupsi yang dilaporkan pada periode tersebut, "
        "bukan berarti tanpa aktivitas lain.\n"
        "- Data erupsi Gunung Ibu tidak lengkap karena pengunduhan dihentikan oleh sistem keamanan API.\n"
        "- Kejadian per hari dihitung menurut tanggal WIB."
    )
    st.warning("Aplikasi ini bukan kanal peringatan resmi. Untuk keputusan keselamatan, "
               "selalu rujuk informasi resmi MAGMA Indonesia dan arahan pemerintah daerah.")
