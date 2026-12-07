import os
import sys
import streamlit as st
import folium
from streamlit_folium import st_folium

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.models import AkunKomuter
from core.database import simpan_akun
from core.transit_engine import muat_data, cari_jalur, cari_rute


def render_map(user: AkunKomuter) -> None:
    """Fungsi UI Peta Interaktif, Pencarian Rute, & Discovery Pins untuk app.py."""
    st.subheader("🗺️ Peta Interaktif & Pencarian Rute Antarmoda")

    # 1. Muat dataset stasiun, UMKM, dan Discovery Pins
    data = muat_data()
    daftar_stasiun = data["stasiun_halte"]
    id_ke_stasiun = {s["id"]: s for s in daftar_stasiun}
    nama_ke_id = {s["nama"]: s["id"] for s in daftar_stasiun}
    daftar_nama = list(nama_ke_id.keys())

    # Kelompokkan info UMKM & Discovery Pins berdasarkan nama stasiun
    umkm_per_stasiun = {}
    for info in data.get("info_lokasi", []):
        umkm_per_stasiun.setdefault(info["nama_stasiun"], []).append(info)

    pin_per_stasiun = {}
    for pin in data.get("discovery_pins", []):
        pin_per_stasiun.setdefault(pin["nama_stasiun"], []).append(pin)

    # Notifikasi check-in poin
    if st.session_state.get("map_notif"):
        st.success(st.session_state.map_notif)
        st.session_state.map_notif = None

    # 2. Panel Pencarian Rute Antarmoda
    with st.container(border=True):
        st.markdown("#### 🔍 Cari Rute Perjalanan")
        c1, c2 = st.columns(2)
        asal_nama = c1.selectbox("Stasiun Asal", daftar_nama, index=0)
        tujuan_nama = c2.selectbox("Stasiun Tujuan", daftar_nama, index=len(daftar_nama) - 1)

        asal_id = nama_ke_id[asal_nama]
        tujuan_id = nama_ke_id[tujuan_nama]

        jalur_ids = []
        if asal_id == tujuan_id:
            st.warning("Pilih stasiun asal dan tujuan yang berbeda untuk melihat rute.")
        else:
            hasil_jalur = cari_jalur(asal_id, tujuan_id)
            hasil_rute = cari_rute(asal_id, tujuan_id)

            if hasil_jalur:
                jalur_ids = hasil_jalur["jalur"]
                nama_jalur = " ➔ ".join(id_ke_stasiun[sid]["nama"] for sid in jalur_ids)

                m1, m2, m3 = st.columns(3)
                m1.metric("Estimasi Waktu", f"{hasil_rute['estimasi_menit']} Menit")
                m2.metric("Estimasi Tarif", f"Rp {hasil_rute['total_tarif']:,}")
                m3.metric("Potensi Reward", f"+{hasil_rute['poin_reward']} Poin")

                st.caption(f"**Moda:** {', '.join(hasil_rute['moda'])} | **Rute:** {nama_jalur}")
            else:
                st.error("Rute antar stasiun tersebut belum tersedia.")

    # 3. Render Peta Interaktif Folium
    peta = folium.Map(location=[-6.2185, 106.8110], zoom_start=13, tiles="OpenStreetMap")

    # Gambar garis rute (PolyLine) jika rute ditemukan
    if len(jalur_ids) >= 2:
        koordinat_rute = [
            [id_ke_stasiun[sid]["latitude"], id_ke_stasiun[sid]["longitude"]]
            for sid in jalur_ids
        ]
        folium.PolyLine(
            locations=koordinat_rute,
            color="#0B3D91",
            weight=5,
            opacity=0.85,
            tooltip="Jalur Rute Terpilih"
        ).add_to(peta)

    # Tambahkan marker tiap stasiun lengkap dengan pop-up info organik
    for s in daftar_stasiun:
        sid = s["id"]
        nama = s["nama"]
        moda_str = ", ".join(s["moda"])

        # Warna marker sesuai peran di rute
        if jalur_ids and sid == jalur_ids[0]:
            warna, ikon = "green", "play"
        elif jalur_ids and sid == jalur_ids[-1]:
            warna, ikon = "red", "flag"
        elif sid in jalur_ids:
            warna, ikon = "orange", "train"
        else:
            warna, ikon = "blue", "info-sign"

        # Susun konten HTML pop-up (Info Organik UMKM + Discovery Pin)
        umkm_list = umkm_per_stasiun.get(nama, [])
        umkm_html = "".join(
            f"<li><b>{u['nama']}</b>: {u['deskripsi']}</li>" for u in umkm_list
        ) or "<li>Belum ada data UMKM</li>"

        pin_list = pin_per_stasiun.get(nama, [])
        pin_html = "".join(
            f"<li>⭐ <b>{p['nama']}</b> (+{p['poin_reward']} Poin)</li>" for p in pin_list
        ) or "<li>Tidak ada Discovery Pin</li>"

        popup_html = f"""
        <div style="width:240px; font-family:sans-serif; font-size:12px;">
            <h4 style="margin:0 0 4px 0; color:#0B3D91;">🚆 {nama}</h4>
            <b>Moda:</b> {moda_str}<br><hr style="margin:6px 0;">
            <b>🍜 Info UMKM Sekitar:</b>
            <ul style="margin:2px 0 6px 14px; padding:0;">{umkm_html}</ul>
            <b>📍 Discovery Pin Terdekat:</b>
            <ul style="margin:2px 0 0 14px; padding:0;">{pin_html}</ul>
        </div>
        """

        folium.Marker(
            location=[s["latitude"], s["longitude"]],
            popup=folium.Popup(popup_html, max_width=270),
            tooltip=f"{nama} ({moda_str})",
            icon=folium.Icon(color=warna, icon=ikon)
        ).add_to(peta)

    # returned_objects=[] mencegah halaman reload terus-menerus saat peta digeser
    st_folium(peta, use_container_width=True, height=450, returned_objects=[])

    # 4. Fitur Check-In Discovery Pins (Bonus Poin + Anti Klaim Ganda)
    st.divider()
    st.markdown("#### 📍 Discovery Pins — Check-In & Dapatkan Poin")
    st.caption("Kunjungi titik ruang publik di sekitar stasiun dan lakukan check-in untuk bonus poin.")

    if "checked_in_pins" not in st.session_state:
        st.session_state.checked_in_pins = set()

    pins = data.get("discovery_pins", [])
    col_kiri, col_kanan = st.columns(2)

    for idx, pin in enumerate(pins):
        kolom = col_kiri if idx % 2 == 0 else col_kanan
        sudah_checkin = pin["id"] in st.session_state.checked_in_pins

        with kolom:
            with st.container(border=True):
                st.markdown(f"**📌 {pin['nama']}**")
                st.caption(f"🚆 Dekat Stasiun {pin['nama_stasiun']} • ⭐ +{pin['poin_reward']} Poin")
                st.write(pin["deskripsi"])

                if sudah_checkin:
                    st.button(
                        "✅ Sudah Check-In",
                        key=f"pin_{pin['id']}",
                        disabled=True,
                        use_container_width=True
                    )
                else:
                    if st.button(
                        f"Check-In (+{pin['poin_reward']} Poin)",
                        key=f"pin_{pin['id']}",
                        type="primary",
                        use_container_width=True
                    ):
                        user.tambah_poin(pin["poin_reward"])
                        simpan_akun(user)
                        st.session_state.checked_in_pins.add(pin["id"])
                        st.session_state.map_notif = (
                            f"Check-in di {pin['nama']} berhasil! +{pin['poin_reward']} Poin ditambahkan."
                        )
                        st.rerun()