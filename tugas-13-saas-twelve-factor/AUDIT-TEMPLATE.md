# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** Didit Septa Putra (103072400071), Alif Rifqi Pratama (103072400133), Wirajalu Setyonegoro Wibowo (103072400094), Muhammad Chaesar Pratama (103072400119)

## Factor I — Codebase

**Temuan:**
1. **Riwayat & isolasi artefak di satu repository (Git):** Seluruh berkas Tugas 13 berada di dalam satu repository Git (`komputasi-awan-dan-terdistribusi/tugas-13-saas-twelve-factor/`). Namun, pada kondisi awal folder tugas belum memiliki `.gitignore` lokal khusus Python sehingga saat developer menjalankan pengujian lokal (membuat virtual environment `venv/` atau `.venv/`, menghasilkan file cache `__pycache__/` dan `*.pyc`, menulis folder `logs/`, atau membuat file `.env`), berkas lokal/rahasia tersebut berisiko ikut ter-commit ke codebase.
2. **Pemisahan kode sumber vs artefak hasil run & bukti *before*:** Di dalam `app/`, `bad_app.py` tetap dipertahankan sebagai bukti kondisi awal (*before*), sedangkan perbaikan disimpan pada `fixed_app.py`. Tanpa disiplin penandaan dan struktur yang jelas, perubahan langsung pada file contoh asli atau *commit* yang mencampurkan konfigurasi lokal akan mengaburkan jejak audit (*one codebase, many deploys*).
3. **Disiplin version control tim:** Dalam pengerjaan kolaboratif, jika anggota tidak menjalankan `git pull` sebelum bekerja atau tidak melakukan commit bertahap atas nama masing-masing, riwayat perubahan sulit diaudit dan berisiko menimbulkan *merge conflict* pada dokumen bersama (`AUDIT-TEMPLATE.md` dan `JURNAL.md`).

**Perbaikan:**
1. **Satu codebase terpusat dengan `.gitignore` khusus:** Menambahkan berkas `tugas-13-saas-twelve-factor/.gitignore` yang mengecualikan `logs/`, `venv/`, `.venv/`, `__pycache__/`, `*.pyc`, dan `.env` agar artefak lokal dan kredensial tidak pernah masuk ke repository Git.
2. **Menjaga `app/bad_app.py` tetap utuh:** Tidak satu baris pun pada `app/bad_app.py` diubah oleh kelompok sehingga tetap valid sebagai bukti *before*. Seluruh perbaikan diisolasi ke `app/fixed_app.py` dan `app/requirements.txt`, yang dapat di-deploy ulang ke berbagai lingkungan (Windows, Linux, macOS, *dev/staging/production*) cukup dengan mengganti environment variable tanpa mengubah kode.
3. **Disiplin alur Git & commit bertahap per anggota:** Pengerjaan dilakukan secara estafet searah di branch `main` (Tahap 1 → Tahap 2 → Tahap 3 → Tahap 4) dengan setiap anggota melakukan `git pull origin main` sebelum bekerja dan commit atas nama/akun Git masing-masing. Versi akhir pengumpulan ditandai dengan Git Tag `tugas-13-submit` agar rilis tugas dapat ditelusuri secara pasti di riwayat repository.

## Factor II — Dependencies

**Temuan:** bad_app.py memakai library requests, tetapi tidak dicantumkan di file dependency mana pun. Di komputer baru yang belum memasang requests, aplikasi gagal dengan ModuleNotFoundError, dan versi yang terpasang bisa berbeda antar komputer.


**Perbaikan:** requests dideklarasikan di app/requirements.txt dengan versi terkunci (requests==2.32.5), lalu dipasang dengan pip install -r app/requirements.txt.

## Factor III — Config

**Temuan 1:** Kredensial dan endpoint layanan eksternal ditulis langsung (hardcoded) di dalam `app/bad_app.py`, yaitu:
- `DATABASE_URL = "postgresql://admin:SuperSecret123@db.internal.foodgo.com:5432/orders"` (memuat username dan password database secara terbuka).
- `PAYMENT_API_KEY = "sk_live_4f9a8b2c1d3e4f5a6b7c8d9e0f1a2b3c"` (API key produksi/live).
- Endpoint payment gateway `"https://api.paymentgateway.example.com/v1/notify"` yang tertanam langsung di dalam fungsi `kirim_notifikasi_pembayaran()`.

**Perbaikan 1:** Seluruh kredensial dan endpoint dipindahkan ke environment variable (`DATABASE_URL`, `PAYMENT_API_KEY`, dan `PAYMENT_API_URL`) yang dibaca melalui `os.environ` pada fungsi `muat_konfigurasi()` di `app/fixed_app.py`. Ditambahkan validasi *fail-fast* (`sys.exit`) agar aplikasi langsung berhenti dengan pesan error yang jelas jika ada variabel wajib yang kosong, tanpa menyediakan nilai cadangan (*fallback*) hardcoded. Selain itu, password pada `DATABASE_URL` disamarkan menjadi `***` melalui fungsi `sembunyikan_password()` sebelum ditampilkan ke terminal.

**Temuan 2:** Path file log di-hardcode ke direktori pribadi satu mesin developer, yaitu `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"`. Path ini bergantung pada sistem operasi (macOS) dan nama akun lokal tertentu, sehingga akan gagal (`FileNotFoundError`) saat dijalankan di mesin developer lain maupun di server produksi.

**Perbaikan 2:** `LOG_PATH` diubah menjadi konfigurasi berbasis environment variable yang bersifat opsional (`os.environ.get("LOG_PATH", DEFAULT_LOG_PATH)`). Jika tidak diset, aplikasi menggunakan path default yang portabel secara lintas OS, yakni folder `logs/app.log` yang relatif terhadap lokasi `fixed_app.py` menggunakan `os.path`. Fungsi `catat_log()` juga diperbaiki agar otomatis membuat direktori dengan `os.makedirs(..., exist_ok=True)` dan menulis log dengan encoding `utf-8`.

### Mengapa Environment Variable Lebih Unggul daripada Hardcoding

Menyimpan konfigurasi di environment variable memisahkan secara tegas antara **kode aplikasi** (yang identik di semua lingkungan) dengan **konfigurasi deployment** (yang selalu berbeda antara *development*, *staging*, dan *production*). Pendekatan ini jauh lebih aman karena rahasia tidak pernah ikut tercatat di riwayat Git, lebih fleksibel saat rotasi kredensial (cukup ubah env var lalu restart tanpa mengubah kode), dan memastikan satu codebase yang sama dapat langsung di-deploy ke berbagai mesin atau server tanpa perlu menyunting file sumber.

**Skenario Kegagalan Konkret jika Prinsip Ini Dilanggar:**
1. **Kebocoran Kredensial saat Repository Dipublikasikan atau Diakses Pihak Lain:** Jika `DATABASE_URL` dan `PAYMENT_API_KEY` (`sk_live_...`) di-hardcode lalu ter-commit ke Git, kredensial tersebut akan tersimpan permanen di *commit history*. Apabila repo tidak sengaja dibuat publik atau akun developer bocor, penyerang dapat langsung mengakses database produksi dan menyalahgunakan API pembayaran live untuk melakukan transaksi ilegal.
2. **Kegagalan Deployment Lintas Lingkungan (Dev/Staging/Produksi):** Ketika kode yang berisi endpoint produksi dan path `/Users/developer-a/...` di-deploy ke server Linux atau dijalankan di laptop developer lain (misalnya Windows), aplikasi akan langsung crash karena direktori tersebut tidak ada. Selain itu, saat tim melakukan pengujian di lingkungan *staging*, aplikasi berisiko tetap menembak database atau payment gateway produksi karena URL dan API key-nya tertanam mati di dalam kode.

## Ringkasan Perubahan di `fixed_app.py`

1. DATABASE_URL dibaca dari environment variable, tidak lagi ditulis di kode.
2. PAYMENT_API_KEY dibaca dari environment variable.
3. URL payment gateway yang sebelumnya ditulis langsung di requests.post kini dibaca dari PAYMENT_API_URL.
4. LOG_PATH tidak lagi terikat ke folder developer-a, bisa diatur dengan default folder logs di sebelah fixed_app.py.
5. Aplikasi berhenti dengan pesan jelas jika variabel wajib belum diset.
6. Password database disamarkan (***) saat URL ditampilkan di layar.
7. Permintaan ke payment gateway diberi timeout 10 detik agar tidak menunggu tanpa batas.
8. Folder log dibuat otomatis jika belum ada, dan file log ditulis dengan encoding UTF-8.
