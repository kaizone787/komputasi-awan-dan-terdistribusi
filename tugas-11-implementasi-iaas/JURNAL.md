# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi
- Skenario dipilih: **Backup otomatis terjadwal**. Folder `/data/penting` di-backup ke `/data/backup` sebagai arsip `.tar.gz` bertimestamp lewat `cron`, dan arsip lama dihapus otomatis (retensi 5 arsip terbaru).
- Alasan:
  - Hasilnya mudah dibuktikan secara nyata: file arsip baru muncul di `/data/backup` dan jumlahnya dibatasi oleh retensi.
  - Cocok dengan studi kasus perusahaan (FoodGo) yang butuh server Linux kustom untuk script otomasi internal berbiaya minimal.
  - Memakai tool yang ringan (`cron`, `tar`, `gzip`), sehingga image tetap sederhana.
  - Jadwal bisa diubah lewat environment variable (default tiap menit agar mudah didemokan, di produksi bisa harian).
- Pembagian logika: satu file `provision.sh` punya dua mode, `./provision.sh` (provisioning saat "VM" menyala) dan `./provision.sh backup` (dipanggil cron). Dengan begitu logika backup di startup dan di cron sama persis.
 
## Kendala saat build/run
- **Akhir baris CRLF (Windows).** Repo dikerjakan di Windows (OneDrive/Git), sehingga file bisa ter-checkout dengan CRLF dan shebang menjadi `/bin/bash^M` sehingga container gagal start. Solusi: pastikan `provision.sh` berformat LF, dan menambahkan `sed -i 's/\r$//'` di Dockerfile (langkah 5/5) sebagai pengaman yang tetap dipakai. Rencana pencegahan: `.gitattributes` berisi `* text=auto eol=lf`.
- **Cron tidak mewarisi environment container.** Variabel seperti `LOG_FILE`, `SOURCE_DIR`, `BACKUP_DIR`, dan `BACKUP_KEEP` dari `docker run -e` tidak otomatis terbaca oleh job cron. Solusi: `provision.sh` menulis semua variabel dan `PATH` secara eksplisit di `/etc/cron.d/foodgo-backup`.
- **Format `/etc/cron.d`.** File di direktori ini wajib punya kolom user (`root`) dan permission `0644`, kalau tidak jadwal diabaikan. Solusi: kolom `root` ditulis di baris jadwal dan `chmod 0644` dijalankan.
- **Container harus tetap hidup.** Setelah cron menyala, proses utama tidak boleh selesai, kalau tidak container langsung berhenti. Solusi: `exec tail -n 0 -F "$LOG_FILE"` di akhir script, sekaligus menampilkan log backup terjadwal secara langsung.
- **Zona waktu.** Timestamp default container adalah UTC. Solusi: `TZ=Asia/Jakarta` dan paket `tzdata` di Dockerfile, sehingga log dan nama arsip memakai WIB.
- **Ctrl+C tidak menghentikan container.** Saat `docker run --rm -it`, Ctrl+C tidak menghentikan container (kemungkinan karena proses utama berjalan sebagai PID 1 yang tidak menangani sinyal secara default). Container tetap hidup dan backup tetap berjalan, jadi kami memanfaatkannya untuk `docker exec custom-vm ls -l /data/backup`. Untuk menghentikan container pakai `docker stop custom-vm`.
 
## Bukti otomasi berjalan
Detail lengkap di folder `bukti/`.
- `bukti/01-build-image.png` — `docker build -t foodgo-custom-vm .` selesai tanpa error (`--no-cache`, 10/10 langkah, ±21 detik) dari base image `ubuntu:22.04`. Instalasi `cron`, `procps`, `tzdata` berhasil.
- `bukti/02-otomasi-berjalan.png` — hasil `docker run --rm -it --name custom-vm foodgo-custom-vm`:
  - Log provisioning: folder siap, data contoh dibuat, jadwal cron terdaftar, daemon cron berjalan.
  - Backup awal langsung dibuat saat startup (20:09:06), lalu backup otomatis oleh cron tiap menit (20:10:01, 20:11:01, dan seterusnya).
  - Retensi mulai bekerja pada backup ke-6 (20:14:01): `Retensi: 1 arsip lama dihapus (disimpan 5 terbaru)`.
  - `docker exec custom-vm ls -l /data/backup` menampilkan tepat 5 arsip terbaru (201401 sampai 201801), membuktikan retensi dan cron berjalan di dalam container.

## Tahap 2 - Uji Hapus Baris, Penjelasan Skrip 

### Penjelasan fungsi tiap blok `provision.sh`

| Blok | Fungsi |
| --- | --- |
| Header & komentar | Menjelaskan skenario (backup otomatis terjadwal) dan dua mode script: `./provision.sh` untuk provisioning saat "VM" menyala, dan `./provision.sh backup` untuk backup yang dipanggil cron. |
| `set -euo pipefail` | Pengaman script. `-e` menghentikan script saat ada perintah gagal, `-u` menganggap variabel yang belum diisi sebagai error, `-o pipefail` membuat kegagalan di tengah pipe ikut terdeteksi. |
| Konfigurasi | Variabel seperti `LOG_FILE`, `SOURCE_DIR`, `BACKUP_DIR`, `BACKUP_SCHEDULE`, `BACKUP_KEEP`, dan `CRON_FILE`. Memakai pola `${VAR:-default}` sehingga bisa diganti lewat `docker run -e NAMA=nilai`. |
| Fungsi `log()` | Mencetak pesan berstempel waktu ke layar dan menambahkannya ke file log memakai `tee -a`. |
| `trap ... ERR` | Saat ada perintah gagal, mencatat nomor baris dan exit code ke log sebelum script berhenti. |
| Fungsi `do_backup()` | Memeriksa folder sumber, membuat arsip `.tar.gz` bertimestamp, memverifikasi arsip dengan `tar -tzf`, mencatat ukurannya, lalu menghapus arsip lama (retensi) dan menyisakan `BACKUP_KEEP` arsip terbaru. |
| Pemilihan mode | Jika argumen pertama `backup`, script hanya menjalankan `do_backup` lalu keluar. Tanpa argumen, script lanjut ke provisioning. |
| Langkah 1 (`mkdir -p`) | Membuat folder sumber dan tujuan backup. |
| Langkah 2 | Mengisi data contoh (`pesanan.csv`, `pelanggan.csv`, `konfigurasi.conf`) jika folder sumber masih kosong. |
| Langkah 3 | Menulis file `/etc/cron.d/foodgo-backup` berisi variabel lingkungan dan jadwal. Variabel ditulis eksplisit karena cron tidak mewarisi environment container. |
| Langkah 4 | Menyalakan daemon `cron`, lalu memastikan prosesnya hidup dengan `pgrep`. Jika gagal, script berhenti dengan error. |
| Langkah 5 | Menjalankan satu backup awal agar hasil langsung terlihat tanpa menunggu jadwal pertama. |
| `exec tail -n 0 -F` | Menjaga container tetap hidup sambil menampilkan log secara langsung, sehingga backup terjadwal terlihat lewat `docker run`. |

### Hasil uji hapus baris

**Uji utama: menghapus `mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"`**

- Baris yang dihapus: pembuatan folder `/data/penting` dan `/data/backup` (langkah 1 provisioning).
- Hasil: log `Folder siap` tetap muncul karena baris `log` tidak ikut dihapus. Setelah itu muncul `ls: cannot access '/data/penting': No such file or directory`, lalu `./provision.sh: line 73: /data/penting/pesanan.csv: No such file or directory`, kemudian `ERROR: script berhenti di baris 73 (exit code 1)`. Container langsung berhenti. Daemon cron tidak sempat menyala dan backup tidak pernah dibuat.
- Penjelasan: tanpa `mkdir`, folder tidak ada sehingga `printf` gagal menulis file contoh. Karena `set -e` aktif, script berhenti seketika, dan `trap ERR` mencatat kegagalan itu ke log. Uji ini membuktikan bahwa `mkdir -p` adalah prasyarat seluruh otomasi, serta bahwa `set -e` dan `trap ERR` berfungsi sebagai pengaman dan alat diagnosis.
- Bukti: `bukti/03-uji-hapus-baris.png`.

**Uji tambahan: menghapus `set -euo pipefail`**

- Hasil: build dan run berhasil, output sama dengan kondisi normal (provisioning selesai, cron berjalan, backup `backup-20261204-211326.tar.gz` terbentuk).
- Penjelasan: pada kondisi normal tidak ada perintah yang gagal, sehingga dampaknya tidak terlihat. Namun script kehilangan perlindungan. Jika ada perintah gagal, script akan tetap lanjut dan bisa melaporkan "selesai" padahal ada langkah yang gagal.

Setelah pengujian, `provision.sh` dikembalikan ke kondisi semula dengan `git checkout -- provision.sh`, dan `git diff provision.sh` kosong.

### Kendala (Tahap 2)

- Uji pertama (menghapus `set -euo pipefail`) tidak menunjukkan perubahan perilaku, sehingga kurang kuat sebagai bukti. Uji diulang dengan menghapus `mkdir -p` yang dampaknya langsung terlihat.
- File di Windows memakai line ending CRLF. Kendala ini sudah diantisipasi oleh baris `sed -i 's/\r$//'` di Dockerfile.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-05 | Gemini | Meminta bantuan menyusun kerangka perbandingan Docker Container vs VM sungguhan serta mengaitkan keterbatasan simulasi Docker dengan Dockerfile dan kendala di JURNAL.md | Memberikan poin perbandingan arsitektur, use case, dan daftar keterbatasan (shared kernel WSL2, ketiadaan systemd/PID 1, dan kontrol jaringan) | Menyusun ulang penjelasan dengan bahasa sendiri serta menghubungkannya langsung ke temuan nyata di JURNAL.md (kendala Ctrl+C, cron manual, dan tail -F) |
| 2026-12-05 | Gemini | Meminta bantuan menyusun pembagian tugas 4 orang (estafet satu arah), QA struktur README.md, dan referensi tarif publik AWS EC2 region Singapore/Jakarta | Menyarankan alur estafet 4 tahap, menemukan bagian Analisis 2 terselip di tengah Analisis 1, serta merangkum tarif publik t2.micro/t3.micro & EBS gp3 | Pembagian dipakai koordinasi kelompok; urutan Analisis 1–2 di README.md dirapikan dan estimasi EC2 dihitung ulang menyesuaikan skenario backup di Analisis 3 |
