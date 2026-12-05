# Tugas 11 (Pekan 11) — Implementasi IaaS

**Materi terkait:** Infrastructure as a Service (IaaS).

## Studi Kasus

Sebuah perusahaan butuh **server Linux kustom** untuk menjalankan script otomasi internal (mis. backup rutin, pembersihan log, health check) dengan **biaya minimal**.

## Kenapa Docker, Bukan AWS/Azure Free Tier?

Materi IaaS biasanya diajarkan dengan provisioning VM sungguhan di AWS EC2/Azure Free Tier. Di kelas ini, kita **sengaja mengganti dengan Docker container** sebagai simulasi VM, supaya:
- Tidak ada risiko tidak sengaja kena biaya (VM cloud tetap bisa menagih walau "free tier" jika lupa dimatikan, kena data transfer, dsb).
- Tidak perlu kartu kredit/verifikasi identitas untuk daftar akun cloud.
- Semua bisa dikerjakan offline di laptop, kapan saja, tanpa kuota internet besar.

**Konsekuensi yang harus kalian sadari dan analisis** (bagian penting dari penilaian tugas ini): container Docker **bukan virtualisasi penuh** seperti VM sungguhan — container berbagi kernel dengan host, sedangkan VM (baik on-premise via VirtualBox maupun di cloud) punya kernel sendiri yang terisolasi penuh lewat hypervisor. Ini akan kalian bahas di bagian analisis.

## Tugas Kelompok

1. Buat `Dockerfile` yang mensimulasikan "VM Linux kustom" — mulai dari base image OS penuh (bukan `-slim`/`-alpine`), lalu install tools yang dibutuhkan skrip otomasi kalian (mis. `cron`, `rsync`, `curl`).
2. Tulis `provision.sh` — script Bash otomasi **perusahaan** yang benar-benar berguna, pilih salah satu skenario (atau buat versi kalian sendiri, jelaskan di README):
   - **Backup otomatis**: mem-backup sebuah folder ke folder lain terjadwal (pakai `cron`).
   - **Log rotation & cleanup**: menghapus/mengompres log lebih dari N hari.
   - **Health check**: mengecek periodik apakah sebuah service (mis. port tertentu) masih hidup, dan mencatat ke file log jika mati.
3. `Dockerfile` harus meng-copy `provision.sh` ke dalam image dan menjalankannya sebagai bagian dari startup container (simulasi: begitu "VM" menyala, otomasi langsung aktif — seperti *user data script* di EC2).
4. Buktikan otomasi benar-benar berjalan di dalam container (mis. tunjukkan file backup baru muncul, atau log rotation terjadi, atau health check mendeteksi service mati) — screenshot/log di `bukti/`.

## Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

## Analisis yang Wajib Ditulis di `README.md`

1. Jelaskan mengapa skenario ini termasuk **IaaS** (bukan PaaS/SaaS) — kaitkan dengan siapa yang bertanggung jawab mengelola apa (OS, runtime, aplikasi) di model IaaS.
2. Jelaskan **perbedaan Docker container vs VM sungguhan** (isolasi kernel, overhead, use case mana yang lebih cocok untuk container vs VM) — dan kapan simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli (mis. jika perusahaan butuh kernel Linux custom atau OS berbeda dari host).
3. Estimasi kasar: jika ini benar-benar di-deploy ke VM cloud (mis. AWS EC2 t2.micro Free Tier), instance seperti apa yang dibutuhkan dan berapa biayanya jika keluar dari batas free tier?

## Struktur Submission

```
tugas-11-implementasi-iaas/
├── README.md      # Analisis IaaS + perbedaan Docker vs VM
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/          # Bukti otomasi berjalan (log, screenshot)
```

## Rubrik Penilaian (Tugas 11)

| Komponen | Bobot | Kriteria |
|---|---|---|
| `Dockerfile` valid & ter-build | 20% | Image berhasil dibangun dari base OS penuh |
| Script otomasi benar-benar berfungsi | 35% | Bukti nyata (log/screenshot) otomasi berjalan sesuai skenario dipilih |
| Analisis IaaS & keterbatasan simulasi Docker | 30% | Paham perbedaan container vs VM, bukan sekadar definisi |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; **tidak boleh** meminta AI menuliskan isi `provision.sh` atau `Dockerfile` secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).

## Skenario yang Dipilih: Backup Otomatis Terjadwal
 
Folder data penting perusahaan (`/data/penting`) di-backup berkala ke `/data/backup` dalam bentuk arsip `.tar.gz` bertimestamp. Penjadwalan memakai `cron`, dan backup lama dihapus otomatis (retensi) supaya disk tidak penuh. Begitu "VM" (container) menyala, otomasi langsung aktif, seperti *user data script* di EC2.

### Cara Kerja
 
1. **Dockerfile**: base image `ubuntu:22.04` (OS penuh, bukan `-slim`/`-alpine`), zona waktu `Asia/Jakarta`, install `cron`, `procps`, dan `tzdata` (`tar` dan `gzip` sudah ada di base image). `provision.sh` di-copy ke `/opt/provision`, dibersihkan dari karakter CR (pengaman bila ter-checkout dengan CRLF) dan diberi izin eksekusi, lalu dijadikan `ENTRYPOINT`.
2. **provision.sh** punya dua mode dalam satu file:
   - `./provision.sh` — mode provisioning saat container menyala: membuat folder sumber dan tujuan, mengisi data contoh bila folder kosong, mendaftarkan jadwal ke `/etc/cron.d/foodgo-backup`, menyalakan dan memverifikasi daemon `cron`, menjalankan satu backup awal, lalu menjaga container tetap hidup dengan `tail -F` pada log.
   - `./provision.sh backup` — mode backup yang dipanggil cron: membuat arsip `backup-YYYYMMDD-HHMMSS.tar.gz`, memverifikasi arsip bisa dibaca, lalu menghapus arsip terlama dan menyisakan `BACKUP_KEEP` arsip terbaru.
3. Semua log dicatat ke `/opt/provision/provision.log` dan tampil langsung di terminal.
 
### Konfigurasi (override lewat `docker run -e NAMA=nilai`)
 
| Variabel | Default | Fungsi |
|---|---|---|
| `SOURCE_DIR` | `/data/penting` | Folder yang di-backup |
| `BACKUP_DIR` | `/data/backup` | Folder tujuan arsip |
| `BACKUP_SCHEDULE` | `* * * * *` | Jadwal cron (default tiap menit agar mudah didemokan; untuk produksi mis. `0 2 * * *` untuk harian jam 02.00) |
| `BACKUP_KEEP` | `5` | Jumlah arsip terbaru yang disimpan |
| `LOG_FILE` | `/opt/provision/provision.log` | Lokasi file log |
 
## Cara Menjalankan
 
```bash
docker build -t foodgo-custom-vm .
docker run --rm -it --name custom-vm foodgo-custom-vm
```
 
Di terminal lain, cek arsip backup yang terbentuk:
 
```bash
docker exec custom-vm ls -l /data/backup
```
 
Untuk menghentikan container: `docker stop custom-vm`.
 
## Bukti Otomasi Berjalan
 
Detail ada di folder `bukti/`.
 
- `bukti/01-build-image.png` — image berhasil dibangun dari `ubuntu:22.04` dengan `docker build --no-cache` tanpa error (10/10 langkah).
- `bukti/02-otomasi-berjalan.png` — log menunjukkan backup awal saat startup, backup otomatis oleh cron tiap menit, dan retensi yang menghapus arsip lama mulai backup ke-6 (`Retensi: 1 arsip lama dihapus (disimpan 5 terbaru)`). `docker exec ... ls -l /data/backup` menampilkan tepat 5 arsip terbaru.

## Analisis 1 - Mengapa Skenario Ini Termasuk IaaS

Skenario kelompok adalah backup otomatis terjadwal pada sebuah "VM" berbasis Ubuntu 22.04. Skenario ini termasuk **IaaS (Infrastructure as a Service)**, bukan PaaS atau SaaS, karena yang disediakan hanyalah infrastruktur dasar, sedangkan sistem operasi, paket, dan otomasinya kita kelola sendiri.

### Pembagian tanggung jawab

| Lapisan | Dikelola oleh | Pada proyek ini |
| --- | --- | --- |
| Hardware fisik, jaringan, data center | Penyedia cloud | Laptop host dan Docker Desktop (analogi server fisik milik penyedia) |
| Virtualisasi / hypervisor | Penyedia cloud | Docker Engine (analogi hypervisor di EC2) |
| Sistem operasi | **Pengguna** | Image `ubuntu:22.04` yang dipilih sendiri di `Dockerfile` |
| Paket dan konfigurasi | **Pengguna** | `cron`, `procps`, dan `tzdata` yang dipasang lewat `apt-get install` |
| Aplikasi dan otomasi | **Pengguna** | `provision.sh`: folder data, jadwal cron, backup, dan retensi |
| Data | **Pengguna** | Folder `/data/penting` dan arsip di `/data/backup` |

Dalam skenario ini kita yang memilih OS, memasang paket, menulis script, mengatur jadwal cron, dan menentukan kebijakan retensi. Penyedia hanya menyediakan mesin virtual kosong. Pola ini sama dengan **EC2 user-data**: script dijalankan otomatis saat instance pertama menyala, mirip `ENTRYPOINT ["./provision.sh"]` yang berjalan saat container menyala.

### Perbandingan dengan PaaS dan SaaS

- **PaaS**: penyedia juga mengelola OS dan runtime, sehingga pengguna cukup mengunggah kode aplikasi (contoh: Heroku, Google App Engine). Pada proyek ini kita mengelola OS dan paket sendiri, jadi bukan PaaS.
- **SaaS**: pengguna langsung memakai aplikasi jadi tanpa mengelola infrastruktur apa pun (contoh: Google Drive, yang punya fitur backup bawaan). Pada proyek ini kita membangun mekanisme backup sendiri, jadi bukan SaaS.

### Bukti dari uji hapus baris

Uji menghapus `mkdir -p` (`bukti/03-uji-hapus-baris.png`) menunjukkan bahwa kegagalan konfigurasi menjadi tanggung jawab pengguna. Tanpa baris itu, folder tidak terbentuk, script berhenti dengan `ERROR: script berhenti di baris 73`, dan backup tidak pernah berjalan. Di IaaS, penyedia hanya menjamin mesin virtual menyala. Tidak ada pihak lain yang memperbaiki script otomasi kita.

## Analisis 2 - Perbedaan Docker Container vs VM Sungguhan & Keterbatasan Simulasi

Meskipun pada tugas ini Docker digunakan untuk mensimulasikan "VM Linux kustom" berbasis `ubuntu:22.04`, secara arsitektur container bukanlah mesin virtual (VM) sungguhan.

### 1. Perbandingan Arsitektur & Isolasi

| Aspek | Docker Container (Simulasi Tugas Ini) | VM Sungguhan (IaaS Asli, mis. AWS EC2 / VirtualBox) |
| --- | --- | --- |
| **Arsitektur** | Berjalan di atas Docker Engine dan **berbagi kernel** dengan OS host (pada laptop Windows, menumpang kernel Linux milik WSL2). | Berjalan di atas **hypervisor** (KVM, Nitro, VMware) dengan **guest OS dan kernel sendiri** yang terpisah sepenuhnya. |
| **Isolasi** | Isolasi level proses menggunakan fitur kernel Linux (*namespaces* dan *cgroups*). | Isolasi penuh level perangkat keras virtual (CPU, RAM, disk, dan kernel terpisah). |
| **Ukuran & Overhead** | Ringan (image `foodgo-custom-vm` hanya puluhan MB, tanpa overhead kernel tambahan). | Besar (ukuran disk image GB-an karena memuat kernel dan sistem OS utuh, overhead RAM/CPU lebih tinggi). |
| **Waktu Boot** | Hitungan detik (begitu `docker run` dieksekusi, `provision.sh` langsung jalan). | Lebih lambat (puluhan detik hingga menit karena harus melewati proses *booting* kernel dan *init system*). |

### 2. Kesesuaian Use Case

- **Kapan Container Lebih Tepat:** Cocok untuk arsitektur *microservice*, pipeline CI/CD, lingkungan *development* yang portabel, serta skrip otomasi ringan seperti skenario backup FoodGo ini yang hanya membutuhkan *user-space tools* (`cron`, `tar`, `gzip`) dengan *startup* cepat dan konsumsi resource minimal.
- **Kapan VM Mutlak Dibutuhkan:** Diperlukan saat membutuhkan isolasi keamanan multi-tenant yang ketat (agar celah di satu tenant tidak menembus kernel host), menjalankan aplikasi *legacy* yang bergantung pada versi kernel tertentu, atau menjalankan sistem operasi yang berbeda total dari host (misalnya menjalankan Windows Server di atas host Linux).

### 3. Keterbatasan Simulasi Docker sebagai IaaS

Mengacu langsung pada implementasi `Dockerfile` dan kendala nyata yang tercatat di `JURNAL.md`, simulasi Docker ini memiliki beberapa keterbatasan dibanding VM IaaS sungguhan:

1. **Tetap Menumpang Kernel Host/WSL2:** Meskipun `Dockerfile` memakai base image penuh `FROM ubuntu:22.04` (bukan `-slim`/`-alpine`), image tersebut hanya menyediakan *user-space* Ubuntu, bukan kernel Linux mandiri. Jika perusahaan butuh memuat modul kernel kustom (*kernel module*), *tuning* parameter `sysctl` tingkat rendah, atau OS guest berbeda arsitektur/kernel dari host, Docker tidak akan cukup.
2. **Tidak Ada `systemd` Penuh & Perilaku PID 1:** Di VM Ubuntu asli, `systemd` berjalan sebagai PID 1 untuk mengelola *daemon* latar belakang (seperti `cron`) dan menangani sinyal *shutdown* dengan rapi. Di container ini, `provision.sh` menjadi PID 1—akibatnya (seperti tercatat di `JURNAL.md`), kami harus menyalakan `cron` secara manual, menjaga container tetap hidup memakai trik `exec tail -n 0 -F "$LOG_FILE"`, dan tombol `Ctrl+C` tidak bisa menghentikan container karena PID 1 tidak menangani sinyal tersebut secara default.
3. **Keterbatasan Environment & Kontrol Jaringan:** Seperti terlihat pada kendala `cron` di `JURNAL.md`, *environment variable* container tidak otomatis diwarisi *daemon* sehingga harus ditulis ulang ke `/etc/cron.d/foodgo-backup`. Selain itu, untuk kebutuhan IaaS tingkat lanjut seperti kontrol jaringan level L2/L3 (VLAN, *custom routing table*, *firewall* kernel penuh), VM sungguhan tetap tidak tergantikan oleh container.

## Analisis 3 - Estimasi Deployment ke VM Cloud Sungguhan (AWS EC2)

Jika skenario otomasi **Backup Otomatis Terjadwal** (`cron`, `tar`, `gzip`, `Ubuntu 22.04 LTS`) dipindahkan dari simulasi Docker lokal ke layanan IaaS sungguhan seperti **Amazon Web Services (AWS EC2)**, kebutuhan spesifikasinya tetap sangat ringan karena hanya menjalankan tugas latar belakang periodik tanpa beban *web server* atau *database* berat.

### 1. Kebutuhan Spesifikasi Instance

- **Tipe Instance:** **AWS EC2 `t2.micro`** (1 vCPU, 1 GiB RAM) atau **`t3.micro`** (2 vCPU, 1 GiB RAM). Untuk region yang lebih baru seperti Jakarta (`ap-southeast-3`), AWS menyediakan generasi `t3.micro` karena keluarga `t2` tidak tersedia.
- **Sistem Operasi:** **Ubuntu Server 22.04 LTS** (64-bit x86), selaras dengan base image di `Dockerfile` (namun di EC2 sudah memakai kernel Linux penuh dan `systemd`, sehingga `cron` dan *user-data script* berjalan langsung tanpa trik `exec tail -F`).
- **Penyimpanan (EBS):** **Amazon EBS `gp3` 20–30 GB** untuk root OS, log `/opt/provision/provision.log`, folder sumber `/data/penting`, dan arsip hasil kompresi di `/data/backup`.

### 2. Cakupan AWS Free Tier

Pada akun AWS baru (12 bulan pertama):
- **Compute:** **750 jam/bulan** untuk instance Linux `t2.micro` atau `t3.micro` (tergantung kelayakan Free Tier per region). Karena 1 bulan rata-rata berdurasi `730 jam` (24 jam × 30,4 hari), menjalankan 1 VM penuh 24/7 masih masuk batas gratis.
- **Storage & Transfer:** Kuota Free Tier mencakup hingga **30 GB** EBS General Purpose (`gp2`/`gp3`) serta batas transfer keluar (*data transfer out*) bulanan. Artinya, selama konfigurasi tetap 1 VM dengan disk ≤ 30 GB dan masih dalam periode 12 bulan, biaya dasar VM bernilai **\$0/bulan**.

### 3. Estimasi Kasar Biaya Bulanan Jika Keluar dari Batas Free Tier

Jika masa Free Tier 12 bulan sudah berakhir atau sistem melebihi batas kuota, estimasi biaya bulanan (*On-Demand*, asumsi VM menyala 24/7 = **730 jam/bulan**, referensi region terdekat **Singapore `ap-southeast-1`** dan **Jakarta `ap-southeast-3`**):

| Komponen | Opsi A (`t2.micro`, Singapore) | Opsi B (`t3.micro`, Singapore / Jakarta) |
|---|---|---|
| **Compute EC2 Linux On-Demand (730 jam)** | ~\$0,0146/jam × 730 = **\$10,66/bulan** | ~\$0,0132/jam × 730 = **\$9,64/bulan** |
| **Storage EBS `gp3` (mis. 20 GB)** | ~\$0,096/GB × 20 = **\$1,92/bulan** | ~\$0,096/GB × 20 = **\$1,92/bulan** |
| **Storage EBS `gp3` (mis. 30 GB)** | ~\$0,096/GB × 30 = **\$2,88/bulan** | ~\$0,096/GB × 30 = **\$2,88/bulan** |
| **Total Estimasi Dasar (20–30 GB)** | **\$12,58 – \$13,54 / bulan** | **\$11,56 – \$12,52 / bulan** |

**Catatan biaya tambahan & efisiensi:**
- Angka di atas belum termasuk biaya tambahan apabila instance memakai **alamat IPv4 publik** (dapat dihindari dengan mengakses VM melalui *AWS Systems Manager Session Manager* atau IPv6), biaya **EBS Snapshot / S3** jika arsip backup ikut disalin ke luar VM, serta biaya *data transfer out* ke internet.
- Dengan asumsi kurs sekitar Rp15.500–Rp16.000/USD, biaya operasional VM cloud sungguhan pasca Free Tier berkisar **Rp180.000–Rp220.000 per bulan**. Jika jadwal backup hanya berjalan beberapa menit per hari (mis. `0 2 * * *`) dan VM tidak harus hidup 24 jam, biaya compute dapat ditekan jauh lebih murah dengan menghentikan (*stop*) instance di luar jam kerja atau memakai penjadwalan serverless/EventBridge.

---

## Tabel Kontribusi Kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Didit Septa Putra | 103072400071 | Menentukan skenario **Backup Otomatis Terjadwal**; melengkapi `Dockerfile` (`ubuntu:22.04`) dan `provision.sh` (`cron` + retensi 5 arsip); membangun & menguji container dengan bukti `01-build-image.png` & `02-otomasi-berjalan.png`; menulis bagian awal `JURNAL.md` & cara menjalankan di `README.md` |
| Alif Rifqi Pratama | 103072400133 | Melakukan eksperimen wajib hapus baris (`mkdir -p` & `set -euo pipefail`) dengan bukti `03-uji-hapus-baris.png`; menuliskan penjelasan fungsi tiap blok `provision.sh` & kendala Tahap 2 di `JURNAL.md`; menulis **Analisis 1** (mengapa termasuk IaaS, shared responsibility, PaaS/SaaS) di `README.md` |
| Wirajalu Setyonegoro Wibowo | 103072400094 | Menulis **Analisis 2** (perbandingan arsitektur & isolasi Docker Container vs VM sungguhan, kesesuaian use case, serta keterbatasan simulasi Docker sebagai IaaS terkait kernel WSL2, PID 1/`systemd`, & env cron) di `README.md`; mencatat Log Penggunaan AI di `JURNAL.md` |
| Muhammad Chaesar Pratama | 103072400119 | Merapikan urutan struktur **Analisis 1 & Analisis 2** di `README.md`; menulis **Analisis 3** (spesifikasi EC2 `t2.micro`/`t3.micro`, cakupan Free Tier, & estimasi biaya pasca Free Tier) serta **Tabel Kontribusi Kelompok**; melengkapi Log Penggunaan AI di `JURNAL.md`; melakukan Final QA & membuat git tag `tugas-11-submit` |