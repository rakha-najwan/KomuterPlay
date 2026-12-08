
import json
import math
import tkinter as tk
from pathlib import Path
from tkinter import ttk


DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rute_jakarta.json"
)

WARNA_MRT = "#e53935"
WARNA_TULISAN = "#263238"
WARNA_GARIS = "#dddddd"


def muat_data():
    """Memuat data stasiun dan koneksi dari file JSON."""
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def render_map(user):
    """Menampilkan peta dan informasi lokal KomuterPlay."""
    data = muat_data()

    stasiun = data["stasiun_halte"]
    koneksi = data["koneksi_antarmoda"]

    frame = ttk.Frame(user)

    ttk.Label(
        frame,
        text="Peta KomuterPlay",
        font=("Arial", 17, "bold")
    ).pack(pady=(12, 3))

    ttk.Label(
        frame,
        text="Koridor MRT Jakarta: Sudirman - Thamrin - Blok M",
        font=("Arial", 10)
    ).pack(pady=(0, 10))

    lebar = 900
    tinggi = 620

    canvas = tk.Canvas(
        frame,
        width=lebar,
        height=tinggi,
        background="white",
        highlightthickness=1,
        highlightbackground=WARNA_GARIS
    )

    canvas.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=(0, 8)
    )

    area_kiri = 260
    area_kanan = 640
    area_atas = 45
    area_bawah = 565

    lat_min = min(s["latitude"] for s in stasiun)
    lat_max = max(s["latitude"] for s in stasiun)
    lon_min = min(s["longitude"] for s in stasiun)
    lon_max = max(s["longitude"] for s in stasiun)

    faktor_bujur = math.cos(
        math.radians((lat_min + lat_max) / 2)
    )

    rentang_x = (lon_max - lon_min) * faktor_bujur or 1
    rentang_y = lat_max - lat_min or 1

    skala = min(
        (area_kanan - area_kiri) / rentang_x,
        (area_bawah - area_atas) / rentang_y
    )

    lebar_peta = rentang_x * skala
    tinggi_peta = rentang_y * skala

    offset_x = (
        area_kiri + area_kanan - lebar_peta
    ) / 2

    offset_y = (
        area_atas + area_bawah - tinggi_peta
    ) / 2

    def posisi_stasiun(stasiun_id):
        """Mengubah koordinat geografis menjadi posisi canvas."""
        item = next(
            (s for s in stasiun if s["id"] == stasiun_id),
            None
        )

        if item is None:
            return None

        x = offset_x + (
            (item["longitude"] - lon_min)
            * faktor_bujur
            * skala
        )

        y = offset_y + (
            (lat_max - item["latitude"])
            * skala
        )

        return x, y

    def tampilkan_info(stasiun_id):
        """Menampilkan informasi lokal suatu stasiun."""
        item_stasiun = next(
            (
                s for s in stasiun
                if s["id"] == stasiun_id
            ),
            None
        )

        if item_stasiun is None:
            return

        umkm = [
            item for item in data.get("info_lokasi", [])
            if item.get("stasiun_terdekat")
            == item_stasiun["nama"]
        ]

        pins = [
            item for item in data.get("discovery_pins", [])
            if item.get("stasiun_terdekat")
            == item_stasiun["nama"]
        ]

        popup = tk.Toplevel(user.winfo_toplevel())
        popup.title(item_stasiun["nama"])
        popup.geometry("440x560")
        popup.resizable(False, False)
        popup.transient(user.winfo_toplevel())

        container = ttk.Frame(popup, padding=18)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text=item_stasiun["nama"],
            font=("Arial", 17, "bold")
        ).pack(anchor="w")

        ttk.Label(
            container,
            text="Informasi Stasiun KomuterPlay",
            font=("Arial", 10)
        ).pack(anchor="w", pady=(3, 12))

        ttk.Label(
            container,
            text="Moda Transportasi",
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        ttk.Label(
            container,
            text=", ".join(item_stasiun["moda"]),
            wraplength=390
        ).pack(anchor="w", pady=(3, 12))

        ttk.Separator(container).pack(
            fill="x",
            pady=8
        )

        ttk.Label(
            container,
            text=f"UMKM Sekitar ({len(umkm)})",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(3, 7))

        for lokasi in umkm:
            ttk.Label(
                container,
                text=(
                    f"• {lokasi['nama']}\n"
                    f"  {lokasi['deskripsi']}"
                ),
                wraplength=390,
                justify="left"
            ).pack(anchor="w", pady=5)

        if not umkm:
            ttk.Label(
                container,
                text="Belum ada informasi UMKM."
            ).pack(anchor="w")

        ttk.Separator(container).pack(
            fill="x",
            pady=8
        )

        ttk.Label(
            container,
            text=f"Discovery Pins ({len(pins)})",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(3, 7))

        for pin in pins:
            ttk.Label(
                container,
                text=(
                    f"• {pin['nama']}\n"
                    f"  {pin['deskripsi']}\n"
                    f"  Reward: {pin['poin_reward']} poin"
                ),
                wraplength=390,
                justify="left"
            ).pack(anchor="w", pady=5)

        if not pins:
            ttk.Label(
                container,
                text="Belum ada Discovery Pins."
            ).pack(anchor="w")

        ttk.Button(
            container,
            text="Tutup",
            command=popup.destroy
        ).pack(pady=(15, 0))

    # Gambar jalur MRT
    for jalur in koneksi:
        asal = posisi_stasiun(jalur["asal"])
        tujuan = posisi_stasiun(jalur["tujuan"])

        if asal is None or tujuan is None:
            continue

        canvas.create_line(
            asal[0],
            asal[1],
            tujuan[0],
            tujuan[1],
            fill=WARNA_MRT,
            width=5,
            capstyle=tk.ROUND
        )

    # Pengaturan posisi label stasiun
    pengaturan_label = {
        "dukuh_atas": {
            "sisi": "kiri",
            "offset_y": 0
        },
        "bundaran_hi": {
            "sisi": "kanan",
            "offset_y": 0
        },
        "setiabudi": {
            "sisi": "kiri",
            "offset_y": 0
        },
        "bendungan_hilir": {
            "sisi": "kanan",
            "offset_y": 0
        },
        "istora": {
            "sisi": "kiri",
            "offset_y": 0
        },
        "senayan": {
            "sisi": "kanan",
            "offset_y": 0
        },
        "asean": {
            "sisi": "kiri",
            "offset_y": 0
        },
        "blok_m": {
            "sisi": "kanan",
            "offset_y": 0
        }
    }

    # Gambar titik dan label stasiun
    for item in stasiun:
        posisi = posisi_stasiun(item["id"])

        if posisi is None:
            continue

        x, y = posisi

        titik = canvas.create_oval(
            x - 8,
            y - 8,
            x + 8,
            y + 8,
            fill="white",
            outline=WARNA_MRT,
            width=3,
            tags=("stasiun",)
        )

        pengaturan = pengaturan_label.get(
            item["id"],
            {"sisi": "kanan", "offset_y": 0}
        )

        y_label = y + pengaturan["offset_y"]

        if pengaturan["sisi"] == "kiri":
            x_label = x - 18
            anchor = "e"
        else:
            x_label = x + 18
            anchor = "w"

        label_id = canvas.create_text(
            x_label,
            y_label,
            text=item["nama"],
            anchor=anchor,
            fill=WARNA_TULISAN,
            font=("Arial", 10, "bold")
        )

        # Klik titik stasiun untuk membuka pop-up
        canvas.tag_bind(
            titik,
            "<Button-1>",
            lambda event, sid=item["id"]:
                tampilkan_info(sid)
        )

        # Klik nama stasiun untuk membuka pop-up
        canvas.tag_bind(
            label_id,
            "<Button-1>",
            lambda event, sid=item["id"]:
                tampilkan_info(sid)
        )

        # Efek cursor saat diarahkan ke titik
        canvas.tag_bind(
            titik,
            "<Enter>",
            lambda event: canvas.config(cursor="hand2")
        )

        canvas.tag_bind(
            titik,
            "<Leave>",
            lambda event: canvas.config(cursor="")
        )

        canvas.tag_bind(
            label_id,
            "<Enter>",
            lambda event: canvas.config(cursor="hand2")
        )

        canvas.tag_bind(
            label_id,
            "<Leave>",
            lambda event: canvas.config(cursor="")
        )

    # Legenda peta
    legenda = ttk.Frame(frame)
    legenda.pack(pady=(0, 12))

    canvas_jalur = tk.Canvas(
        legenda,
        width=45,
        height=24,
        highlightthickness=0
    )

    canvas_jalur.pack(side="left")

    canvas_jalur.create_line(
        4,
        12,
        40,
        12,
        fill=WARNA_MRT,
        width=5
    )

    ttk.Label(
        legenda,
        text="Jalur MRT",
        font=("Arial", 10)
    ).pack(side="left", padx=(4, 20))

    canvas_stasiun = tk.Canvas(
        legenda,
        width=24,
        height=24,
        highlightthickness=0
    )

    canvas_stasiun.pack(side="left")

    canvas_stasiun.create_oval(
        5,
        5,
        19,
        19,
        fill="white",
        outline=WARNA_MRT,
        width=3
    )

    ttk.Label(
        legenda,
        text="Stasiun",
        font=("Arial", 10)
    ).pack(side="left", padx=(4, 0))

    return frame
