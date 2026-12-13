import json
from datetime import datetime, timezone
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
    sementara = output_file.with_suffix(".tmp")

    with open(sementara, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    sementara.replace(output_file)

    # Catat waktu pengambilan agar aplikasi dapat menampilkan kapan status resmi diambil.
    meta = DATA_DIR / "var_meta.json"
    meta.write_text(
        json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat()}, indent=4),
        encoding="utf-8",
    )

    print("Pengambilan data VAR berhasil!")
    print(f"Jumlah data: {len(data)}")
    print(f"File tersimpan di: {output_file}")


if __name__ == "__main__":
    export_var()
