# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance
- Kendala saat konfigurasi upstream:
  1. Skeleton awal tidak menyertakan `app/Dockerfile`, padahal `docker-compose.yml` memakai `build: ./app`. Dockerfile dibuat sendiri (base `python:3.12-slim`, `WORKDIR /app`, `COPY app.py .`, menjalankan `python3 app.py`).
  2. Format response `app/app.py` (`Ditangani oleh instance: <INSTANCE_ID>`) harus cocok persis dengan parser di `load_test.py`, sehingga ketiga file dikerjakan bersamaan.
  3. Nama upstream di `nginx.conf` (`app_backend`) harus sama persis dengan yang dipakai di `proxy_pass http://app_backend;`.
  4. Docker Compose menampilkan peringatan `the attribute 'version' is obsolete`. Peringatan ini tidak memengaruhi hasil, karena atribut `version` diabaikan.
- Hasil setup: `docker compose ps` menampilkan 4 container berstatus `Up` (`app1`, `app2`, `app3`, `nginx`), dan Nginx membuka port `8080->80`. Bukti: `bukti/01-horizontal-3-ps.png`.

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
- Distribusi request per instance: 
## Hasil Load Test Horizontal (4 instance)
**Bukti:** `bukti/03-horizontal-4-ps.png` dan `bukti/03-horizontal-4-loadtest.png`
![horizontal-4-ps](bukti/03-horizontal-4-ps.png)
![horizontal-4-loadtest](bukti/03-horizontal-4-loadtest.png)
| Metrik | Hasil |
|---|---|
| Hit `app1` | 75 request (25,0%) |
| Hit `app2` | 75 request (25,0%) |
| Hit `app3` | 75 request (25,0%) |
| Hit `app4` | 75 request (25,0%) |
| Total sukses | 300 |
| Error | 0 |
| Total durasi (detik) | 1,34 |
| Rata-rata latensi (ms) | 123,40 |

- Scale-up dilakukan dengan menambah service `app4` (`INSTANCE_ID=app4`, `PORT=8000`) di `docker-compose.yml`, memasukkan `app4` ke `depends_on` Nginx, dan menambah `server app4:8000;` pada blok upstream `nginx/nginx.conf`.
- Distribusi request: terbagi rata 75 : 75 : 75 : 75 sesuai algoritma round-robin. Tidak ada request yang gagal.
- Durasi (1,34 s) dan latensi (123,40 ms) lebih tinggi daripada pengujian 3 instance (0,79 s dan 64,05 ms). Penyebab yang mungkin: seluruh container berjalan di satu laptop sehingga berbagi CPU yang sama, dan kondisi mesin pada tiap sesi pengujian bisa berbeda. [Tulis kendala yang kamu alami, mis. error indentasi YAML di docker-compose.yml. Kalau tidak ada, tulis "tidak ada kendala berarti".]

## Hasil Uji Failover (1 instance mati)
**Bukti:** `bukti/02-failover-stop-instance.png`
![failover-stop-instance](bukti/02-failover-stop-instance.png)
| Metrik | Hasil |
|---|---|
| Hit `app1` | 150 request (50,0%) |
| Hit `app2` | 0 request (instance dihentikan) |
| Hit `app3` | 150 request (50,0%) |
| Total sukses | 300 |
| Error | 0 |
| Total durasi (detik) | 4,21 |
| Rata-rata latensi (ms) | 413,27 |

- Skenario: `app2` dihentikan dengan `docker compose stop app2` [tulis kapan: sebelum load test dimulai / saat load test berjalan], lalu `python3 load_test.py` dijalankan (300 request, 30 thread).
- Perilaku pengalihan Nginx: seluruh 300 request berhasil dilayani. Trafik yang semula dibagi ke tiga instance dialihkan ke `app1` dan `app3`, masing-masing 150 request. Tidak ada error 502 yang tercatat.
- Dampak performa: durasi naik dari 0,79 detik menjadi 4,21 detik dan latensi rata-rata naik dari 64,05 ms menjadi 413,27 ms. Dugaan penyebabnya adalah Nginx sempat mencoba menghubungi `app2` yang sudah mati sebelum meneruskan request ke instance lain. Dugaan ini belum diverifikasi lewat log Nginx.

## Hasil Vertical Scaling (1 instance besar)
- Latensi/kegagalan dibanding horizontal: ...

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
