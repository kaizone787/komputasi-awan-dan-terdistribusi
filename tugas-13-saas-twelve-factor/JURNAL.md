# Jurnal Proses — Tugas 13

## Proses audit
- Pelanggaran yang ditemukan pertama kali vs yang baru ketemu setelah diskusi ulang:
  - **Ditemukan pertama kali (Orang 1, audit awal `bad_app.py`):**
    - Factor III: `DATABASE_URL` berisi username dan password database yang ditulis langsung di kode, dan `PAYMENT_API_KEY` berupa kunci live (`sk_live_...`) yang juga hardcoded. Endpoint payment gateway (`https://api.paymentgateway.example.com/v1/notify`) ikut tertanam di dalam fungsi.
    - Factor III: `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"` menunjuk ke folder pribadi satu developer, jadi gagal di mesin lain.
    - Factor II: `requests` diimpor tetapi tidak ada `requirements.txt` atau daftar versi di mana pun.
  - **Temuan tambahan saat membaca ulang kode:** `print(f"Menghubungkan ke database: {DATABASE_URL}")` menampilkan password database ke terminal, sehingga password bisa bocor lewat log. `requests.post(...)` juga tidak memakai `timeout`, sehingga bisa menggantung tanpa batas jika gateway tidak merespons.
  - **Baru ketemu setelah diskusi ulang kelompok:**
    - Orang 2 (review ulang `bad_app.py` vs `fixed_app.py`): `catat_log()` di `bad_app.py` tidak membuat direktori log otomatis jika belum ada dan tidak menentukan encoding file (`utf-8`).
    - Orang 4 (QA & Factor I): Folder tugas awalnya belum memiliki `.gitignore` lokal khusus Python (sudah ditambahkan oleh Orang 1) dan penamaan file bukti uji ketiga di folder `bukti/` tercatat sebagai `bukti03-uji-tanpa-env.png` (sudah diselaraskan referensinya di dokumentasi agar tautan tidak rusak).

## Proses perbaikan
- Kendala saat membuat `fixed_app.py`:
  - Menentukan perilaku jika variabel kosong. Dipilih fail-fast: aplikasi berhenti dengan `sys.exit` dan pesan yang menyebut nama variabel yang belum diset, tanpa nilai cadangan untuk kredensial.
  - Menentukan lokasi log yang portabel. Path hardcoded diganti `LOG_PATH` (env var, opsional) dengan default `logs/app.log` relatif terhadap lokasi `fixed_app.py` (memakai `os.path`), dan folder dibuat otomatis jika belum ada.
  - Endpoint payment gateway dipindah ke env var `PAYMENT_API_URL` agar bisa berbeda antara dev, staging, dan produksi.
  - Password pada `DATABASE_URL` disamarkan (`***`) saat ditampilkan.
  - `requirements.txt` mengunci `requests==2.32.5` beserta dependency turunannya (certifi, charset-normalizer, idna, urllib3) agar instalasi reproducible. Folder `venv/`, `logs/`, dan `.env` dimasukkan ke `.gitignore` agar tidak ter-commit.
- Kendala saat uji lokal dan pengambilan bukti (Windows, Python 3.14.3):
  - Perintah `cd` sempat gagal karena path contoh dari petunjuk ikut diketik apa adanya. Setelah repo di folder OneDrive ditemukan, `git pull origin main` berjalan normal (`Already up to date`).
  - Pembuatan venv sempat gagal karena salah ketik `py -mv venv venv` (seharusnya `py -m venv venv`). Setelah diperbaiki, venv aktif dan prompt berawalan `(venv)`.
  - Prompt Command Prompt Windows hanya menampilkan path, bukan `user@hostname`. Agar memenuhi ketentuan HANDBOOK, `whoami` (`asus17\dsept`) dan `hostname` (`Asus17`) dijalankan di layar yang sama sebelum perintah utama pada kedua screenshot.
  - Di Command Prompt, environment variable diset dengan `set NAMA=nilai` tanpa tanda kutip (kutip akan ikut terbaca sebagai bagian nilai). Variabel hanya berlaku di jendela terminal yang sama.
  - `.gitignore` dibuat lewat perintah `echo` agar tidak tersimpan sebagai `.gitignore.txt`.
- Hasil uji lokal:
  - `pip install -r app\requirements.txt` berhasil tanpa error (bukti 01-install-dependencies).
  - `python app\fixed_app.py` dengan env var dummy menampilkan URL database dengan password `***`, menulis log ke `app\logs\app.log`, dan isi log `Aplikasi dimulai` terbaca (bukti 02-run-fixed-app).

## Proses audit (review ulang)
- Membandingkan app/bad_app.py dengan app/fixed_app.py dan app/requirements.txt.
- Factor II: bad_app.py memakai requests tanpa deklarasi dependency. Perbaikannya berupa requirements.txt yang mengunci requests==2.32.5 beserta dependency turunannya.
- Temuan baru setelah memeriksa ulang: catat_log di bad_app.py tidak membuat folder log jika belum ada dan tidak menentukan encoding file. Di fixed_app.py, folder dibuat dengan os.makedirs dan file ditulis dengan encoding UTF-8.

## Uji tanpa environment variable
- Menjalankan app/fixed_app.py tanpa DATABASE_URL, PAYMENT_API_KEY, dan PAYMENT_API_URL di laptop LAPTOP-GQD0N8AO.
- Hasil: "ERROR: environment variable wajib belum diset: DATABASE_URL, PAYMENT_API_KEY, PAYMENT_API_URL", disertai petunjuk untuk menyetel variabel lalu menjalankan ulang.
- Kesimpulan: aplikasi fail-fast, yaitu berhenti dengan pesan yang jelas tanpa memakai kredensial cadangan.
- Bukti: bukti/bukti03-uji-tanpa-env.png
- Kendala: tidak ada.

## Laporan audit & Final QA
- Orang 2: Mengisi bagian Factor II dan Ringkasan Perubahan di `AUDIT-TEMPLATE.md`.
- Orang 3: Mengisi bagian Factor III (Config), alasan keunggulan environment variable dibanding hardcoding, dan 2 skenario kegagalan konkret di `AUDIT-TEMPLATE.md`.
- Orang 4: Mengisi identitas kelompok dan bagian Factor I (Codebase) di `AUDIT-TEMPLATE.md`; memperbarui `README.md` dengan ringkasan hasil audit, daftar bukti, dan tabel kontribusi kelompok; merapikan placeholder di `JURNAL.md`; melakukan Final QA (memastikan `app/bad_app.py` utuh, tidak ada `venv/`/`.env`/`logs/` ter-commit, keempat anggota tercatat di `git log`, dan membuat tag `tugas-13-submit`).

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-18 | Gemini | "Jelaskan konsep umum Factor III (Config) pada Twelve-Factor App dan berikan kerangka poin argumen mengapa environment variable lebih baik daripada hardcoding beserta contoh skenario risiko secara umum" | Penjelasan umum pemisahan kode dengan konfigurasi deployment serta outline struktur argumen (keamanan kredensial, fleksibilitas rotasi, dan contoh risiko kebocoran repo serta konflik lingkungan dev/staging/prod) | Memeriksa sendiri perbedaan `bad_app.py` dan `fixed_app.py` untuk mengidentifikasi variabel spesifik (`DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`, `LOG_PATH`) |
| 2026-12-19 | Antigravity (Gemini) | "Bantu susun outline Tahap 4 (Orang 4): cek kesiapan repo, struktur poin Factor I (Codebase), tabel kontribusi README, dan checklist Final QA" | Memberikan ringkasan status repo/commit dari Tahap 1–3, kerangka poin audit Factor I, serta daftar periksa Final QA (placeholder, tautan bukti, `.gitignore`, tag git) | Memverifikasi langsung isi file & `git log`, menyesuaikan catatan dengan fakta di repository (termasuk nama file `bukti/bukti03-uji-tanpa-env.png`), dan merampungkan commit serta tag `tugas-13-submit` |
