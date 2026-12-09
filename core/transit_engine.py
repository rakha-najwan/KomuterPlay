
import json
import heapq
from pathlib import Path


# Mengambil lokasi file JSON dari folder data
DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rute_jakarta.json"
)


def muat_data():
    """
    Memuat dataset transportasi Jakarta dari file JSON.

    Returns:
        dict: Data stasiun, halte, dan koneksi antarmoda.
    """
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def cari_jalur(asal, tujuan):
    """
    Menentukan jalur dengan estimasi waktu perjalanan terendah
    menggunakan algoritma Dijkstra.

    Args:
        asal (str): ID stasiun atau halte keberangkatan.
        tujuan (str): ID stasiun atau halte tujuan.

    Returns:
        dict | None: Informasi jalur, moda, tarif, dan estimasi
        waktu. Mengembalikan None jika jalur tidak ditemukan
        atau ID stasiun tidak valid.
    """
    data = muat_data()

    daftar_stasiun = {
        stasiun["id"]: stasiun
        for stasiun in data["stasiun_halte"]
    }

    # Pastikan stasiun asal dan tujuan tersedia
    if asal not in daftar_stasiun or tujuan not in daftar_stasiun:
        return None

    if asal == tujuan:
        return {
            "jalur": [asal],
            "moda": [],
            "total_tarif": 0,
            "estimasi_menit": 0
        }

    # Membuat graph dari data koneksi
    graph = {id_stasiun: [] for id_stasiun in daftar_stasiun}

    for koneksi in data["koneksi_antarmoda"]:
        titik_asal = koneksi["asal"]
        titik_tujuan = koneksi["tujuan"]

        if titik_asal not in graph or titik_tujuan not in graph:
            continue

        # Koneksi dianggap bisa dilalui dua arah
        graph[titik_asal].append(koneksi)

        koneksi_balik = {
            **koneksi,
            "asal": titik_tujuan,
            "tujuan": titik_asal
        }

        graph[titik_tujuan].append(koneksi_balik)

    # Inisialisasi Dijkstra
    jarak = {id_stasiun: float("inf") for id_stasiun in graph}
    jarak[asal] = 0

    sebelumnya = {}
    detail_koneksi = {}

    antrean = [(0, asal)]

    while antrean:
        waktu_sekarang, stasiun_sekarang = heapq.heappop(antrean)

        # Lewati data antrean yang sudah tidak paling optimal
        if waktu_sekarang > jarak[stasiun_sekarang]:
            continue

        if stasiun_sekarang == tujuan:
            break

        for koneksi in graph[stasiun_sekarang]:
            stasiun_berikutnya = koneksi["tujuan"]
            waktu_baru = (
                waktu_sekarang + koneksi["estimasi_menit"]
            )

            if waktu_baru < jarak[stasiun_berikutnya]:
                jarak[stasiun_berikutnya] = waktu_baru
                sebelumnya[stasiun_berikutnya] = stasiun_sekarang
                detail_koneksi[stasiun_berikutnya] = koneksi

                heapq.heappush(
                    antrean,
                    (waktu_baru, stasiun_berikutnya)
                )

    # Tidak ditemukan jalur
    if jarak[tujuan] == float("inf"):
        return None

    # Menyusun kembali jalur dari tujuan ke asal
    jalur = []
    koneksi_terpilih = []

    titik = tujuan

    while titik != asal:
        jalur.append(titik)
        koneksi_terpilih.append(detail_koneksi[titik])
        titik = sebelumnya[titik]

    jalur.append(asal)

    jalur.reverse()
    koneksi_terpilih.reverse()

    # Menghitung tarif satu kali untuk setiap moda
    tarif_per_moda = {}

    for koneksi in koneksi_terpilih:
        nama_moda = koneksi["moda"]
        tarif = koneksi["tarif_estimasi"]

        if nama_moda not in tarif_per_moda:
            tarif_per_moda[nama_moda] = tarif

    total_tarif = sum(tarif_per_moda.values())

    # Mengumpulkan moda yang digunakan
    moda = []

    for koneksi in koneksi_terpilih:
        nama_moda = koneksi["moda"]

        if nama_moda not in moda:
            moda.append(nama_moda)

    return {
        "jalur": jalur,
        "moda": moda,
        "total_tarif": total_tarif,
        "estimasi_menit": jarak[tujuan]
    }


def cari_rute(asal, tujuan):
    """
    Menyediakan hasil pencarian rute sesuai kontrak integrasi tim.

    Args:
        asal (str): ID lokasi keberangkatan.
        tujuan (str): ID lokasi tujuan.

    Returns:
        dict: Informasi moda transportasi, total tarif,
        estimasi waktu perjalanan, dan poin reward.
    """
    hasil = cari_jalur(asal, tujuan)

    if hasil is None:
        return {
            "moda": [],
            "total_tarif": 0,
            "estimasi_menit": 0,
            "poin_reward": 0
        }
    if asal == tujuan:
        return {
            "moda": [],
            "total_tarif": 0,
            "estimasi_menit": 0,
            "poin_reward": 0
        }

    return {
        "moda": hasil["moda"],
        "total_tarif": hasil["total_tarif"],
        "estimasi_menit": hasil["estimasi_menit"],
        "poin_reward": 50
    }
