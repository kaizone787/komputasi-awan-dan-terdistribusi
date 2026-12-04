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

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
