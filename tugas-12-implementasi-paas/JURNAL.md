# Jurnal Proses — Tugas 12

## Persiapan & Uji Lokal (Tahap 1 — Orang 1)
- **Pelaksana:** Didit Septa Putra (103072400071)
- **Implementasi `app/app.py`:**
  - Mengisi konstanta `NAMA_KELOMPOK` dengan identitas lengkap Kelompok FoodGo beserta nama dan NIM keempat anggota.
  - Melengkapi route `/` agar mengembalikan halaman HTML ringkas yang menampilkan `NAMA_KELOMPOK`, waktu server saat ini (`datetime.datetime.now()`), serta tautan ke endpoint `/health`.
  - Melengkapi route `/health` agar mengembalikan respons JSON (`jsonify`) berisi `status: "ok"`, `service: "foodgo-paas-flask"`, `kelompok`, dan `timestamp` dalam format ISO-8601.
  - Mempertahankan pembacaan `PORT` dari environment variable (`int(os.environ.get("PORT", 5000))`) dan `app.run(host="0.0.0.0", port=port)` agar siap dideploy ke platform PaaS.
- **Lingkungan & Hasil Uji Lokal (Windows, `Asus17`, Python 3.14.3):**
  - Membuat virtual environment di `app/venv` menggunakan `py -m venv venv` (folder `venv/` dipastikan terabaikan oleh `.gitignore` sehingga tidak ikut ter-commit).
  - Memasang dependensi dari `app/requirements.txt` (`flask==3.0.3`, `gunicorn==22.0.0` beserta dependensi turunannya) — selesai tanpa error.
  - Menjalankan `python app.py`: server Flask berjalan pada `0.0.0.0` (`http://127.0.0.1:5000` / `http://localhost:5000`).
  - Uji `GET /` (`curl.exe -i http://localhost:5000/`): mengembalikan `HTTP/1.1 200 OK` (`text/html; charset=utf-8`) dengan nama kelompok dan waktu server yang valid.
  - Uji `GET /health` (`curl.exe -i http://localhost:5000/health`): mengembalikan `HTTP/1.1 200 OK` (`application/json`) dengan `{"status": "ok", ...}` beserta `timestamp`.
  - **Bukti:** [`bukti/01-uji-lokal.png`](bukti/01-uji-lokal.png).
- **Kendala lokal & solusi:**
  - Alias `python` di PATH Windows sempat mengarah ke Microsoft Store, sehingga pembuatan virtual environment dilakukan memakai `py -m venv venv` dan pengujian dijalankan menggunakan interpreter di dalam `app/venv`.

## Platform PaaS dipilih
- Nama platform & alasan: ...

## Kendala saat deploy
- Error build/start yang ditemui dan cara mengatasinya: ...

## Link aplikasi aktif
- ...

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-25 | Antigravity (Gemini) | "Bantu orientasi pengerjaan Tahap 1 (Orang 1) Tugas 12 sesuai pembagian tugas: struktur implementasi route Flask `/` dan `/health`, uji lokal `venv`, dan checklist handoff ke Orang 2" | Memberikan panduan urutan pengerjaan Tahap 1, contoh struktur respons HTML/JSON untuk endpoint Flask yang kompatibel dengan PaaS (`PORT` env var & `0.0.0.0`), serta checklist verifikasi `venv` dan bukti uji lokal | Menyesuaikan `NAMA_KELOMPOK`, format respons `/` dan `/health` di `app/app.py`, melakukan instalasi `venv` dan pengujian langsung di `http://localhost:5000` pada mesin `Asus17`, mengambil bukti `bukti/01-uji-lokal.png`, serta mencatat hasil dan kendala aktual di `JURNAL.md` |
