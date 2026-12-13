"""Mengambil jarak bahaya dari teks rekomendasi resmi dan menyiapkan lingkaran zona."""
import re
from math import cos, radians

import numpy as np

_ANGKA = r"\d+(?:[.,]\d+)?"
_SATUAN = r"(?:km|kilometer)"
POLA_RADIUS = re.compile(
    rf"radius\s+({_ANGKA})(?:\s*(km|kilometer|meter|m)\b)?(?:\s+dan\s+({_ANGKA})\s*(km|kilometer|meter|m)\b)?",
    re.IGNORECASE,
)
POLA_JARAK = re.compile(rf"\b({_ANGKA})\s*(km|kilometer|meter)\b", re.IGNORECASE)


def _ke_float(teks):
    return float(teks.replace(",", "."))


def radius_tertulis(rekomendasi):
    """Daftar radius (km) yang disebut eksplisit dengan kata 'radius' dalam rekomendasi."""
    if not isinstance(rekomendasi, str):
        return []
    hasil = set()
    for cocok in POLA_RADIUS.finditer(rekomendasi):
        a1, s1, a2, s2 = cocok.groups()
        # angka tanpa satuan mengikuti satuan angka kedua ("radius 1 dan 2 km")
        for angka, satuan in ((a1, s1 or s2), (a2, s2)):
            if angka and satuan:
                km = _ke_float(angka)
                hasil.add(km / 1000 if satuan.lower() in ("m", "meter") else km)
    return sorted(hasil)


def tebalkan_jarak(rekomendasi):
    """Menebalkan angka jarak pada teks rekomendasi agar mudah dipindai."""
    if not isinstance(rekomendasi, str):
        return ""
    return POLA_JARAK.sub(lambda m: f"**{m.group(1)} {m.group(2)}**", rekomendasi)


def lingkaran(lat, lon, km, titik=72):
    """Koordinat poligon lingkaran berjari-jari `km` di sekitar (lat, lon)."""
    sudut = np.linspace(0, 2 * np.pi, titik)
    dlat = km / 111.32
    dlon = km / (111.32 * cos(radians(lat)))
    return list(lat + dlat * np.sin(sudut)), list(lon + dlon * np.cos(sudut))
