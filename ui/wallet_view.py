import os
import sys
import streamlit as st
from streamlit_option_menu import option_menu

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.models import AkunKomuter
from core.database import muat_akun
from core.payment_kmt import (
    proses_topup_emoney,
    checkout_tiket_terpadu,
    tautkan_kartu_kmt,
    proses_topup_kmt,
    simulasi_tap_kmt,
    pesan_ojol_penghubung,
)


def _inject_custom_css() -> None:
    """Menyuntikkan styling modern (kartu gradasi, boarding pass, dan tombol membulat)."""
    st.markdown("""
    <style>
    .wallet-card {
        border-radius: 16px;
        padding: 20px;
        color: white;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
        margin-bottom: 12px;
        font-family: 'Segoe UI', sans-serif;
    }
    .emoney-card {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
    }
    .kmt-card {
        background: linear-gradient(135deg, #b91c1c 0%, #ef4444 60%, #f97316 100%);
    }
    .card-label {
        font-size: 12px;
        letter-spacing: 1px;
        text-transform: uppercase;
        opacity: 0.85;
    }
    .card-balance {
        font-size: 28px;
        font-weight: 700;
        margin: 6px 0;
    }
    .card-sub {
        font-size: 13px;
        opacity: 0.9;
    }
    .poin-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        margin-top: 8px;
    }
    .boarding-pass {
        border: 2px dashed #cbd5e1;
        border-radius: 14px;
        padding: 16px;
        background-color: #f8fafc;
        color: #0f172a;
        margin-top: 12px;
    }
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)


def render_wallet(user: AkunKomuter) -> None:
    """Fungsi UI siap panggil oleh Anggota 3 di app.py."""
    _inject_custom_css()

    # Tampilkan notifikasi transaksi terakhir jika ada
    if "wallet_notif" in st.session_state and st.session_state.wallet_notif:
        status, pesan = st.session_state.wallet_notif
        st.success(pesan) if status else st.error(pesan)
        st.session_state.wallet_notif = None

    # --- HEADER KARTU VIRTUAL (E-MONEY & KMT) ---
    col_emoney, col_kmt = st.columns(2)
    with col_emoney:
        st.markdown(f"""
        <div class="wallet-card emoney-card">
            <div class="card-label">KomuterPay • E-Money</div>
            <div class="card-balance">Rp{user.dompet.get_saldo():,}</div>
            <div class="card-sub">Pemilik: {user.nama}</div>
            <div class="poin-pill">⭐ {user.get_poin()} Poin • {user.get_level()}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_kmt:
        if user.kmt:
            saldo_kmt_str = f"Rp{user.kmt.get_saldo():,}"
            nomor_kmt_str = f"No. Kartu: {user.kmt.nomor_kartu}"
            badge_kmt = "🚆 Terhubung • Auto-Sync Poin"
        else:
            saldo_kmt_str = "Belum Terhubung"
            nomor_kmt_str = "Tautkan kartu fisik KMT Anda"
            badge_kmt = "⚠️ Belum Aktif"

        st.markdown(f"""
        <div class="wallet-card kmt-card">
            <div class="card-label">Kartu Multi Trip (KMT)</div>
            <div class="card-balance">{saldo_kmt_str}</div>
            <div class="card-sub">{nomor_kmt_str}</div>
            <div class="poin-pill">{badge_kmt}</div>
        </div>
        """, unsafe_allow_html=True)

    # --- NAVIGASI MODERN BERIKON (streamlit-option-menu) ---
    selected = option_menu(
        menu_title=None,
        options=["E-Money & QR", "Kartu KMT", "Ojol Penghubung"],
        icons=["qr-code-scan", "credit-card-2-front", "bicycle"],
        orientation="horizontal",
        styles={
            "container": {"padding": "4px", "background-color": "#f1f5f9", "border-radius": "12px"},
            "icon": {"font-size": "16px"},
            "nav-link": {"font-size": "14px", "text-align": "center", "border-radius": "8px", "color": "#334155"},
            "nav-link-selected": {"background-color": "#0f2027", "color": "white", "font-weight": "600"},
        },
    )

    # --- MENU 1: E-MONEY & TIKET QR TERPADU ---
    if selected == "E-Money & QR":
        with st.container(border=True):
            st.markdown("#### 💰 Isi Saldo Cepat (Quick Top-Up)")
            q1, q2, q3 = st.columns(3)
            for col, nom in zip([q1, q2, q3], [20000, 50000, 100000]):
                if col.button(f"+ Rp{nom:,}", use_container_width=True):
                    ok, msg = proses_topup_emoney(user, nom)
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()

            with st.expander("Atau masukkan nominal lain"):
                nominal = st.number_input("Nominal Top-Up (Rp)", min_value=10000, step=10000, value=25000)
                if st.button("Proses Top-Up", type="primary", use_container_width=True):
                    ok, msg = proses_topup_emoney(user, int(nominal))
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()

        with st.container(border=True):
            st.markdown("#### 🎫 Single Checkout Tiket Terpadu")
            pilihan_rute = {
                "Blok M → Sudirman (Ojol + MRT) • Rp14.500": {
                    "asal": "Blok M", "tujuan": "Sudirman",
                    "rute": {"moda": ["Ojol", "MRT"], "total_tarif": 14500, "estimasi_menit": 25, "poin_reward": 60}
                },
                "Manggarai → Dukuh Atas (KRL + Transjakarta) • Rp7.500": {
                    "asal": "Manggarai", "tujuan": "Dukuh Atas",
                    "rute": {"moda": ["KRL", "Transjakarta"], "total_tarif": 7500, "estimasi_menit": 20, "poin_reward": 50}
                },
            }
            rute_dipilih = st.selectbox("Pilih Paket Perjalanan", list(pilihan_rute.keys()))
            if st.button("Bayar & Cetak Tiket QR", type="primary", use_container_width=True):
                data = pilihan_rute[rute_dipilih]
                hasil = checkout_tiket_terpadu(user, data["asal"], data["tujuan"], data["rute"], metode="EMONEY")
                if hasil["sukses"]:
                    st.session_state.tiket_aktif = hasil
                    st.session_state.wallet_notif = (True, hasil["pesan"])
                    st.rerun()
                else:
                    st.error(hasil["pesan"])

        # Tampilan Tiket QR bergaya Boarding Pass
        if "tiket_aktif" in st.session_state and st.session_state.tiket_aktif:
            t_data = st.session_state.tiket_aktif
            tiket = t_data["tiket"]
            st.markdown(f"""
            <div class="boarding-pass">
                <b>🎫 E-TICKET KOMUTERPLAY</b> &nbsp;|&nbsp; <span style="color:#16a34a;"><b>● {tiket.status}</b></span><br>
                <small>ID: {tiket.id_tiket} • {tiket.waktu_pesan}</small><br><br>
                <b>{tiket.asal} ➔ {tiket.tujuan}</b><br>
                Moda: {' → '.join(tiket.daftar_moda)} | Tarif: <b>Rp{tiket.total_tarif:,}</b>
            </div>
            """, unsafe_allow_html=True)
            c_left, c_mid, c_right = st.columns([1, 1.2, 1])
            with c_mid:
                st.image(t_data["qr_bytes"], caption="Pindai di Gate Stasiun / Halte", use_container_width=True)

    # --- MENU 2: INTEGRASI & SIMULASI TAP KMT ---
    elif selected == "Kartu KMT":
        with st.container(border=True):
            if user.kmt is None:
                st.markdown("#### 🔗 Tautkan Kartu Multi Trip (KMT)")
                st.caption("Hubungkan nomor kartu fisik KMT Anda agar setiap tap KRL otomatis menambah poin KomuterPlay.")
                no_kmt = st.text_input("Nomor Kartu KMT (min. 8 digit)", placeholder="Contoh: 1004567890")
                if st.button("Tautkan Kartu Sekarang", type="primary", use_container_width=True):
                    ok, msg = tautkan_kartu_kmt(user, no_kmt)
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()
            else:
                st.markdown("#### 🚆 Simulasi Tap-In / Tap-Out KMT")
                c1, c2 = st.columns(2)
                asal_kmt = c1.selectbox("Stasiun Asal", ["Manggarai", "Sudirman", "Dukuh Atas", "Depok Baru"])
                tujuan_kmt = c2.selectbox("Stasiun Tujuan", ["Sudirman", "Manggarai", "Tanah Abang", "Jakarta Kota"])
                if st.button("Simulasi Tap KMT (Rp4.000 • +35 Poin)", type="primary", use_container_width=True):
                    res = simulasi_tap_kmt(user, asal_kmt, tujuan_kmt, tarif=4000, poin_reward=35)
                    st.session_state.wallet_notif = (res["sukses"], res["pesan"])
                    st.rerun()

                st.divider()
                st.markdown("#### ➕ Isi Saldo KMT")
                topup_kmt_val = st.number_input("Nominal Top-Up KMT (Rp)", min_value=10000, step=10000, value=20000)
                if st.button("Top-Up KMT", use_container_width=True):
                    ok, msg = proses_topup_kmt(user, int(topup_kmt_val))
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()

    # --- MENU 3: OJOL PENGHUBUNG ---
    elif selected == "Ojol Penghubung":
        with st.container(border=True):
            st.markdown("#### 🏍️ Pesan Ojol Penghubung (First-Mile / Last-Mile)")
            jenis = st.radio("Jenis Layanan", ["First-Mile (Ke Stasiun)", "Last-Mile (Dari Stasiun)"], horizontal=True)
            c1, c2 = st.columns(2)
            jemput = c1.text_input("Titik Jemput", value="Kos / Rumah")
            tujuan = c2.text_input("Titik Tujuan", value="Stasiun Sudirman")
            jarak = st.slider("Estimasi Jarak (km)", min_value=1.0, max_value=10.0, value=3.0, step=0.5)
            estimasi_tarif = max(8000, int(jarak * 3000))

            st.info(f"Estimasi Tarif: **Rp{estimasi_tarif:,}** (Dibayar otomatis via KomuterPay E-Money • +25 Poin)")
            if st.button("Pesan Driver Sekarang", type="primary", use_container_width=True):
                res = pesan_ojol_penghubung(user, jenis, jemput, tujuan, jarak)
                st.session_state.wallet_notif = (res["sukses"], res["pesan"])
                st.rerun()


if __name__ == "__main__":
    st.set_page_config(page_title="KomuterPlay Wallet", page_icon="💳", layout="centered")
    if "user" not in st.session_state:
        st.session_state.user = muat_akun("U01", "Budi Komuter")
    render_wallet(st.session_state.user)