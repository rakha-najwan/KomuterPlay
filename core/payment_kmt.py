import os
import sys
from io import BytesIO
import qrcode

# Pastikan folder utama proyek terbaca saat file ini di-Run langsung di VS Code
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.models import AkunKomuter, TiketPerjalanan
from core.database import muat_akun, simpan_akun


def proses_topup_emoney(user: AkunKomuter, nominal: int) -> tuple[bool, str]:
    """Memproses simulasi top-up E-Money dan langsung menyimpan ke SQLite."""
    if nominal < 10000:
        return False, "Minimal top-up E-Money adalah Rp10.000."

    berhasil = user.dompet.top_up(nominal)
    if berhasil:
        simpan_akun(user)
        return True, f"Top-up Rp{nominal:,} berhasil! Saldo E-Money sekarang: Rp{user.dompet.get_saldo():,}."
    return False, "Nominal top-up tidak valid."


def buat_qr_tiket(tiket: TiketPerjalanan) -> BytesIO:
    """Menghasilkan gambar QR Code tiket dalam format PNG (memori BytesIO) siap tampil di Streamlit."""
    rute_str = " -> ".join(tiket.daftar_moda)
    payload_qr = (
        f"KOMUTERPLAY-TICKET\n"
        f"ID: {tiket.id_tiket}\n"
        f"Rute: {tiket.asal} ke {tiket.tujuan}\n"
        f"Moda: {rute_str}\n"
        f"Tarif: Rp{tiket.total_tarif:,}\n"
        f"Waktu: {tiket.waktu_pesan}\n"
        f"Status: {tiket.status}"
    )

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(payload_qr)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def checkout_tiket_terpadu(
    user: AkunKomuter,
    asal: str,
    tujuan: str,
    info_rute: dict,
    metode: str = "EMONEY"
) -> dict:
    """
    Sistem single checkout ala GoTransit.
    Parameter info_rute wajib mengikuti kontrak dict Anggota 2:
    {"moda": list, "total_tarif": int, "estimasi_menit": int, "poin_reward": int}
    """
    daftar_moda = info_rute["moda"]
    total_tarif = info_rute["total_tarif"]
    poin_reward = info_rute["poin_reward"]

    tiket = user.beli_tiket(
        asal=asal,
        tujuan=tujuan,
        daftar_moda=daftar_moda,
        total_tarif=total_tarif,
        poin_reward=poin_reward,
        metode=metode
    )

    if tiket is None:
        return {
            "sukses": False,
            "pesan": f"Pembayaran gagal. Saldo {metode} tidak mencukupi (butuh Rp{total_tarif:,}).",
            "tiket": None,
            "qr_bytes": None
        }

    # Simpan perubahan saldo, riwayat tiket, dan poin baru ke SQLite
    simpan_akun(user)
    qr_bytes = buat_qr_tiket(tiket)

    return {
        "sukses": True,
        "pesan": f"Checkout berhasil! +{poin_reward} Poin ditambahkan.",
        "tiket": tiket,
        "qr_bytes": qr_bytes
    }


# Blok uji coba mandiri menggunakan dummy data sesuai kontrak Anggota 2
def tautkan_kartu_kmt(user: AkunKomuter, nomor_kartu: str, saldo_awal: int = 25000) -> tuple[bool, str]:
    """Menautkan nomor fisik Kartu Multi Trip (KMT) ke akun pengguna."""
    nomor_bersih = nomor_kartu.strip().replace(" ", "")
    if len(nomor_bersih) < 8 or not nomor_bersih.isdigit():
        return False, "Nomor KMT harus berupa angka minimal 8 digit."

    user.tautkan_kmt(nomor_bersih, saldo_awal)
    simpan_akun(user)
    return True, f"KMT {nomor_bersih} berhasil ditautkan (Saldo: Rp{saldo_awal:,})."


def proses_topup_kmt(user: AkunKomuter, nominal: int) -> tuple[bool, str]:
    """Simulasi top-up saldo KMT."""
    if user.kmt is None:
        return False, "Belum ada kartu KMT yang ditautkan."
    if nominal < 10000:
        return False, "Minimal top-up KMT adalah Rp10.000."

    user.kmt.top_up(nominal)
    simpan_akun(user)
    return True, f"Top-up KMT Rp{nominal:,} berhasil! Saldo KMT: Rp{user.kmt.get_saldo():,}."


def simulasi_tap_kmt(
    user: AkunKomuter,
    stasiun_asal: str,
    stasiun_tujuan: str,
    tarif: int = 4000,
    poin_reward: int = 35
) -> dict:
    """Simulasi tap-in/tap-out KMT yang otomatis memotong saldo KMT dan menyinkronkan poin."""
    if user.kmt is None:
        return {"sukses": False, "pesan": "Tautkan kartu KMT terlebih dahulu.", "tiket": None}

    tiket = user.beli_tiket(
        asal=stasiun_asal,
        tujuan=stasiun_tujuan,
        daftar_moda=["KRL Commuter Line (Tap KMT)"],
        total_tarif=tarif,
        poin_reward=poin_reward,
        metode="KMT"
    )
    if tiket is None:
        return {"sukses": False, "pesan": f"Saldo KMT tidak cukup (butuh Rp{tarif:,}).", "tiket": None}

    simpan_akun(user)
    return {
        "sukses": True,
        "pesan": f"Tap KMT berhasil! Saldo terpotong Rp{tarif:,} & +{poin_reward} Poin tersinkron.",
        "tiket": tiket
    }


def pesan_ojol_penghubung(
    user: AkunKomuter,
    jenis_layanan: str,
    lokasi_jemput: str,
    lokasi_tujuan: str,
    jarak_km: float
) -> dict:
    """Modul pemesanan ojek online penghubung (First-Mile / Last-Mile) dibayar via E-Money."""
    tarif = max(8000, int(jarak_km * 3000))
    poin_reward = 25

    tiket = user.beli_tiket(
        asal=lokasi_jemput,
        tujuan=lokasi_tujuan,
        daftar_moda=[f"Ojol Penghubung ({jenis_layanan})"],
        total_tarif=tarif,
        poin_reward=poin_reward,
        metode="EMONEY"
    )
    if tiket is None:
        return {"sukses": False, "pesan": f"Saldo E-Money kurang (butuh Rp{tarif:,}).", "tiket": None}

    simpan_akun(user)
    return {
        "sukses": True,
        "pesan": f"Driver Ojol menuju {lokasi_jemput}! Tarif Rp{tarif:,} & +{poin_reward} Poin.",
        "tiket": tiket
    }

if __name__ == "__main__":
    user = muat_akun("U01", "Budi Komuter")
    print("Saldo awal:", user.dompet.get_saldo(), "| Poin awal:", user.get_poin())

    # 1. Uji Top-Up
    ok_topup, msg_topup = proses_topup_emoney(user, 20000)
    print("Top-up:", msg_topup)

    # 2. Uji Single Checkout + Generator QR (pakai dummy rute sesuai kontrak)
    dummy_rute = {
        "moda": ["Ojol", "KRL", "Transjakarta"],
        "total_tarif": 14500,
        "estimasi_menit": 40,
        "poin_reward": 60
    }
    hasil = checkout_tiket_terpadu(user, "Blok M", "Sudirman", dummy_rute, metode="EMONEY")
    print("Checkout:", hasil["pesan"])
    if hasil["sukses"]:
        print("Detail Tiket:", hasil["tiket"])
        print("Ukuran gambar QR (bytes):", len(hasil["qr_bytes"].getvalue()))
        print("Saldo akhir:", user.dompet.get_saldo(), "| Poin akhir:", user.get_poin())