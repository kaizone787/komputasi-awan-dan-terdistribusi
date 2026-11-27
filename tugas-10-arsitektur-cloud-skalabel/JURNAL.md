# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance
- Kendala saat konfigurasi upstream: ...

## Hasil Load Test Horizontal (3 instance)
**Bukti:** `bukti/01-horizontal-3-ps.png` dan `bukti/01-horizontal-3-loadtest.png`
![horizontal-3-ps](bukti/01-horizontal-3-ps.png)
![horizontal-3-loadtest](bukti/01-horizontal-3-loadtest.png)
| Metrik | Hasil |
|---|---|
| Hit `app1` | 100 request (33,3%) |
| Hit `app2` | 100 request (33,3%) |
| Hit `app3` | 100 request (33,3%) |
| Total sukses | 300 |
| Error | 0 |
| Total durasi (detik) | 0,79 |
| Rata-rata latensi (ms) | 64,05 |

- Distribusi request per instance: terbagi rata 100 : 100 : 100. Hal ini sesuai algoritma bawaan Nginx, yaitu *round-robin*, yang menyerahkan request ke backend secara bergiliran. Tidak ada request yang gagal.
- Latensi 64,05 ms terdiri dari sekitar 50 ms beban simulasi (`time.sleep(0.05)` di `app.py`) ditambah sekitar 14 ms overhead Nginx, jaringan Docker, dan antrean thread.

---
## Hasil Setelah Scale-up (4 instance)
- Distribusi request per instance: ...

## Hasil Vertical Scaling (1 instance besar)
- Latensi/kegagalan dibanding horizontal: ...

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
