import os
import sys
import base64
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

def _html(markup: str) -> None:
    bersih = "\n".join(baris.strip() for baris in markup.splitlines() if baris.strip())
    st.markdown(bersih, unsafe_allow_html=True)

def _inject_wallet_css() -> None:
    _html("""
    <style>
    /* Kartu Virtual Frutiger Aero (Kilau Kaca Atas) */
    .aero-card {
        position: relative;
        overflow: hidden;
        border-radius: 18px;
        padding: 20px 22px;
        color: white;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.14), inset 0 1px 1px rgba(255,255,255,0.5);
        margin-bottom: 14px;
    }
    .aero-card::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; height: 48%;
        background: linear-gradient(180deg, rgba(255,255,255,0.28) 0%, rgba(255,255,255,0.03) 100%);
        pointer-events: none;
    }
    .aero-blue-card {
        background: linear-gradient(135deg, #082B66 0%, #1456B8 55%, #2B82E8 100%);
    }
    .aero-red-card {
        background: linear-gradient(135deg, #8A111A 0%, #C81E2B 55%, #E64855 100%);
    }
    .card-kicker {
        font-size: 11px;
        letter-spacing: 1px;
        text-transform: uppercase;
        opacity: 0.9;
        font-weight: 700;
    }
    .card-amount {
        font-family: 'Outfit', sans-serif;
        font-size: 28px;
        font-weight: 800;
        margin: 6px 0 4px 0;
    }
    .card-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.35);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 11.5px;
        font-weight: 600;
        margin-top: 8px;
    }

    /* Tiket QR Split-Tone ala TIX ID */
    .tix-ticket {
        border-radius: 18px;
        overflow: hidden;
        border: 1px solid #CBD5E1;
        box-shadow: 0 10px 26px rgba(11, 61, 145, 0.12);
        margin: 14px 0;
    }
    .tix-ticket-top {
        position: relative;
        background: linear-gradient(135deg, #0A3070 0%, #1559BA 100%);
        color: white;
        padding: 18px 22px;
    }
    .tix-ticket-top::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; height: 46%;
        background: linear-gradient(180deg, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0) 100%);
    }
    .tix-ticket-bottom {
        background: linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%);
        padding: 18px 22px;
        border-top: 2px dashed #94A3B8;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
        color: #0F172A;
    }
    .tix-code-badge {
        display: inline-block;
        background: #FEE2E2;
        color: #B91C1C;
        border: 1px solid #FCA5A5;
        padding: 3px 10px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 13px;
        letter-spacing: 0.5px;
    }
    .tix-qr-box {
        background: white;
        padding: 8px;
        border-radius: 12px;
        border: 1px solid #CBD5E1;
        text-align: center;
        box-shadow: 0 4px 12px rgba(15,23,42,0.08);
    }
    </style>
    """)


def render_wallet(user: AkunKomuter) -> None:
    """Fungsi UI Dompet, Tiket QR, KMT, & Ojol bergaya Formal Frutiger Aero + TIX ID."""
    _inject_wallet_css()

    st.markdown('<div class="section-kicker">Pembayaran &amp; Tiket Terpadu</div><div class="section-title">KomuterPay, Kartu KMT &amp; E-Ticket</div>', unsafe_allow_html=True)

    if st.session_state.get("wallet_notif"):
        status, pesan = st.session_state.wallet_notif
        st.success(pesan) if status else st.error(pesan)
        st.session_state.wallet_notif = None

    # --- KARTU VIRTUAL AERO (BIRU E-MONEY & MERAH KMT) ---
    col_emoney, col_kmt = st.columns(2)
    with col_emoney:
        _html(f"""
        <div class="aero-card aero-blue-card">
          <div class="card-kicker"><i class="fa-solid fa-wallet"></i> KomuterPay &bull; E-Money</div>
          <div class="card-amount">Rp {user.dompet.get_saldo():,}</div>
          <div style="font-size:13px; opacity:0.92;">Pemilik: <b>{user.nama}</b></div>
          <div class="card-pill"><i class="fa-solid fa-star"></i> {user.get_poin()} Poin &bull; {user.get_level()}</div>
        </div>
        """)

    with col_kmt:
        if user.kmt:
            saldo_kmt_str = f"Rp {user.kmt.get_saldo():,}"
            nomor_kmt_str = f"No. Kartu: {user.kmt.nomor_kartu}"
            badge_kmt = "<i class='fa-solid fa-link'></i> Terhubung &bull; Auto-Sync Poin"
        else:
            saldo_kmt_str = "Belum Terhubung"
            nomor_kmt_str = "Tautkan kartu fisik KMT Anda"
            badge_kmt = "<i class='fa-solid fa-triangle-exclamation'></i> Belum Aktif"

        _html(f"""
        <div class="aero-card aero-red-card">
          <div class="card-kicker"><i class="fa-solid fa-credit-card"></i> Kartu Multi Trip (KMT)</div>
          <div class="card-amount">{saldo_kmt_str}</div>
          <div style="font-size:13px; opacity:0.92;">{nomor_kmt_str}</div>
          <div class="card-pill">{badge_kmt}</div>
        </div>
        """)

    # --- SUB-NAVIGASI PILL ALA TIX ID ---
    selected = option_menu(
        menu_title=None,
        options=["E-Money & Tiket QR", "Kartu KMT", "Ojol Penghubung"],
        icons=["qr-code-scan", "credit-card-2-front", "bicycle"],
        orientation="horizontal",
        key="wallet_sub_nav",
        styles={
            "container": {
                "padding": "4px",
                "background-color": "#E2E8F0",
                "border-radius": "12px",
                "margin-bottom": "12px",
            },
            "icon": {"font-size": "15px"},
            "nav-link": {"font-size": "13.5px", "font-weight": "600", "text-align": "center", "border-radius": "9px", "color": "#334155"},
            "nav-link-selected": {
                "background": "linear-gradient(180deg, #E0313F 0%, #B81724 100%)",
                "color": "white",
                "font-weight": "700",
            },
        },
    )

    # --- MENU 1: E-MONEY & TIKET QR TERPADU ---
    if selected == "E-Money & Tiket QR":
        with st.container(border=True):
            st.markdown("#### <i class='fa-solid fa-bolt' style='color:#C81E2B;'></i> Quick Top-Up KomuterPay", unsafe_allow_html=True)
            q1, q2, q3 = st.columns(3)
            for col, nom in zip([q1, q2, q3], [20000, 50000, 100000]):
                if col.button(f"+ Rp {nom:,}", use_container_width=True):
                    ok, msg = proses_topup_emoney(user, nom)
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()

            with st.expander("Masukkan nominal top-up lainnya"):
                nominal = st.number_input("Nominal Top-Up (Rp)", min_value=10000, step=10000, value=25000)
                if st.button("Proses Top-Up", type="primary", use_container_width=True):
                    ok, msg = proses_topup_emoney(user, int(nominal))
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()

        with st.container(border=True):
            st.markdown("#### <i class='fa-solid fa-ticket' style='color:#0B3D91;'></i> Single Checkout Tiket Terpadu", unsafe_allow_html=True)
            pilihan_rute = {
                "Blok M → Sudirman (Ojol + MRT) • Rp14.500 • +60 Poin": {
                    "asal": "Blok M", "tujuan": "Sudirman",
                    "rute": {"moda": ["Ojol", "MRT"], "total_tarif": 14500, "estimasi_menit": 25, "poin_reward": 60}
                },
                "Manggarai → Dukuh Atas (KRL + Transjakarta) • Rp7.500 • +50 Poin": {
                    "asal": "Manggarai", "tujuan": "Dukuh Atas",
                    "rute": {"moda": ["KRL", "Transjakarta"], "total_tarif": 7500, "estimasi_menit": 20, "poin_reward": 50}
                },
            }
            rute_dipilih = st.selectbox("Pilih Paket Perjalanan", list(pilihan_rute.keys()))
            if st.button("Bayar & Cetak E-Ticket QR", type="primary", use_container_width=True):
                data = pilihan_rute[rute_dipilih]
                hasil = checkout_tiket_terpadu(user, data["asal"], data["tujuan"], data["rute"], metode="EMONEY")
                if hasil["sukses"]:
                    st.session_state.tiket_aktif = hasil
                    st.session_state.wallet_notif = (True, hasil["pesan"])
                    st.rerun()
                else:
                    st.error(hasil["pesan"])

        # Tampilan E-Ticket Split-Tone ala TIX ID (QR Tertanam + Download)
        if st.session_state.get("tiket_aktif"):
            t_data = st.session_state.tiket_aktif
            tiket = t_data["tiket"]
            raw_qr = t_data["qr_bytes"]
            qr_bytes = raw_qr.getvalue() if hasattr(raw_qr, "getvalue") else raw_qr
            qr_b64 = base64.b64encode(qr_bytes).decode("utf-8")

            _html(f"""
            <div class="tix-ticket">
              <div class="tix-ticket-top">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                  <div style="font-size:11px; letter-spacing:1px; font-weight:700; opacity:0.9;">KOMUTERPLAY E-TICKET</div>
                  <span style="background:rgba(255,255,255,0.22); padding:3px 10px; border-radius:999px; font-size:11px; font-weight:700;">● {tiket.status}</span>
                </div>
                <div style="font-family:'Outfit',sans-serif; font-size:22px; font-weight:800; margin:8px 0 4px 0;">
                  {tiket.asal} &nbsp;<i class="fa-solid fa-arrow-right-long"></i>&nbsp; {tiket.tujuan}
                </div>
                <div style="font-size:12.5px; opacity:0.9;">
                  Moda: <b>{' → '.join(tiket.daftar_moda)}</b> &bull; Waktu Pesan: {tiket.waktu_pesan}
                </div>
              </div>
              <div class="tix-ticket-bottom">
                <div style="line-height:1.8; font-size:13.5px;">
                  <div>Kode Booking &nbsp; <span class="tix-code-badge">{tiket.id_tiket}</span></div>
                  <div>Total Tarif &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <b style="color:#0B3D91;">Rp {tiket.total_tarif:,}</b></div>
                  <div style="font-size:12px; color:#64748B; margin-top:4px;">Pindai QR di gate stasiun/halte keberangkatan.</div>
                </div>
                <div class="tix-qr-box">
                  <img src="data:image/png;base64,{qr_b64}" width="118" style="display:block; margin:auto;">
                  <div style="font-size:10.5px; font-weight:700; color:#0B3D91; margin-top:4px;">KODE QR GATE</div>
                </div>
              </div>
            </div>
            """)

            st.download_button(
                label="⬇️ Download Tiket QR ke Perangkat (.png)",
                data=qr_bytes,
                file_name=f"KomuterPlay_{tiket.id_tiket}.png",
                mime="image/png",
                use_container_width=True,
            )

    # --- MENU 2: INTEGRASI & SIMULASI TAP KMT ---
    elif selected == "Kartu KMT":
        with st.container(border=True):
            if user.kmt is None:
                st.markdown("#### <i class='fa-solid fa-link' style='color:#C81E2B;'></i> Tautkan Kartu Multi Trip (KMT)", unsafe_allow_html=True)
                st.caption("Hubungkan nomor kartu fisik KMT Anda agar setiap tap KRL otomatis menambah poin KomuterPlay.")
                no_kmt = st.text_input("Nomor Kartu KMT (min. 8 digit)", placeholder="Contoh: 1004567890")
                if st.button("Tautkan Kartu Sekarang", type="primary", use_container_width=True):
                    ok, msg = tautkan_kartu_kmt(user, no_kmt)
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()
            else:
                st.markdown("#### <i class='fa-solid fa-train' style='color:#0B3D91;'></i> Simulasi Tap-In / Tap-Out KMT", unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                asal_kmt = c1.selectbox("Stasiun Asal", ["Manggarai", "Sudirman", "Dukuh Atas", "Depok Baru"])
                tujuan_kmt = c2.selectbox("Stasiun Tujuan", ["Sudirman", "Manggarai", "Tanah Abang", "Jakarta Kota"])
                if st.button("Simulasi Tap KMT (Rp4.000 • +35 Poin)", type="primary", use_container_width=True):
                    res = simulasi_tap_kmt(user, asal_kmt, tujuan_kmt, tarif=4000, poin_reward=35)
                    st.session_state.wallet_notif = (res["sukses"], res["pesan"])
                    st.rerun()

                st.divider()
                st.markdown("#### <i class='fa-solid fa-circle-plus' style='color:#C81E2B;'></i> Isi Saldo KMT", unsafe_allow_html=True)
                topup_kmt_val = st.number_input("Nominal Top-Up KMT (Rp)", min_value=10000, step=10000, value=20000)
                if st.button("Top-Up KMT", use_container_width=True):
                    ok, msg = proses_topup_kmt(user, int(topup_kmt_val))
                    st.session_state.wallet_notif = (ok, msg)
                    st.rerun()

    # --- MENU 3: OJOL PENGHUBUNG ---
    elif selected == "Ojol Penghubung":
        with st.container(border=True):
            st.markdown("#### <i class='fa-solid fa-motorcycle' style='color:#0B3D91;'></i> Pesan Ojol Penghubung (First-Mile / Last-Mile)", unsafe_allow_html=True)
            jenis = st.radio("Jenis Layanan", ["First-Mile (Ke Stasiun)", "Last-Mile (Dari Stasiun)"], horizontal=True)
            c1, c2 = st.columns(2)
            jemput = c1.text_input("Titik Jemput", value="Kos / Rumah")
            tujuan = c2.text_input("Titik Tujuan", value="Stasiun Sudirman")
            jarak = st.slider("Estimasi Jarak (km)", min_value=1.0, max_value=10.0, value=3.0, step=0.5)
            estimasi_tarif = max(8000, int(jarak * 3000))

            st.info(f"Estimasi Tarif: **Rp {estimasi_tarif:,}** (Dibayar via KomuterPay E-Money • +25 Poin)")
            if st.button("Pesan Driver Sekarang", type="primary", use_container_width=True):
                res = pesan_ojol_penghubung(user, jenis, jemput, tujuan, jarak)
                st.session_state.wallet_notif = (res["sukses"], res["pesan"])
                st.rerun()


if __name__ == "__main__":
    st.set_page_config(page_title="KomuterPlay Wallet", page_icon="💳", layout="centered")
    if "user" not in st.session_state:
        st.session_state.user = muat_akun("U01", "Budi Komuter")
    render_wallet(st.session_state.user)