"""Daftar kota dan perhitungan jarak ke gunung api terdekat."""
import csv
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

# 514 kabupaten/kota. Koordinat: github.com/cahyadsn/wilayah (MIT, (c) Cahya DSN).
with open(Path(__file__).resolve().parent.parent / "data" / "kota.csv", encoding="utf-8") as _berkas:
    KOTA = {r["nama"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(_berkas)}


def jarak_km(lat1, lon1, lat2, lon2):
    """Jarak lingkaran besar (haversine) dalam kilometer."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(a))


def gunung_terdekat(nama_kota, gunung_list, jumlah=3):
    """Mengembalikan gunung api terdekat dari kota, lengkap dengan jaraknya."""
    lat, lon = KOTA[nama_kota]
    hasil = [
        {**g, "jarak_km": jarak_km(lat, lon, g["latitude"], g["longitude"])}
        for g in gunung_list
        if g.get("latitude") is not None and g.get("longitude") is not None
    ]
    return sorted(hasil, key=lambda g: g["jarak_km"])[:jumlah]
