
import json
import time
from pathlib import Path

from src.magma_client import get_data

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = DATA_DIR / "ven_all"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = "2025-01-01"
END_DATE = "2026-12-10"
DELAY = 3

# Baca daftar gunung yang memiliki data VEN
with open(DATA_DIR / "ven_coverage.json", "r", encoding="utf-8") as file:
    volcanoes = json.load(file)

# Hanya ambil gunung dengan total data lebih dari 0
volcanoes = [
    v for v in volcanoes
    if v["total_data"] > 0
]

print(f"Jumlah gunung yang akan diunduh: {len(volcanoes)}")
print(f"Total catatan berdasarkan pemeriksaan: {sum(v['total_data'] for v in volcanoes)}")

for index, volcano in enumerate(volcanoes, start=1):
    code = volcano["code"]
    name = volcano["nama"]
    total_pages = volcano["total_halaman"]
    total_data = volcano["total_data"]

    output_file = OUTPUT_DIR / f"ven_{code}.json"
    temp_file = OUTPUT_DIR / f"ven_{code}.tmp"

    print(f"\n[{index}/{len(volcanoes)}] {name} ({code})")

    # Periksa apakah file sudah pernah diunduh
    if output_file.exists():
        print("Data sudah tersedia, dilewati.")
        continue

    # Periksa apakah ada hasil unduhan yang belum selesai
    if temp_file.exists():
        with open(temp_file, "r", encoding="utf-8") as file:
            result = json.load(file)

        all_data = result["data"]
        downloaded_pages = result["halaman_terunduh"]

        print(f"Melanjutkan dari halaman {downloaded_pages + 1}...")

    else:
        all_data = []
        downloaded_pages = 0

    # Unduh halaman yang belum selesai
    for page in range(downloaded_pages + 1, total_pages + 1):
        time.sleep(DELAY)

        params = {
            "code": code,
            "start_date": START_DATE,
            "end_date": END_DATE,
            "page": page
        }

        try:
            response = get_data("volcano/ven/filter", params=params)
            page_data = response["data"]

            all_data.extend(page_data)

            result = {
                "gunung_api": name,
                "kode": code,
                "periode": {
                    "mulai": START_DATE,
                    "akhir": END_DATE
                },
                "total_data": total_data,
                "total_halaman": total_pages,
                "halaman_terunduh": page,
                "data": all_data
            }

            # Simpan progres setiap halaman
            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(result, file, indent=4, ensure_ascii=False)

            print(
                f"Halaman {page}/{total_pages} selesai "
                f"({len(all_data)} catatan)"
            )

        except Exception as error:
            print(f"\nPengunduhan gagal pada {name}, halaman {page}.")
            print(f"Detail: {error}")
            print("Progres tersimpan. Jalankan kembali script untuk melanjutkan.")
            raise SystemExit(1)

    # Periksa jumlah data sebelum menyelesaikan file
    id_unik = {item["id"] for item in all_data}
    if len(id_unik) != total_data:
        print(
            f"ID unik {len(id_unik)} tidak sama dengan total katalog {total_data} "
            f"(data mentah {len(all_data)})."
        )
        print("Kemungkinan paginasi bergeser. File sementara dipertahankan.")
        raise SystemExit(1)

    # Ubah file sementara menjadi file final
    temp_file.replace(output_file)

    print(f"Pengunduhan {name} berhasil!")
    print(f"Total data: {len(all_data)}")
    print(f"File: {output_file}")

print("\n" + "=" * 45)
print("SELURUH PENGUNDUHAN SELESAI!")
print(f"Jumlah gunung: {len(volcanoes)}")
print(f"Folder penyimpanan: {OUTPUT_DIR}")
