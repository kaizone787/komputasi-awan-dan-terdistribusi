# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** [nama kelompok]

## Factor I — Codebase

**Temuan:** [apakah ada masalah terkait satu codebase/version control di sini atau di alur kerja kelompok kalian sendiri?]

**Perbaikan:** [...]

## Factor II — Dependencies

**Temuan:** bad_app.py memakai library requests, tetapi tidak dicantumkan di file dependency mana pun. Di komputer baru yang belum memasang requests, aplikasi gagal dengan ModuleNotFoundError, dan versi yang terpasang bisa berbeda antar komputer.


**Perbaikan:** requests dideklarasikan di app/requirements.txt dengan versi terkunci (requests==2.32.5), lalu dipasang dengan pip install -r app/requirements.txt.


**Temuan 1:** [kredensial/endpoint apa yang hardcoded?]
**Perbaikan 1:** [bagaimana caranya lewat environment variable]

**Temuan 2:** [path lokal apa yang hardcoded?]
**Perbaikan 2:** [...]

## Ringkasan Perubahan di `fixed_app.py`

1. DATABASE_URL dibaca dari environment variable, tidak lagi ditulis di kode.
2. PAYMENT_API_KEY dibaca dari environment variable.
3. URL payment gateway yang sebelumnya ditulis langsung di requests.post kini dibaca dari PAYMENT_API_URL.
4. LOG_PATH tidak lagi terikat ke folder developer-a, bisa diatur dengan default folder logs di sebelah fixed_app.py.
5. Aplikasi berhenti dengan pesan jelas jika variabel wajib belum diset.
6. Password database disamarkan (***) saat URL ditampilkan di layar.
7. Permintaan ke payment gateway diberi timeout 10 detik agar tidak menunggu tanpa batas.
8. Folder log dibuat otomatis jika belum ada, dan file log ditulis dengan encoding UTF-8.
