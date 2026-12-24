"""
Tugas 12 - Aplikasi Flask sederhana untuk dideploy ke platform PaaS.
"""

import os
import datetime
from flask import Flask, jsonify

app = Flask(__name__)

NAMA_KELOMPOK = (
    "Kelompok FoodGo - Didit Septa Putra (103072400071), "
    "Alif Rifqi Pratama (103072400133), "
    "Wirajalu Setyonegoro Wibowo (103072400094), "
    "Muhammad Chaesar Pratama (103072400119)"
)


@app.route("/")
def index():
    waktu_server = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return (
        "<h1>Tugas 12 - Implementasi PaaS (FoodGo)</h1>"
        f"<p><strong>Kelompok:</strong> {NAMA_KELOMPOK}</p>"
        f"<p><strong>Waktu Server:</strong> {waktu_server}</p>"
        '<p>Endpoint kesehatan: <a href="/health">/health</a></p>'
    )


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "foodgo-paas-flask",
        "kelompok": NAMA_KELOMPOK,
        "timestamp": datetime.datetime.now().isoformat(),
    })


if __name__ == "__main__":
    # Platform PaaS umumnya menyediakan PORT lewat environment variable.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
