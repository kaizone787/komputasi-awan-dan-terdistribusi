"""
Tugas 10 - Load Test Sederhana

Mengirim banyak request konkuren ke Load Balancer (http://localhost:8080)
dan menghitung berapa kali masing-masing instance app menangani request,
untuk membuktikan distribusi beban.
"""

import urllib.request
import threading
import time
from collections import Counter

TARGET_URL = "http://localhost:8080/"
TOTAL_REQUESTS = 300
CONCURRENCY = 30

hasil = Counter()       # instance_id -> jumlah request sukses
error = Counter()       # jenis error -> jumlah
latensi_ms = []         # latensi tiap request sukses (ms)
lock = threading.Lock()

# TODO 3 (SELESAI, bagian 1/3): semaphore untuk membatasi thread aktif = CONCURRENCY.
# Bagian 2/3: slot.acquire() di loop main(). Bagian 3/3: slot.release() di finally.
slot = threading.Semaphore(CONCURRENCY)

def kirim_request():
    # TODO 1 (SELESAI): GET ke TARGET_URL, baca body, update `hasil` pakai lock.
    mulai = time.time()
    try:
        with urllib.request.urlopen(TARGET_URL, timeout=5) as resp:
            body = resp.read().decode()
        durasi_ms = (time.time() - mulai) * 1000
        # TODO 2 (SELESAI): ekstrak instance_id dari body.
        # Format response dari app/app.py: "Ditangani oleh instance: <INSTANCE_ID>"
        instance_id = body.strip().split(":")[-1].strip()

        with lock:
            hasil[instance_id] += 1
            latensi_ms.append(durasi_ms)
    except Exception as e:
        # HTTPError (mis. 502 Bad Gateway dari Nginx saat backend mati) punya atribut `code`
        kode = getattr(e, "code", None)
        jenis = f"HTTP {kode}" if kode else type(e).__name__
        with lock:
            error[jenis] += 1
    finally:
        # TODO 3 (SELESAI, bagian 3/3): lepas slot supaya thread berikutnya bisa jalan.
        slot.release()

def main():
    print(f"Mengirim {TOTAL_REQUESTS} request dengan concurrency {CONCURRENCY} ...")
    start = time.time()

    threads = []
    for _ in range(TOTAL_REQUESTS):
        # TODO 3 (SELESAI, bagian 2/3): tunggu sampai ada slot kosong
        # (maks. CONCURRENCY thread aktif bersamaan).
        slot.acquire()
        t = threading.Thread(target=kirim_request)
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()

    durasi = time.time() - start
    total_sukses = sum(hasil.values())
    total_error = sum(error.values())

    print(f"\nSelesai dalam {durasi:.2f} detik")
    print("Distribusi beban per instance:")
    for instance_id, jumlah in sorted(hasil.items()):
        persen = jumlah / total_sukses * 100
        print(f"  {instance_id}: {jumlah} request ({persen:.1f}%)")

    print(f"\nTotal sukses : {total_sukses}")
    print(f"Total error  : {total_error}")
    for jenis, jumlah in error.most_common():
        print(f"  {jenis}: {jumlah}")

    if latensi_ms:
        rata2 = sum(latensi_ms) / len(latensi_ms)
        print(f"Rata-rata latensi (request sukses): {rata2:.2f} ms")
    else:
        print("Rata-rata latensi: - (tidak ada request sukses)")

if __name__ == "__main__":
    main()
