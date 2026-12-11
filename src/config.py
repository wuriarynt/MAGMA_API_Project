
import os
from dotenv import load_dotenv

# Membaca variabel dari file .env
load_dotenv()

# Mengambil kredensial MAGMA API
MAGMA_APP_ID = os.getenv("MAGMA_APP_ID")
MAGMA_SECRET_KEY = os.getenv("MAGMA_SECRET_KEY")

# Memastikan kredensial tersedia
if not MAGMA_APP_ID or not MAGMA_SECRET_KEY:
    raise ValueError("Kredensial MAGMA API belum ditemukan. Periksa file .env.")
