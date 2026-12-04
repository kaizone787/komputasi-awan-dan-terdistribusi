#!/bin/bash
# Tugas 11 - Script Otomasi Perusahaan (FoodGo)
#
# Skenario: BACKUP OTOMATIS TERJADWAL
#   Folder data penting perusahaan (/data/penting) di-backup berkala ke
#   /data/backup dalam bentuk arsip .tar.gz bertimestamp. Penjadwalan memakai
#   cron, dan backup lama dihapus otomatis (retensi) supaya disk tidak penuh.
#
# Skeleton ini memberi kerangka umum. Isi TODO sesuai skenario pilihan kelompok.
#
# Script ini punya dua mode (satu file, supaya cron dan startup memakai logika sama):
#   ./provision.sh          -> mode provisioning (dijalankan ENTRYPOINT saat "VM" menyala)
#   ./provision.sh backup   -> mode backup (dipanggil cron sesuai jadwal)

set -euo pipefail

# --- Konfigurasi (bisa di-override lewat `docker run -e NAMA=nilai`) ---------
LOG_FILE="${LOG_FILE:-/opt/provision/provision.log}"
SOURCE_DIR="${SOURCE_DIR:-/data/penting}"
BACKUP_DIR="${BACKUP_DIR:-/data/backup}"
BACKUP_SCHEDULE="${BACKUP_SCHEDULE:-* * * * *}"   # default tiap menit agar mudah didemokan
BACKUP_KEEP="${BACKUP_KEEP:-5}"                   # jumlah arsip terbaru yang disimpan
CRON_FILE="${CRON_FILE:-/etc/cron.d/foodgo-backup}"
SCRIPT_PATH="$(readlink -f "$0")"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

# Jika ada perintah yang gagal (set -e), catat dulu ke log sebelum script berhenti.
trap 'log "ERROR: script berhenti di baris $LINENO (exit code $?)"' ERR

# --- Mode backup: dipanggil oleh cron ---------------------------------------
do_backup() {
    if [ ! -d "$SOURCE_DIR" ]; then
        log "ERROR: folder sumber $SOURCE_DIR tidak ditemukan, backup dibatalkan"
        exit 1
    fi

    local stamp archive removed
    stamp="$(date +%Y%m%d-%H%M%S)"
    archive="$BACKUP_DIR/backup-$stamp.tar.gz"

    tar -czf "$archive" -C "$(dirname "$SOURCE_DIR")" "$(basename "$SOURCE_DIR")"
    tar -tzf "$archive" > /dev/null   # verifikasi arsip bisa dibaca
    log "Backup selesai: $archive ($(du -h "$archive" | cut -f1))"

    # Retensi: hapus arsip terlama, sisakan BACKUP_KEEP yang terbaru.
    removed=0
    while IFS= read -r old; do
        rm -f -- "$old"
        removed=$((removed + 1))
    done < <(ls -1t "$BACKUP_DIR"/backup-*.tar.gz | tail -n +"$((BACKUP_KEEP + 1))")
    if [ "$removed" -gt 0 ]; then
        log "Retensi: $removed arsip lama dihapus (disimpan $BACKUP_KEEP terbaru)"
    fi
}

if [ "${1:-}" = "backup" ]; then
    do_backup
    exit 0
fi

# --- Mode provisioning: dijalankan sekali saat container (VM) menyala --------
# TODO 1: implementasikan skenario otomasi yang kalian pilih di sini.  -> SELESAI (Orang 1): backup terjadwal
log "Provisioning dimulai - simulasi VM baru menyala"

# 1. Siapkan folder sumber dan tujuan backup
mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"
log "Folder siap: sumber=$SOURCE_DIR, tujuan=$BACKUP_DIR"

# 2. Isi data contoh jika folder sumber masih kosong (pengganti data nyata perusahaan)
if [ -z "$(ls -A "$SOURCE_DIR")" ]; then
    printf 'id,pelanggan,total\n1001,Budi,45000\n1002,Sari,72000\n1003,Andi,31000\n' > "$SOURCE_DIR/pesanan.csv"
    printf 'id,nama,kota\n1,Budi,Surabaya\n2,Sari,Sidoarjo\n3,Andi,Malang\n' > "$SOURCE_DIR/pelanggan.csv"
    printf 'APP_ENV=production\nBACKUP_OWNER=tim-infra\n' > "$SOURCE_DIR/konfigurasi.conf"
    log "Data contoh dibuat di $SOURCE_DIR"
fi

# 3. Daftarkan jadwal backup ke cron (format /etc/cron.d memakai kolom user)
# cron tidak mewarisi environment container, jadi konfigurasi ditulis eksplisit di file cron.
cat > "$CRON_FILE" << CRON
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
LOG_FILE=$LOG_FILE
SOURCE_DIR=$SOURCE_DIR
BACKUP_DIR=$BACKUP_DIR
BACKUP_KEEP=$BACKUP_KEEP
$BACKUP_SCHEDULE root $SCRIPT_PATH backup > /dev/null 2>&1
CRON
chmod 0644 "$CRON_FILE"
log "Jadwal backup terdaftar di $CRON_FILE (jadwal: $BACKUP_SCHEDULE)"

# 4. Nyalakan daemon cron lalu pastikan benar-benar hidup
cron
sleep 1
if pgrep -x cron > /dev/null; then
    log "Daemon cron berjalan"
else
    log "ERROR: daemon cron gagal menyala"
    exit 1
fi

# 5. Jalankan satu backup awal sekarang juga, tidak menunggu jadwal pertama
do_backup

log "Provisioning selesai - otomasi backup aktif"

# Jaga container tetap hidup sambil menampilkan log secara langsung,
# sehingga hasil backup terjadwal bisa diamati lewat `docker run`.
# (-n 0: jangan ulang baris yang sudah tampil lewat tee di atas)
exec tail -n 0 -F "$LOG_FILE"