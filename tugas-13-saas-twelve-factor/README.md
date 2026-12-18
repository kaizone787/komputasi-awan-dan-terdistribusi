# Tugas 13 (Pekan 13) — SaaS & Twelve-Factor App

**Materi terkait:** Software as a Service (SaaS), Twelve-Factor App Methodology.

## Studi Kasus

Aplikasi SaaS sering **rusak saat dipindahkan** dari laptop developer ke lingkungan produksi ("kerja di laptop saya, kok di server error?"). Penyebab paling umum: konfigurasi hardcoded, dependency tidak terkunci versinya, dan asumsi lingkungan lokal yang tidak berlaku di server.

## Tugas Kelompok

Di folder `app/` disediakan **aplikasi contoh yang sengaja melanggar beberapa prinsip Twelve-Factor App** (`bad_app.py`). Tugas kalian:

1. **Audit** — temukan dan catat pelanggaran terhadap 3 faktor berikut (fokus tugas ini, sesuai arahan materi):
   - **Factor I — Codebase**: satu codebase yang dilacak di version control, banyak deploy.
   - **Factor II — Dependencies**: deklarasikan & isolasi dependency secara eksplisit, jangan asumsikan package "sudah pasti ada" di sistem.
   - **Factor III — Config**: simpan konfigurasi (kredensial, endpoint, feature flag) di **environment variable**, bukan hardcoded di kode.
2. **Perbaiki** `bad_app.py` menjadi versi yang sesuai Twelve-Factor App — simpan versi perbaikan sebagai `app/fixed_app.py` (biarkan `bad_app.py` apa adanya sebagai bukti "before").
3. Tulis **laporan audit** (gunakan [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md)) yang memetakan tiap pelanggaran ke perbaikannya.

## Petunjuk yang Harus Dicari di `bad_app.py`

Tanpa memberi tahu semua jawabannya (kalian yang harus menemukan), berikut kategori masalah yang perlu diwaspadai:
- Kredensial atau URL database yang ditulis langsung di kode.
- Dependency yang diimpor tapi tidak dicantumkan versinya di manapun (atau tidak ada `requirements.txt` sama sekali).
- Asumsi path file lokal (mis. `/Users/nama-developer/...`) yang tidak akan ada di server lain.

## Struktur Submission

```
tugas-13-saas-twelve-factor/
├── README.md          # Ringkasan hasil audit
├── AUDIT-TEMPLATE.md   # Isi dan simpan sebagai laporan audit
├── JURNAL.md
├── app/
│   ├── bad_app.py      # JANGAN diubah - bukti "before"
│   ├── fixed_app.py     # Versi perbaikan kalian
│   └── requirements.txt # Dependency dengan versi terkunci (bagian dari perbaikan)
└── bukti/
```

## Rubrik Penilaian (Tugas 13)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Kelengkapan temuan audit | 30% | Semua pelanggaran utama di 3 faktor (Codebase, Dependencies, Config) ditemukan |
| Kualitas perbaikan (`fixed_app.py`) | 35% | Config lewat env var, dependency terkunci versi, tidak ada path hardcoded |
| Kejelasan laporan audit | 20% | Pemetaan pelanggaran → perbaikan jelas dan spesifik |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI daftar 12 faktor secara umum untuk orientasi; **tidak boleh** meminta AI menemukan pelanggaran di `bad_app.py` atau menuliskan isi `fixed_app.py` untuk kalian. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `AUDIT-TEMPLATE.md` wajib menjelaskan **kenapa** menyimpan config di environment variable lebih baik daripada hardcoded — termasuk skenario konkret yang bisa gagal jika prinsip ini dilanggar (mis. kredensial ter-commit ke repo publik — akan dibahas lebih dalam di Tugas 14).

## Ringkasan Hasil Audit

Seluruh temuan lengkap beserta pemetaan pelanggaran ke perbaikan terdokumentasi di [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md). Ringkasan singkat hasil audit `app/bad_app.py` terhadap Factor I–III:

| Faktor Twelve-Factor | Pelanggaran / Temuan Utama | Perbaikan yang Diterapkan |
|---|---|---|
| **Factor I — Codebase** | Folder tugas belum memiliki `.gitignore` lokal khusus Python untuk mencegah artefak uji (`venv/`, `logs/`, `.env`, `__pycache__/`) ikut ter-commit; diperlukan disiplin pemisahan bukti *before* (`bad_app.py`) dan alur commit kolaboratif | Menambahkan `.gitignore` khusus di `tugas-13-saas-twelve-factor/`, menjaga `app/bad_app.py` utuh tanpa diubah, memisahkan perbaikan ke `app/fixed_app.py` & `app/requirements.txt`, menerapkan commit estafet per anggota di Git, dan menandai rilis dengan tag `tugas-13-submit` |
| **Factor II — Dependencies** | Library `requests` diimpor oleh `bad_app.py` tanpa dideklarasikan atau dikunci versinya di file dependency mana pun | Mendeklarasikan `requests==2.32.5` beserta dependency turunannya (`certifi`, `charset-normalizer`, `idna`, `urllib3`) dengan versi terkunci di [`app/requirements.txt`](app/requirements.txt) |
| **Factor III — Config** | `DATABASE_URL` (dengan username & password), `PAYMENT_API_KEY` (`sk_live_...`), endpoint payment gateway, dan `LOG_PATH` (`/Users/developer-a/...`) ditulis hardcoded di dalam kode; URL database dicetak apa adanya ke terminal dan `requests.post` tanpa `timeout` | Memindahkan kredensial & endpoint ke environment variable (`DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`) dengan validasi *fail-fast* (`sys.exit`), menjadikan `LOG_PATH` opsional dengan default relatif portabel lintas OS (`os.path`), menyamarkan password database (`***`), membuat folder log otomatis (`UTF-8`), dan menambah `timeout=10` di [`app/fixed_app.py`](app/fixed_app.py) |

### Bukti Pengujian
- [`bukti/01-install-dependencies.png`](bukti/01-install-dependencies.png) — Instalasi dependency terkunci dari `app/requirements.txt` di virtual environment lokal.
- [`bukti/02-run-fixed-app.png`](bukti/02-run-fixed-app.png) — Eksekusi `app/fixed_app.py` dengan environment variable lokal (password disamarkan, log tertulis ke path portabel).
- [`bukti/bukti03-uji-tanpa-env.png`](bukti/bukti03-uji-tanpa-env.png) — Uji negatif `app/fixed_app.py` tanpa environment variable wajib (*fail-fast* dengan pesan error jelas).

## Tabel Kontribusi Kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Didit Septa Putra | 103072400071 | Audit awal `app/bad_app.py`; membuat `app/requirements.txt` (versi terkunci) & `app/fixed_app.py` (env var, fail-fast, masking password, path log portabel, timeout); menambahkan `.gitignore`; menjalankan uji lokal & bukti `01-install-dependencies.png` dan `02-run-fixed-app.png`; mengisi bagian awal `JURNAL.md` |
| Alif Rifqi Pratama | 103072400133 | Review ulang `bad_app.py` vs `fixed_app.py`; melakukan uji negatif tanpa environment variable (`bukti/bukti03-uji-tanpa-env.png`); menulis bagian **Factor II — Dependencies** dan **Ringkasan Perubahan** di `AUDIT-TEMPLATE.md`; melengkapi catatan review ulang & uji tanpa env di `JURNAL.md` |
| Wirajalu Setyonegoro Wibowo | 103072400094 | Menulis audit **Factor III — Config** (Temuan & Perbaikan 1–2) serta analisis wajib **Mengapa Environment Variable Lebih Unggul daripada Hardcoding** dan skenario kegagalan konkret di `AUDIT-TEMPLATE.md`; mengisi Log Penggunaan AI di `JURNAL.md` |
| Muhammad Chaesar Pratama | 103072400119 | Melengkapi identitas kelompok & audit **Factor I — Codebase** di `AUDIT-TEMPLATE.md`; menambahkan **Ringkasan Hasil Audit** & **Tabel Kontribusi Kelompok** di `README.md`; merapikan `JURNAL.md` (menghapus placeholder, mencatat temuan QA & Log Penggunaan AI); melakukan Final QA & membuat git tag `tugas-13-submit` |
