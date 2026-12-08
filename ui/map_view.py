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

from core.database import simpan_akun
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
    """Menyusun urutan koridor MRT berdasarkan koneksi MRT Jakarta dalam dataset."""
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

    bagian_umkm = "".join(
        f"<li><b>{aman(lokasi.get('nama', 'UMKM'))}</b><br>{aman(lokasi.get('deskripsi', ''))}</li>"
        for lokasi in daftar_umkm
    ) or "<li>Belum ada data UMKM.</li>"

    bagian_pin = "".join(
        f"<li><b>{aman(pin.get('nama', 'Lokasi'))}</b><br>"
        f"{aman(pin.get('deskripsi', ''))}<br>"
        f"Reward: +{pin.get('poin_reward', 0)} poin</li>"
        for pin in daftar_pin
    ) or "<li>Belum ada Discovery Pin.</li>"

    return f"""
    <div style="width: 250px; font-family: Arial, sans-serif; font-size: 12px;">
        <h3 style="color:#1769AA; margin:0 0 6px 0;">🚆 {nama}</h3>
        <b>Moda transportasi:</b><br>{aman(moda)}
        <hr style="margin:6px 0;">
        <b>🍜 UMKM Sekitar</b>
        <ul style="margin:4px 0 6px 16px; padding:0;">{bagian_umkm}</ul>
        <hr style="margin:6px 0;">
        <b>📍 Discovery Pins</b>
        <ul style="margin:4px 0 0 16px; padding:0;">{bagian_pin}</ul>
    </div>
    """


# ============================================================
# RENDER MAP
# ============================================================

def render_map(user=None):
    st.subheader("🗺️ Peta Interaktif & Rute Antarmoda KomuterPlay")
    st.caption(
        "Jelajahi koridor MRT Jakarta, cari rute tercepat, temukan UMKM lokal, "
        "dan lakukan check-in di Discovery Pins."
    )

    if st.session_state.get("map_notif"):
        st.success(st.session_state.map_notif)
        st.session_state.map_notif = None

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

    stasiun_by_id = {item["id"]: item for item in stasiun}
    nama_to_id = {item["nama"]: item["id"] for item in stasiun}
    nama_stasiun = list(nama_to_id.keys())

    # ========================================================
    # PENCARIAN RUTE
    # ========================================================
    with st.container(border=True):
        st.markdown("#### 🔍 Cari Rute Perjalanan")

        kolom_asal, kolom_tujuan = st.columns(2)
        with kolom_asal:
            asal = st.selectbox("Stasiun Asal", nama_stasiun, key="map_asal")
        with kolom_tujuan:
            tujuan = st.selectbox(
                "Stasiun Tujuan",
                nama_stasiun,
                index=len(nama_stasiun) - 1,
                key="map_tujuan",
            )

        asal_id = nama_to_id[asal]
        tujuan_id = nama_to_id[tujuan]
        jalur_ids = []

        if asal_id == tujuan_id:
            st.info("Pilih stasiun asal dan tujuan yang berbeda.")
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
                    m1.metric("Estimasi Waktu", f"{hasil_rute['estimasi_menit']} menit")
                    m2.metric("Estimasi Tarif", format_rupiah(hasil_rute["total_tarif"]))
                    m3.metric("Potensi Reward", f"+{hasil_rute['poin_reward']} poin")

                    st.success(" ➜ ".join(nama_jalur))
                    st.caption("Moda: " + ", ".join(hasil_rute["moda"]))
                else:
                    st.warning("Rute belum ditemukan.")
            except Exception as error:
                st.error(f"Gagal mencari rute: {error}")

    # ========================================================
    # KOORDINAT & RENDER PETA FOLIUM
    # ========================================================
    koordinat_by_id = {}
    for item in stasiun:
        try:
            koordinat_by_id[item["id"]] = [
                float(item["latitude"]),
                float(item["longitude"]),
            ]
        except (KeyError, TypeError, ValueError):
            continue

    if not koordinat_by_id:
        st.error("Koordinat stasiun tidak tersedia.")
        return

    koordinat_semua = list(koordinat_by_id.values())
    pusat_lat = sum(titik[0] for titik in koordinat_semua) / len(koordinat_semua)
    pusat_lon = sum(titik[1] for titik in koordinat_semua) / len(koordinat_semua)

    peta = folium.Map(
        location=[pusat_lat, pusat_lon],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    # Garis koridor MRT utama (biru)
    koridor_ids = buat_koridor_mrt(koneksi)
    koordinat_koridor = [
        koordinat_by_id[sid] for sid in koridor_ids if sid in koordinat_by_id
    ]
    if len(koordinat_koridor) >= 2:
        folium.PolyLine(
            locations=koordinat_koridor,
            color="#1769AA",
            weight=6,
            opacity=0.85,
            tooltip="Koridor MRT Jakarta",
        ).add_to(peta)

    # Garis rute pilihan (oranye)
    if len(jalur_ids) >= 2:
        koordinat_rute = [
            koordinat_by_id[sid] for sid in jalur_ids if sid in koordinat_by_id
        ]
        if len(koordinat_rute) >= 2:
            folium.PolyLine(
                locations=koordinat_rute,
                color="#F59E0B",
                weight=8,
                opacity=1,
                tooltip="Rute pilihan KomuterPlay",
            ).add_to(peta)

    # Kelompokkan UMKM dan Discovery Pins berdasarkan stasiun
    umkm_by_stasiun = {}
    for item in umkm:
        nama_st = ambil_stasiun_terdekat(item)
        if nama_st:
            umkm_by_stasiun.setdefault(nama_st, []).append(item)

    discovery_by_stasiun = {}
    for item in discovery:
        nama_st = ambil_stasiun_terdekat(item)
        if nama_st:
            discovery_by_stasiun.setdefault(nama_st, []).append(item)

    # Marker semua stasiun (warna membedakan Asal, Tujuan, & stasiun lain)
    for item in stasiun:
        sid = item["id"]
        if sid not in koordinat_by_id:
            continue

        nama = item["nama"]
        koordinat = koordinat_by_id[sid]
        popup_html = buat_popup_stasiun(
            item,
            umkm_by_stasiun.get(nama, []),
            discovery_by_stasiun.get(nama, []),
        )

        if jalur_ids and sid == jalur_ids[0]:
            fill_warna = "#16A34A"  # Hijau: Asal
        elif jalur_ids and sid == jalur_ids[-1]:
            fill_warna = "#DC2626"  # Merah: Tujuan
        elif sid in jalur_ids:
            fill_warna = "#F59E0B"  # Oranye: Dilewati
        else:
            fill_warna = "#1769AA"  # Biru: Stasiun lainnya

        folium.CircleMarker(
            location=koordinat,
            radius=9 if (jalur_ids and sid in (jalur_ids[0], jalur_ids[-1])) else 7,
            color="#FFFFFF",
            weight=2,
            fill=True,
            fill_color=fill_warna,
            fill_opacity=1,
            tooltip=nama,
            popup=folium.Popup(popup_html, max_width=320),
        ).add_to(peta)

    peta.fit_bounds(koordinat_semua)

    st.markdown("#### 🚉 Peta Jalur dan Stasiun")
    st_folium(
        peta,
        height=520,
        use_container_width=True,
        returned_objects=[],
        key="komuterplay_map_v2",
    )

    # Legenda Peta
    l1, l2, l3, l4 = st.columns(4)
    l1.caption("🟢 **Stasiun Asal**")
    l2.caption("🔴 **Stasiun Tujuan**")
    l3.caption("🔷 **Garis Biru:** Koridor MRT")
    l4.caption("🟠 **Garis Oranye:** Rute Dipilih")

    # ========================================================
    # DISCOVERY PINS (CHECK-IN + BONUS POIN)
    # ========================================================
    st.divider()
    st.markdown("#### 📍 Discovery Pins — Check-In & Dapatkan Poin")
    st.caption(
        "Kunjungi titik ruang publik sekitar stasiun dan lakukan check-in untuk bonus poin."
    )

    if "checked_in_pins" not in st.session_state:
        st.session_state.checked_in_pins = set()

    if discovery:
        col_kiri, col_kanan = st.columns(2)
        for idx, pin in enumerate(discovery):
            kolom = col_kiri if idx % 2 == 0 else col_kanan
            pin_id = pin.get("id", f"pin_{idx}")
            poin_reward = int(pin.get("poin_reward", 0))
            stasiun_dekat = ambil_stasiun_terdekat(pin) or "Belum ditentukan"
            sudah_checkin = pin_id in st.session_state.checked_in_pins

            with kolom:
                with st.container(border=True):
                    st.markdown(f"**📌 {pin.get('nama', 'Discovery Pin')}**")
                    st.caption(f"🚆 Dekat Stasiun {stasiun_dekat} • ⭐ +{poin_reward} Poin")
                    st.write(pin.get("deskripsi", "Tidak ada deskripsi."))

                    if sudah_checkin:
                        st.button(
                            "✅ Sudah Check-In",
                            key=f"pin_{pin_id}",
                            disabled=True,
                            use_container_width=True,
                        )
                    else:
                        if st.button(
                            f"Check-In (+{poin_reward} Poin)",
                            key=f"pin_{pin_id}",
                            type="primary",
                            use_container_width=True,
                        ):
                            if user is not None:
                                user.tambah_poin(poin_reward)
                                simpan_akun(user)
                            st.session_state.checked_in_pins.add(pin_id)
                            st.session_state.map_notif = (
                                f"Check-in di {pin.get('nama', 'lokasi')} berhasil! "
                                f"+{poin_reward} Poin ditambahkan."
                            )
                            st.rerun()
    else:
        st.info("Belum ada Discovery Pins.")

    # ========================================================
    # DAFTAR UMKM SEKITAR STASIUN
    # ========================================================
    st.divider()
    st.markdown("#### 🍜 UMKM Sekitar Stasiun")

    if umkm:
        for lokasi in umkm:
            with st.expander(lokasi.get("nama", "UMKM")):
                st.write(lokasi.get("deskripsi", "Tidak ada deskripsi."))
                st.caption(
                    "Stasiun terdekat: "
                    + (ambil_stasiun_terdekat(lokasi) or "Belum ditentukan")
                )
    else:
        st.info("Belum ada data UMKM.")


if __name__ == "__main__":
    render_map()