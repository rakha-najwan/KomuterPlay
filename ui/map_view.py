
import json
import html
import sys
from pathlib import Path

import streamlit as st
import folium
from streamlit_folium import st_folium


# ============================================================
# PATH PROYEK
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "rute_jakarta.json"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.transit_engine import cari_jalur, cari_rute


# ============================================================
# MEMUAT DATA
# ============================================================

def muat_data_map():
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        st.error("File data/rute_jakarta.json tidak ditemukan.")
        return {}

    except json.JSONDecodeError:
        st.error("Format JSON tidak valid.")
        return {}


# ============================================================
# HELPER
# ============================================================

def format_rupiah(nominal):
    return f"Rp {int(nominal):,}".replace(",", ".")


def aman(teks):
    return html.escape(str(teks))


def ambil_stasiun_terdekat(item):
    return (
        item.get("stasiun_terdekat")
        or item.get("nama_stasiun")
        or item.get("stasiun")
        or ""
    )


def ambil_daftar_rute(hasil):
    if isinstance(hasil, dict):
        return hasil.get("jalur", [])

    if isinstance(hasil, list):
        return hasil

    return []


def buat_koridor_mrt(koneksi):
    """
    Menyusun urutan koridor MRT berdasarkan
    koneksi MRT Jakarta dalam dataset.
    """

    koneksi_mrt = [
        item for item in koneksi
        if item.get("moda") == "MRT Jakarta"
    ]

    if not koneksi_mrt:
        return []

    jalur = [koneksi_mrt[0]["asal"]]

    for item in koneksi_mrt:
        asal = item["asal"]
        tujuan = item["tujuan"]

        if jalur[-1] == asal:
            jalur.append(tujuan)

    return jalur


def buat_popup_stasiun(item, daftar_umkm, daftar_pin):
    nama = aman(item.get("nama", "Stasiun"))
    moda = ", ".join(item.get("moda", []))

    bagian_umkm = ""

    for lokasi in daftar_umkm:
        bagian_umkm += f"""
        <li>
            <b>{aman(lokasi.get("nama", "UMKM"))}</b><br>
            {aman(lokasi.get("deskripsi", ""))}
        </li>
        """

    if not bagian_umkm:
        bagian_umkm = "<li>Belum ada data UMKM.</li>"

    bagian_pin = ""

    for pin in daftar_pin:
        bagian_pin += f"""
        <li>
            <b>{aman(pin.get("nama", "Lokasi"))}</b><br>
            {aman(pin.get("deskripsi", ""))}
            <br>
            Reward: +{pin.get("poin_reward", 0)} poin
        </li>
        """

    if not bagian_pin:
        bagian_pin = "<li>Belum ada Discovery Pin.</li>"

    return f"""
    <div style="
        width: 250px;
        font-family: Arial, sans-serif;
        font-size: 12px;
    ">
        <h3 style="color:#1769AA;">
            🚆 {nama}
        </h3>

        <b>Moda transportasi:</b><br>
        {aman(moda)}

        <hr>

        <b>🍜 UMKM Sekitar</b>
        <ul>{bagian_umkm}</ul>

        <hr>

        <b>📍 Discovery Pins</b>
        <ul>{bagian_pin}</ul>
    </div>
    """


# ============================================================
# RENDER MAP
# ============================================================

def render_map(user=None):

    st.subheader("🗺️ Peta Interaktif KomuterPlay")

    st.caption(
        "Jelajahi koridor MRT Jakarta, "
        "temukan UMKM lokal, dan kunjungi Discovery Pins."
    )

    data = muat_data_map()

    if not data:
        return

    stasiun = data.get("stasiun_halte", [])
    koneksi = data.get("koneksi_antarmoda", [])
    umkm = data.get("info_lokasi", [])
    discovery = data.get("discovery_pins", [])

    if not stasiun:
        st.warning("Data stasiun belum tersedia.")
        return

    stasiun_by_id = {
        item["id"]: item
        for item in stasiun
    }

    nama_to_id = {
        item["nama"]: item["id"]
        for item in stasiun
    }

    nama_stasiun = list(nama_to_id.keys())

    # ========================================================
    # PENCARIAN RUTE
    # ========================================================

    st.markdown("### 🔍 Cari Rute MRT")

    kolom_asal, kolom_tujuan = st.columns(2)

    with kolom_asal:
        asal = st.selectbox(
            "Stasiun Asal",
            nama_stasiun,
            key="map_asal"
        )

    with kolom_tujuan:
        tujuan = st.selectbox(
            "Stasiun Tujuan",
            nama_stasiun,
            index=len(nama_stasiun) - 1,
            key="map_tujuan"
        )

    asal_id = nama_to_id[asal]
    tujuan_id = nama_to_id[tujuan]

    jalur_ids = []
    hasil_rute = None

    if asal_id == tujuan_id:

        st.info(
            "Pilih stasiun asal dan tujuan yang berbeda."
        )

    else:

        try:
            hasil_jalur = cari_jalur(asal_id, tujuan_id)
            hasil_rute = cari_rute(asal_id, tujuan_id)

            jalur_ids = ambil_daftar_rute(hasil_jalur)

            if hasil_jalur and jalur_ids and hasil_rute:

                nama_jalur = [
                    stasiun_by_id[sid]["nama"]
                    for sid in jalur_ids
                    if sid in stasiun_by_id
                ]

                m1, m2, m3 = st.columns(3)

                m1.metric(
                    "Estimasi Waktu",
                    f"{hasil_rute['estimasi_menit']} menit"
                )

                m2.metric(
                    "Estimasi Tarif",
                    format_rupiah(
                        hasil_rute["total_tarif"]
                    )
                )

                m3.metric(
                    "Reward",
                    f"+{hasil_rute['poin_reward']} poin"
                )

                st.success(
                    " ➜ ".join(nama_jalur)
                )

                st.caption(
                    "Moda: " + ", ".join(hasil_rute["moda"])
                )

            else:
                st.warning("Rute belum ditemukan.")

        except Exception as error:
            st.error(f"Gagal mencari rute: {error}")

    # ========================================================
    # KOORDINAT STASIUN
    # ========================================================

    koordinat_by_id = {}

    for item in stasiun:

        try:
            koordinat_by_id[item["id"]] = [
                float(item["latitude"]),
                float(item["longitude"])
            ]

        except (KeyError, TypeError, ValueError):
            continue

    if not koordinat_by_id:
        st.error("Koordinat stasiun tidak tersedia.")
        return

    koordinat_semua = list(koordinat_by_id.values())

    pusat_lat = sum(
        titik[0] for titik in koordinat_semua
    ) / len(koordinat_semua)

    pusat_lon = sum(
        titik[1] for titik in koordinat_semua
    ) / len(koordinat_semua)

    peta = folium.Map(
        location=[pusat_lat, pusat_lon],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True
    )

    # ========================================================
    # GARIS KORIDOR MRT UTAMA
    # ========================================================

    koridor_ids = buat_koridor_mrt(koneksi)

    koordinat_koridor = [
        koordinat_by_id[sid]
        for sid in koridor_ids
        if sid in koordinat_by_id
    ]

    if len(koordinat_koridor) >= 2:

        folium.PolyLine(
            locations=koordinat_koridor,
            color="#1769AA",
            weight=6,
            opacity=0.9,
            tooltip="Koridor MRT Jakarta"
        ).add_to(peta)

    # ========================================================
    # GARIS RUTE PILIHAN
    # ========================================================

    if len(jalur_ids) >= 2:

        koordinat_rute = [
            koordinat_by_id[sid]
            for sid in jalur_ids
            if sid in koordinat_by_id
        ]

        if len(koordinat_rute) >= 2:

            folium.PolyLine(
                locations=koordinat_rute,
                color="#F59E0B",
                weight=8,
                opacity=1,
                tooltip="Rute pilihan KomuterPlay"
            ).add_to(peta)

    # ========================================================
    # KELOMPOKKAN UMKM DAN DISCOVERY PINS
    # ========================================================

    umkm_by_stasiun = {}
    discovery_by_stasiun = {}

    for item in umkm:

        nama = ambil_stasiun_terdekat(item)

        if nama:
            umkm_by_stasiun.setdefault(
                nama, []
            ).append(item)

    for item in discovery:

        nama = ambil_stasiun_terdekat(item)

        if nama:
            discovery_by_stasiun.setdefault(
                nama, []
            ).append(item)

    # ========================================================
    # MARKER SEMUA STASIUN
    # ========================================================

    for item in stasiun:

        sid = item["id"]

        if sid not in koordinat_by_id:
            continue

        nama = item["nama"]
        koordinat = koordinat_by_id[sid]

        daftar_umkm = umkm_by_stasiun.get(nama, [])
        daftar_pin = discovery_by_stasiun.get(nama, [])

        popup_html = buat_popup_stasiun(
            item,
            daftar_umkm,
            daftar_pin
        )

        # Semua marker stasiun menggunakan warna konsisten
        folium.CircleMarker(
            location=koordinat,
            radius=8,
            color="#FFFFFF",
            weight=2,
            fill=True,
            fill_color="#1769AA",
            fill_opacity=1,
            tooltip=nama,
            popup=folium.Popup(
                popup_html,
                max_width=320
            )
        ).add_to(peta)

    # ========================================================
    # TAMPILKAN PETA
    # ========================================================

    peta.fit_bounds(koordinat_semua)

    st.markdown("### 🚉 Peta Jalur dan Stasiun")

    st_folium(
        peta,
        height=600,
        use_container_width=True,
        returned_objects=[],
        key="komuterplay_map_v2"
    )

    # ========================================================
    # LEGENDA
    # ========================================================

    st.markdown("### Keterangan Peta")

    l1, l2 = st.columns(2)

    l1.markdown(
        "🔵 **Marker stasiun**"
    )

    l2.markdown(
        "🔷 **Garis biru:** Koridor MRT utama"
    )

    st.markdown(
        "🟠 **Garis oranye:** Rute yang dipilih"
    )

    # ========================================================
    # DAFTAR UMKM
    # ========================================================

    st.divider()

    st.markdown("### 🍜 UMKM Sekitar Stasiun")

    if umkm:

        for lokasi in umkm:

            with st.expander(
                lokasi.get("nama", "UMKM")
            ):

                st.write(
                    lokasi.get(
                        "deskripsi",
                        "Tidak ada deskripsi."
                    )
                )

                st.caption(
                    "Stasiun terdekat: "
                    + (
                        ambil_stasiun_terdekat(lokasi)
                        or "Belum ditentukan"
                    )
                )

    else:
        st.info("Belum ada data UMKM.")

    # ========================================================
    # DISCOVERY PINS
    # ========================================================

    st.divider()

    st.markdown("### 📍 Discovery Pins")

    if discovery:

        for pin in discovery:

            with st.expander(
                pin.get("nama", "Discovery Pin")
            ):

                st.write(
                    pin.get(
                        "deskripsi",
                        "Tidak ada deskripsi."
                    )
                )

                st.caption(
                    "Stasiun terdekat: "
                    + (
                        ambil_stasiun_terdekat(pin)
                        or "Belum ditentukan"
                    )
                )

                st.caption(
                    f"Reward: +{pin.get('poin_reward', 0)} poin"
                )

    else:
        st.info("Belum ada Discovery Pins.")
if __name__ == "__main__":
    render_map()