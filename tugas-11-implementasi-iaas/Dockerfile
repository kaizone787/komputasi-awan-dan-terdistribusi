# Simulasi "VM Linux kustom" - pakai base image OS penuh, BUKAN slim/alpine,
# supaya mendekati pengalaman provisioning VM (banyak tool tersedia).
FROM ubuntu:22.04

# Zona waktu WIB agar timestamp log & nama arsip backup sesuai waktu lokal.
ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Jakarta

# TODO 1: install tool yang dibutuhkan script otomasi kalian.  -> SELESAI (Orang 1)
# Tool yang dibutuhkan skenario backup terjadwal:
#   cron   -> penjadwal backup berkala
#   procps -> pgrep/ps, untuk memverifikasi daemon cron hidup
#   tzdata -> data zona waktu Asia/Jakarta
# (tar & gzip sudah ada di base image)
RUN apt-get update \
    && apt-get install -y --no-install-recommends cron procps tzdata \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo $TZ > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

COPY provision.sh .
# Pengaman: buang karakter CR (akhir baris Windows) bila file ter-checkout dengan CRLF,
# supaya shebang tidak jadi "/bin/bash^M" dan container gagal start.
RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

# TODO 2: tentukan entrypoint yang menjalankan provision.sh saat container start  -> SELESAI (Orang 1)
# Simulasi user-data script EC2: begitu "VM" (container) menyala,
# provision.sh langsung jalan dan mengaktifkan otomasi backup.
ENTRYPOINT ["./provision.sh"]