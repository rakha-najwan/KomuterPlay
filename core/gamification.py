# core/gamification.py
from core.models import AkunKomuter, Misi
from core.database import simpan_akun

# 1. Daftar Misi Harian & Event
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

# 2. Katalog Hadiah (Redeem Point)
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
        "deskripsi": "Langsung menambah saldo E-Money KomuterPlay kamu sebesar Rp 10.000.",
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


def info_progres_level(poin: int):
    """Menghitung rasio progress bar dan teks level sesuai aturan AkunKomuter."""
    if poin < 300:
        rasio = min(poin / 300, 1.0)
        teks = f"Progres Level: {poin} / 300 poin menuju Komuter Andalan"
    elif poin < 1000:
        rasio = min((poin - 300) / (1000 - 300), 1.0)
        teks = f"Progres Level: {poin} / 1000 poin menuju Komuter Sultan"
    else:
        rasio = 1.0
        teks = f"Level Maksimal Tercapai! ({poin} Poin • Komuter Sultan)"
    return rasio, teks


def checkin_harian(user: AkunKomuter, sudah_checkin: bool):
    """Menambah streak harian dan bonus poin check-in ke database."""
    if sudah_checkin:
        return False, "Kamu sudah check-in hari ini! Kembali besok untuk lanjutkan streak."

    user.streak += 1
    bonus_poin = 15
    user.tambah_poin(bonus_poin)
    simpan_akun(user)
    return True, f"Check-in berhasil! Streak jadi {user.streak} hari (+{bonus_poin} Poin)."


def klaim_misi(user: AkunKomuter, task_id: str, selesai_set: set):
    """Memproses klaim misi menggunakan class Misi & AkunKomuter lalu simpan ke DB."""
    if task_id in selesai_set:
        return False, "Misi ini sudah pernah kamu klaim!"

    task = next((t for t in DEFAULT_TASKS if t["id"] == task_id), None)
    if not task:
        return False, "Misi tidak ditemukan."

    misi_obj = Misi(task["id"], task["judul"], target=1, reward_poin=task["poin"])
    misi_obj.tambah_progres(1)

    if user.klaim_misi(misi_obj):
        selesai_set.add(task_id)
        simpan_akun(user)
        return True, f"Berhasil! Kamu dapat +{task['poin']} Poin dari '{task['judul']}'."

    return False, "Gagal mengklaim misi."


def tukar_poin(user: AkunKomuter, voucher_id: str):
    """Menukarkan poin menjadi voucher & menyimpannya ke database SQLite."""
    voucher = next((v for v in REDEEM_CATALOG if v["id"] == voucher_id), None)
    if not voucher:
        return False, "Voucher tidak ditemukan."

    poin_saat_ini = user.get_poin()
    if poin_saat_ini < voucher["harga_poin"]:
        kurang = voucher["harga_poin"] - poin_saat_ini
        return False, f"Poin belum cukup! Kamu masih kurang {kurang} poin lagi."

    if user.redeem_voucher(voucher["nama"], voucher["harga_poin"]):
        # Jika voucher cashback E-Money, langsung tambahkan saldo dompet user
        if voucher["id"] == "vcr_3":
            user.dompet.top_up(10000)
        simpan_akun(user)
        return True, f"Selamat! '{voucher['nama']}' berhasil ditukarkan."

    return False, "Penukaran poin gagal diproses."