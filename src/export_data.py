import json
import time
from pathlib import Path

from .magma_client import get_data


# Lokasi penyimpanan data
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


# ==========================================
# EKSPOR DATA VAR
# ==========================================

def export_var():
    print("Mengambil data VAR dari MAGMA API...")

    data = get_data("volcano/var")

    output_file = DATA_DIR / "var_data.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print("Pengambilan data VAR berhasil!")
    print(f"Jumlah data: {len(data)}")
    print(f"File tersimpan di: {output_file}")


# ==========================================
# EKSPOR DATA VEN
# ==========================================

def export_ven():
    print("Mengambil data VEN Semeru...")

    params = {
        "code": "SMR",
        "start_date": "2026-11-11",
        "end_date": "2026-12-10",
        "page": 1
    }

    # Mengambil halaman pertama
    first_page = get_data(
        "volcano/ven/filter",
        params=params
    )

    all_data = first_page["data"]
    last_page = first_page["meta"]["last_page"]

    print(f"Total halaman: {last_page}")
    print(f"Halaman 1/{last_page} selesai")

    # Mengambil halaman berikutnya
    for page in range(2, last_page + 1):
        time.sleep(3)

        params["page"] = page

        result = get_data(
            "volcano/ven/filter",
            params=params
        )

        all_data.extend(result["data"])

        print(f"Halaman {page}/{last_page} selesai")

    # Menyusun data sebelum disimpan
    output = {
        "gunung_api": "Semeru",
        "kode": "SMR",
        "periode": {
            "mulai": "2026-11-11",
            "akhir": "2026-12-10"
        },
        "total_data": len(all_data),
        "data": all_data
    }

    # Menyimpan ke JSON
    output_file = DATA_DIR / "ven_semeru.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    print("\nEkspor VEN berhasil!")
    print(f"Total data: {len(all_data)}")
    print(f"File tersimpan di: {output_file}")


# ==========================================
# PROGRAM UTAMA
# ==========================================

if __name__ == "__main__":
    export_ven()
