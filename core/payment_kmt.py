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