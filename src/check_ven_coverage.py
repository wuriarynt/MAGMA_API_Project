
import json
import time
from pathlib import Path

from src.magma_client import get_data

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Baca daftar 69 gunung api dari data VAR
with open(DATA_DIR / "var_data.json", "r", encoding="utf-8") as file:
    volcanoes = json.load(file)

results = []

output_file = DATA_DIR / "ven_coverage.json"

for i, volcano in enumerate(volcanoes, start=1):
    code = volcano["gunung_api"]["code"]
    name = volcano["gunung_api"]["nama"]

    print(f"\n[{i}/{len(volcanoes)}] Memeriksa {name} ({code})...")

    # Jeda minimal 3 detik antar-request
    time.sleep(3)

    params = {
        "code": code,
        "start_date": "2025-01-01",
        "end_date": "2026-12-10",
        "page": 1
    }

    try:
        data = get_data("volcano/ven/filter", params=params)

        item = {
            "code": code,
            "nama": name,
            "total_data": data["meta"]["total"],
            "total_halaman": data["meta"]["last_page"]
        }

        results.append(item)

        print(
            f"Total data: {item['total_data']}, "
            f"Halaman: {item['total_halaman']}"
        )

        # Simpan progres setiap gunung
        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4, ensure_ascii=False)

    except Exception as error:
        print(f"Terjadi kesalahan pada {name}: {error}")
        print("Proses dihentikan agar aman. Hasil sebelumnya tetap tersimpan.")
        break

print("\nPemeriksaan selesai.")
print(f"Gunung berhasil diperiksa: {len(results)}")
print(f"File progres: {output_file}")
