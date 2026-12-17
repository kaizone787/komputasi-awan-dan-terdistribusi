"""
Tugas 13 - Versi perbaikan dari bad_app.py (Twelve-Factor App, Factor I-III)

Perubahan utama:
- Factor II (Dependencies): paket `requests` kini dideklarasikan & dikunci
  versinya di app/requirements.txt.
- Factor III (Config): DATABASE_URL, PAYMENT_API_KEY, dan PAYMENT_API_URL dibaca
  dari environment variable. Aplikasi berhenti dengan pesan jelas (fail-fast)
  jika salah satunya tidak diset, tanpa fallback kredensial di dalam kode.
- Path log tidak lagi menunjuk ke folder milik satu developer; dibaca dari
  LOG_PATH atau default relatif terhadap lokasi file ini (portabel di OS apa pun).

Cara menjalankan (Linux/macOS):
    export DATABASE_URL="postgresql://user:password@localhost:5432/orders"
    export PAYMENT_API_KEY="isi-api-key-di-sini"
    export PAYMENT_API_URL="https://api.paymentgateway.example.com/v1/notify"
    python app/fixed_app.py
"""

import os
import sys
from urllib.parse import urlsplit

import requests

# Variabel yang wajib ada. Tidak ada nilai default untuk kredensial/endpoint.
REQUIRED_ENV_VARS = ("DATABASE_URL", "PAYMENT_API_KEY", "PAYMENT_API_URL")

# Lokasi log: bisa diatur lewat LOG_PATH, default portabel di sebelah file ini.
DEFAULT_LOG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "logs", "app.log"
)


def muat_konfigurasi():
    """Baca konfigurasi dari environment variable; hentikan aplikasi jika ada yang kosong."""
    kosong = [nama for nama in REQUIRED_ENV_VARS if not os.environ.get(nama, "").strip()]
    if kosong:
        sys.exit(
            "ERROR: environment variable wajib belum diset: "
            + ", ".join(kosong)
            + "\nSet dulu variabel tersebut (lihat petunjuk di bagian atas file ini), lalu jalankan ulang."
        )
    return {
        "database_url": os.environ["DATABASE_URL"],
        "payment_api_key": os.environ["PAYMENT_API_KEY"],
        "payment_api_url": os.environ["PAYMENT_API_URL"],
        "log_path": os.environ.get("LOG_PATH", DEFAULT_LOG_PATH),
    }


def sembunyikan_password(url):
    """Kembalikan URL database tanpa password agar aman ditampilkan/dicatat."""
    bagian = urlsplit(url)
    if bagian.password:
        host = bagian.hostname or ""
        if bagian.port:
            host += f":{bagian.port}"
        return bagian._replace(netloc=f"{bagian.username}:***@{host}").geturl()
    return url


def kirim_notifikasi_pembayaran(config, user_id, jumlah):
    """Kirim notifikasi ke payment gateway eksternal (contoh saja, tidak benar-benar dipanggil)."""
    response = requests.post(
        config["payment_api_url"],
        headers={"Authorization": f"Bearer {config['payment_api_key']}"},
        json={"user_id": user_id, "jumlah": jumlah},
        timeout=10,
    )
    return response.status_code


def catat_log(config, pesan):
    """Tulis log ke LOG_PATH; folder dibuat otomatis jika belum ada."""
    folder = os.path.dirname(config["log_path"])
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(config["log_path"], "a", encoding="utf-8") as f:
        f.write(pesan + "\n")


if __name__ == "__main__":
    config = muat_konfigurasi()
    print(f"Menghubungkan ke database: {sembunyikan_password(config['database_url'])}")
    catat_log(config, "Aplikasi dimulai")
    print(f"Log ditulis ke: {config['log_path']}")
