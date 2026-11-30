# core/gamification.py

# 1. Daftar Level Komuter
LEVEL_THRESHOLDS = [
    (0, "Level 1 • Pejalan Pemula", 200),
    (200, "Level 2 • Komuter Rutin", 500),
    (500, "Level 3 • Penjelajah Kota", 1000),
    (1000, "Level 4 • Master Transum", 2000),
]

# 2. Daftar Misi Harian & Event (Task & Event)
DEFAULT_TASKS = [
    {
        "id": "task_1",
        "judul": "Tap-in Transum Hari Ini",
        "deskripsi": "Gunakan KRL, MRT, LRT, atau TransJakarta minimal 1 kali hari ini.",
        "poin": 20,
        "kategori": "Misi Harian",
        "ikon": "🚆"
    },
    {
        "id": "task_2",
        "judul": "Komuter Multi-Moda",
        "deskripsi": "Berpindah antar 2 moda transportasi berbeda dalam satu hari.",
        "poin": 50,
        "kategori": "Misi Harian",
        "ikon": "🔄"
    },
    {
        "id": "task_3",
        "judul": "Pejuang Jam Sibuk",
        "deskripsi": "Lakukan perjalanan di pagi hari (06.00 - 09.00 WIB).",
        "poin": 30,
        "kategori": "Misi Harian",
        "ikon": "🌅"
    },
    {
        "id": "event_1",
        "judul": "Event: Car Free Week",
        "deskripsi": "Naik transportasi umum 5 hari berturut-turut minggu ini.",
        "poin": 150,
        "kategori": "Event Spesial",
        "ikon": "🌿"
    },
]

# 3. Katalog Hadiah (Redeem Point)
REDEEM_CATALOG = [
    {
        "id": "vcr_1",
        "nama": "Potongan Tiket Transum Rp 3.500",
        "deskripsi": "Berlaku untuk 1x perjalanan TransJakarta, MRT, atau KRL.",
        "harga_poin": 100,
        "kategori": "Tiket",
        "ikon": "🎫"
    },
    {
        "id": "vcr_2",
        "nama": "Voucher Kopi Stasiun Rp 15.000",
        "deskripsi": "Tukarkan di gerai kopi rekanan area stasiun.",
        "harga_poin": 250,
        "kategori": "F&B",
        "ikon": "☕"
    },
    {
        "id": "vcr_3",
        "nama": "Cashback Saldo E-Money Rp 10.000",
        "deskripsi": "Langsung masuk ke saldo E-Money KomuterPlay kamu.",
        "harga_poin": 300,
        "kategori": "E-Money",
        "ikon": "💳"
    },
    {
        "id": "vcr_4",
        "nama": "Gratis Perjalanan 1 Hari Penuh",
        "deskripsi": "Bebas naik transum seharian tanpa potong saldo.",
        "harga_poin": 500,
        "kategori": "Tiket",
        "ikon": "🌟"
    },
]


def hitung_level(poin: int):
    """Mengembalikan nama level saat ini dan target poin untuk level berikutnya."""
    nama_level = LEVEL_THRESHOLDS[0][1]
    target_berikutnya = LEVEL_THRESHOLDS[0][2]

    for batas_bawah, nama, target in LEVEL_THRESHOLDS:
        if poin >= batas_bawah:
            nama_level = nama
            target_berikutnya = target

    return nama_level, target_berikutnya


def klaim_misi(user: dict, task_id: str, selesai_set: set):
    """Menambahkan poin user jika misi belum pernah diklaim."""
    if task_id in selesai_set:
        return False, "Misi ini sudah pernah kamu klaim!"

    task = next((t for t in DEFAULT_TASKS if t["id"] == task_id), None)
    if not task:
        return False, "Misi tidak ditemukan."

    user["poin"] += task["poin"]
    selesai_set.add(task_id)

    # Update level & target otomatis
    level_baru, target_baru = hitung_level(user["poin"])
    user["level"] = level_baru
    user["target_poin_level"] = target_baru

    return True, f"Berhasil! Kamu dapat +{task['poin']} Poin dari '{task['judul']}'."


def tukar_poin(user: dict, voucher_id: str, riwayat_voucher: list):
    """Mengurangi poin user dan menyimpan voucher ke riwayat jika poin cukup."""
    voucher = next((v for v in REDEEM_CATALOG if v["id"] == voucher_id), None)
    if not voucher:
        return False, "Voucher tidak ditemukan."

    if user["poin"] < voucher["harga_poin"]:
        kurang = voucher["harga_poin"] - user["poin"]
        return False, f"Poin belum cukup! Kamu masih kurang {kurang} poin lagi."

    user["poin"] -= voucher["harga_poin"]
    riwayat_voucher.append(voucher["nama"])

    # Update level & target otomatis
    level_baru, target_baru = hitung_level(user["poin"])
    user["level"] = level_baru
    user["target_poin_level"] = target_baru

    return True, f"Selamat! '{voucher['nama']}' berhasil ditukarkan."