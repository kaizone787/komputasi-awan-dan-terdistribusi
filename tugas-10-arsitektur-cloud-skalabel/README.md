# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

## Studi Kasus

Situs web tiket konser "TicketGo" **mogok total** karena tidak mampu menangani lonjakan **1 juta pengguna dalam 1 menit** saat penjualan tiket dibuka (fenomena *thundering herd*). Server tunggal mereka kehabisan koneksi dan CPU 100% dalam hitungan detik.

## Tugas Kelompok

Simulasikan (di laptop, memakai Docker Compose) sebuah arsitektur dengan **Load Balancer** di depan **beberapa instance aplikasi identik**, lalu buktikan dengan load test sederhana bahwa distribusi beban benar-benar terjadi.

### Yang Sudah Disediakan

- `app/app.py` — skeleton server HTTP super sederhana yang mengembalikan ID instance-nya sendiri (supaya kalian bisa melihat request mana ditangani instance mana).
- `nginx/nginx.conf` — skeleton konfigurasi Nginx sebagai Load Balancer, dengan 3 backend (`app1`, `app2`, `app3`).
- `docker-compose.yml` — skeleton yang menjalankan 3 instance `app` + 1 `nginx` sebagai LB.
- `load_test.py` — skeleton script pengirim request konkuren untuk menguji distribusi beban.

### Langkah Kerja

1. Lengkapi `# TODO` di `app/app.py` (kembalikan `INSTANCE_ID` dari environment variable di response).
2. Lengkapi `# TODO` di `nginx/nginx.conf` (buat `upstream` block berisi 3 backend, gunakan di `proxy_pass`).
3. Jalankan:
   ```bash
   docker compose up --build
   ```
4. Lengkapi `load_test.py` untuk mengirim **N request konkuren** (mis. 300 request, 30 thread) ke `http://localhost:8080/`, lalu hitung berapa kali masing-masing instance (`app1`/`app2`/`app3`) menangani request — buktikan beban **terdistribusi**, bukan selalu ke satu instance saja.
5. **Simulasikan scale-up manual**: tambah 1 instance lagi (`app4`) di `docker-compose.yml` + `nginx.conf`, restart, ulangi load test, bandingkan distribusi beban.
6. **Simulasikan Vertical Scaling** untuk perbandingan: jalankan **1 instance saja** tapi beri batas resource lebih besar (`docker run --cpus=2 --memory=1g ...` atau field `deploy.resources` di compose), lakukan load test yang sama, catat latensi/kegagalan dibanding skenario horizontal 3 instance.

## Analisis yang Wajib Ditulis di `README.md`

1. Bukti distribusi beban (angka request per instance) dari load test horizontal.
2. Perbandingan hasil **Horizontal Scaling (3-4 instance kecil)** vs **Vertical Scaling (1 instance besar)** — mana yang lebih tangguh untuk skenario *thundering herd* seperti TicketGo, dan kenapa.
3. Jelaskan **keterbatasan simulasi ini** dibanding *auto-scaling* cloud sungguhan (mis. AWS Auto Scaling Group): di sini kalian menambah instance **manual**, sedangkan cloud asli menambah/mengurangi instance **otomatis berdasarkan metrik** (CPU, jumlah request) tanpa campur tangan manusia. Jelaskan komponen apa yang dibutuhkan agar proses manual kalian bisa jadi otomatis (mis. metric collector + auto-scaler + health check).

## Struktur Submission

```
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── app/
│   └── app.py
├── nginx/
│   └── nginx.conf
├── load_test.py
└── bukti/          # Output load test (horizontal vs vertical), screenshot docker compose ps
```

## Rubrik Penilaian (Tugas 10)

| Komponen | Bobot | Kriteria |
|---|---|---|
| LB & multi-instance berjalan | 30% | Nginx berhasil mendistribusikan request ke ≥3 instance berbeda |
| Load test & bukti distribusi | 25% | Angka konkret request per instance, bukan klaim tanpa data |
| Analisis Horizontal vs Vertical | 25% | Perbandingan berbasis hasil eksperimen sendiri, bukan teori generik |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Paham perbedaan simulasi manual vs mekanisme otomatis di cloud asli |
| Proses & kontribusi kelompok | 10% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya konsep umum load balancing ke AI; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py`, `nginx/nginx.conf`, atau `load_test.py`. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib mencatat apa yang terjadi jika satu instance `app` dimatikan saat load test berjalan (jalankan skenario ini dan catat hasilnya, jangan cuma diklaim tanpa data).

## Analisis
 
### 1. Bukti Distribusi Beban (Horizontal 3 Instance)
 
Load test dijalankan dengan **300 request dan 30 thread** ke `http://localhost:8080/` (Nginx) dengan 3 instance (`app1`, `app2`, `app3`).
 
| Instance | Jumlah request | Persentase |
|---|---|---|
| `app1` | 100 | 33,3% |
| `app2` | 100 | 33,3% |
| `app3` | 100 | 33,3% |
| **Total** | **300** | error: **0** |
 
Total durasi **0,79 detik** dan rata-rata latensi **64,05 ms**. Bukti: `bukti/01-horizontal-3-ps.png` dan `bukti/01-horizontal-3-loadtest.png`.
 
Request terbagi rata ke ketiga instance dan tidak ada yang menumpuk di satu instance, sehingga beban benar-benar terdistribusi. Hasil ini sesuai dengan algoritma bawaan `upstream` Nginx, yaitu *round-robin*, yang menyerahkan request ke backend secara bergiliran. Karena 300 habis dibagi 3, hasilnya 100 untuk tiap instance.
 
Rata-rata latensi 64,05 ms tidak jauh dari beban simulasi di `app.py` yang memakan 50 ms per request (`time.sleep(0.05)`). Jadi tambahan waktu akibat Load Balancer relatif kecil pada skala uji ini.

**Penambahan instance ke-4 (scale-up manual).** Service `app4` ditambahkan di `docker-compose.yml` dan di blok `upstream` Nginx, lalu load test diulang dengan parameter yang sama (300 request, 30 thread).

| Instance | Jumlah request | Persentase |
|---|---|---|
| `app1` | 75 | 25,0% |
| `app2` | 75 | 25,0% |
| `app3` | 75 | 25,0% |
| `app4` | 75 | 25,0% |
| **Total** | **300** | error: **0** |

Total durasi **1,34 detik** dan rata-rata latensi **123,40 ms**. Bukti: `bukti/03-horizontal-4-ps.png` dan `bukti/03-horizontal-4-loadtest.png`.

**Perbandingan 3 vs 4 instance.**

| Metrik | 3 instance | 4 instance |
|---|---|---|
| Request per instance | 100 / 100 / 100 | 75 / 75 / 75 / 75 |
| Porsi beban per instance | 33,3% | 25,0% |
| Error | 0 | 0 |
| Durasi | 0,79 detik | 1,34 detik |
| Rata-rata latensi | 64,05 ms | 123,40 ms |

Setelah `app4` ditambahkan, Nginx otomatis memasukkannya ke dalam pembagian round-robin. Beban tiap instance turun dari 100 menjadi 75 request (dari 33,3% menjadi 25,0%) tanpa mengubah kode aplikasi maupun load tester, dan tetap tidak ada request yang gagal. Inilah manfaat utama horizontal scaling pada percobaan ini: kapasitas bertambah dengan menambah instance, dan beban per instance mengecil.

Durasi dan latensi pada 4 instance justru lebih tinggi daripada 3 instance. Hasil ini tidak berarti 4 instance lebih lambat secara arsitektur. Penyebab yang paling masuk akal: beban tiap request kecil (simulasi `sleep(0.05)`) sehingga 3 instance sudah cukup untuk 30 koneksi, seluruh container berjalan di satu laptop yang berbagi CPU sehingga instance tambahan tidak menambah kapasitas fisik, dan kondisi mesin tiap sesi uji bisa berbeda. Manfaat kecepatan baru bisa dibuktikan pada mesin terpisah dengan beban yang jauh lebih besar.

**Uji failover.** Saat `app2` dihentikan, 300 request tetap sukses (error 0) dan seluruhnya dialihkan ke `app1` (150) dan `app3` (150). Layanan tetap tersedia, tetapi durasi naik menjadi 4,21 detik dan latensi menjadi 413,27 ms. Bukti: `bukti/02-failover-stop-instance.png`.

### 2. Horizontal Scaling vs Vertical Scaling

Perbandingan seluruh skenario eksperimen dengan parameter identik (**300 request, 30 thread konkuren** ke `http://localhost:8080/`):

| Skenario | Hit per instance | Error | Durasi | Rata-rata latensi |
|---|---|---|---|---|
| Horizontal 3 instance | 100 / 100 / 100 (`bukti/01-...`) | 0 | 0,79 detik | 64,05 ms |
| Horizontal 4 instance | 75 / 75 / 75 / 75 (`bukti/03-...`) | 0 | 1,34 detik | 123,40 ms |
| Vertical 1 instance besar (`--cpus=2 --memory=1g`) | 300 (`app_vertical`, 100%, `bukti/04-...`) | 0 | 3,21 detik | 282,11 ms |
| Failover (`app2` dimatikan) | 150 / 0 / 150 (`app2` mati, `bukti/02-...`) | 0 | 4,21 detik | 413,27 ms |

Simulasi vertical scaling dijalankan secara terpisah memakai `docker-compose.vertical.yml` (`tugas10-app-vertical`, batas terverifikasi `NanoCpus=2000000000` / 2 CPU dan `Memory=1GiB`) pada port `8080` agar konfigurasi horizontal 4 instance di `docker-compose.yml` tetap utuh. Bukti: `bukti/04-vertical-resource.png` dan `bukti/04-vertical-loadtest.png`.

**Analisis berbasis data eksperimen:**

1. **Performa dan bottleneck pada satu proses tunggal.** Meskipun `app_vertical` diberi alokasi resource besar (2 CPU dan 1 GiB RAM) dan pemakaian memorinya sangat rendah (`15,78 MiB` menjadi `16,85 MiB`, atau hanya `1,65%` dari limit `1 GiB`), total durasinya mencapai **3,21 detik** dengan rata-rata latensi **282,11 ms**. Angka ini **~4,4× lebih lambat** dibanding Horizontal 3 instance (`64,05 ms`, durasi `0,79 detik`) dan **~2,3× lebih lambat** dibanding Horizontal 4 instance (`123,40 ms`, durasi `1,34 detik`). Penyebabnya: seluruh 300 request (30 thread konkuren) menumpuk pada satu socket listener dan satu proses `ThreadingHTTPServer` Python (antrean koneksi + kontensi GIL). Memperbesar CPU/RAM pada satu instance tidak otomatis menghilangkan bottleneck aplikasi di level proses.
2. **Ketahanan terhadap kegagalan (*Single Point of Failure*).** Pada skenario horizontal, saat `app2` dimatikan di tengah pengujian (*failover*), Nginx tetap mengalihkan trafik ke `app1` dan `app3` sehingga **300 dari 300 request tetap sukses (0 error)** walau latensi naik ke `413,27 ms`. Sebaliknya, pada skenario vertical scaling hanya ada satu container `app_vertical`: jika container tersebut crash atau kehabisan file descriptor/thread saat lonjakan trafik, **100% layanan langsung mati** tanpa cadangan.
3. **Elastisitas dan batas maksimal (*vertical ceiling*) untuk kasus TicketGo.** Pada studi kasus TicketGo (lonjakan **1 juta pengguna dalam 1 menit** / *thundering herd*), satu server raksasa tetap dibatasi kapasitas maksimum hardware tunggal (*vertical ceiling*), jumlah koneksi TCP simultan per mesin, serta membutuhkan *restart/downtime* setiap kali ingin menaikkan spesifikasi. Sebaliknya, arsitektur horizontal memungkinkan penambahan node baru (`app4`, `app5`, dst.) di belakang Load Balancer tanpa mengubah kode aplikasi dan langsung menurunkan beban per instance (terbukti pada uji 3 vs 4 instance: porsi per instance turun dari `33,3%` menjadi `25,0%`).

**Kesimpulan:** Untuk skenario *thundering herd* seperti TicketGo, **Horizontal Scaling jauh lebih tangguh** daripada Vertical Scaling. Eksperimen membuktikan bahwa membagi beban ke beberapa instance di belakang Load Balancer menghasilkan latensi lebih rendah (`64,05–123,40 ms` vs `282,11 ms`), menghilangkan *single point of failure* (tetap `0 error` saat 1 instance mati), dan tidak terbentur batas fisik satu mesin tunggal. Vertical scaling tetap bermanfaat untuk menaikkan kapasitas dasar tiap node, tetapi tidak cukup berdiri sendiri menghadapi lonjakan jutaan pengguna secara bersamaan.

### 3. Keterbatasan Simulasi Lokal vs Auto-Scaling Cloud Nyata

Simulasi Docker Compose yang dijalankan pada tugas ini berhasil membuktikan cara kerja dasar *load balancing* dan *horizontal scaling*, tetapi masih memiliki keterbatasan mendasar dibandingkan *auto-scaling* pada lingkungan cloud produksi seperti **AWS Auto Scaling Group (ASG)** atau **Kubernetes Horizontal Pod Autoscaler (HPA)**.

**Keterbatasan utama simulasi lokal:**
1. **Skalabilitas masih manual (*human-in-the-loop*).** Saat menambah kapasitas dari 3 menjadi 4 instance (`app4`), kami harus mengubah `docker-compose.yml` dan `nginx/nginx.conf` secara manual lalu menjalankan ulang container (`docker compose up -d --build`). Pada lonjakan trafik nyata yang terjadi dalam hitungan detik, intervensi manusia terlalu lambat dan berisiko menimbulkan *downtime* saat konfigurasi di-reload.
2. **Terikat batas fisik satu mesin (*single host ceiling*).** Seluruh container (`app1`–`app4` dan `nginx`) berbagi CPU dan RAM dari satu laptop yang sama. Hal ini terlihat langsung pada data eksperimen kami: menambah `app4` memang menurunkan porsi beban per instance dari `33,3%` menjadi `25,0%`, tetapi durasi total justru naik dari `0,79 detik` menjadi `1,34 detik` (latensi `64,05 ms` → `123,40 ms`) karena tidak ada penambahan *compute* fisik baru. Di cloud nyata, instance baru dijalankan di host atau *Availability Zone* terpisah dari *resource pool* yang elastis.
3. **Daftar backend statis dan tidak ada *scale-in* otomatis.** Alamat backend di blok `upstream` Nginx ditulis secara statis. Saat `app2` dimatikan pada uji failover, Nginx tetap sempat mencoba menghubunginya sebelum mengalihkan trafik ke `app1` dan `app3`, sehingga rata-rata latensi melonjak tajam dari `64,05 ms` menjadi `413,27 ms` (durasi `4,21 detik`). Selain itu, ketika trafik kembali sepi, container berlebih tidak berkurang secara otomatis sehingga boros sumber daya.

**5 Komponen Utama agar Menjadi Auto-Scaling Otomatis:**
1. **Metric Collector & Monitoring** (mis. *Amazon CloudWatch*, *Prometheus*): mengumpulkan metrik *real-time* seperti utilisasi CPU, memori, jumlah koneksi aktif, *request per second* (RPS), dan latensi dari setiap instance serta Load Balancer.
2. **Auto-Scaler & Scaling Policy (Threshold + Cooldown)**: pengambil keputusan yang mengevaluasi metrik terhadap ambang batas (*threshold*), misalnya menambah instance jika CPU rata-rata > 70% selama 1 menit (*scale-out*) dan mengurangi instance jika CPU < 30% selama 5 menit (*scale-in*). Dilengkapi **cooldown period** untuk mencegah *flapping* (tambah-kurang instance berulang terlalu cepat).
3. **Health Check (Liveness & Readiness Probe)**: pemeriksaan berkala (mis. ke endpoint `/health`) oleh Load Balancer dan orkestrator. Instance yang gagal merespons segera dikeluarkan dari rotasi trafik dan diganti secara otomatis (*self-healing*), sehingga lonjakan latensi saat failover seperti pada eksperimen kami (`413,27 ms`) dapat ditekan.
4. **Dynamic Service Discovery / Target Group Registration**: pendaftaran otomatis (mis. *AWS Target Group*, *Kubernetes Service/Endpoints*, atau *Consul*) agar instance baru yang sudah siap (*ready*) langsung terdaftar di Load Balancer tanpa edit file konfigurasi dan tanpa restart manual.
5. **Launch Template / Container Image Registry**: cetak biru standar berisi spesifikasi container/VM dan *immutable image* dari registry (mis. *Docker Hub*, *AWS ECR*) agar setiap instance baru yang dibuat identik, cepat menyala (*fast boot*), dan berjalan secara *stateless*.

**Strategi Menghadapi Lonjakan *Thundering Herd* TicketGo (1 Juta Pengguna / Menit):**
Karena waktu pembukaan penjualan tiket konser sudah diketahui sebelumnya, *reactive auto-scaling* biasa tidak cukup sebab *booting* ratusan instance membutuhkan waktu sementara lonjakan terjadi tepat di detik ke-0. Strategi yang tepat untuk TicketGo adalah menggabungkan:
- **Scheduled / Predictive Scaling:** menaikkan jumlah *minimum instance* (*pre-warming*) 15–30 menit sebelum penjualan dibuka agar kapasitas sudah siap sebelum lonjakan tiba.
- **Virtual Waiting Room & Rate Limiting / Queueing:** memasang antrean virtual di lapisan edge/CDN untuk menahan lonjakan 1 juta pengguna dan menyalurkannya masuk ke server aplikasi secara bertahap sesuai kapasitas aman.
- **Caching & Pemisahan Beban:** menyajikan halaman statis dan informasi konser lewat CDN serta *in-memory cache* (Redis) agar server aplikasi fokus memproses transaksi inti (pemilihan kursi dan pembayaran).

---

## Tabel Kontribusi Kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Didit Septa Putra | 103072400071 | Melengkapi `app/app.py`, `nginx/nginx.conf`, dan `load_test.py`; membuat `app/Dockerfile`; menjalankan uji Horizontal 3 Instance; mendokumentasikan setup & hasil 3 instance di `JURNAL.md` |
| Alif Rifqi Pratama | 103072400133 | Menjalankan uji Failover (stop `app2`); melakukan scale-up manual ke 4 instance (`app4`) di `docker-compose.yml` & `nginx/nginx.conf`; menjalankan uji Horizontal 4 Instance; menulis Analisis 1 di `README.md` & catatan di `JURNAL.md` |
| Muhammad Chaesar Pratama | 103072400119 | Membuat konfigurasi `docker-compose.vertical.yml`; menjalankan eksperimen Vertical Scaling (`2 CPU / 1 GiB`); menulis Analisis 2 (Horizontal vs Vertical) di `README.md` & catatan di `JURNAL.md` |
| Wirajalu Setyonegoro Wibowo | 103072400094 | Menulis Analisis 3 (Keterbatasan Simulasi vs Auto-Scaling Cloud Nyata & strategi TicketGo) serta Tabel Kontribusi di `README.md`; merapikan & melengkapi `JURNAL.md`; melakukan Final QA seluruh rubrik/bukti dan membuat git tag `tugas-10-submit` |