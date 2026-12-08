import streamlit as st
from streamlit_option_menu import option_menu
from core.database import muat_akun
from core.gamification import info_progres_level
from ui.gamify_view import render_task_event, render_redeem
from ui.wallet_view import render_wallet

try:
    from ui.map_view import render_map
    MAP_AVAILABLE = True
except ImportError:
    MAP_AVAILABLE = False

st.set_page_config(
    page_title="KomuterPlay — Smart Transit & Rewards",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _html(markup: str) -> None:
    bersih = "\n".join(baris.strip() for baris in markup.splitlines() if baris.strip())
    st.markdown(bersih, unsafe_allow_html=True)


# Muat ikon & font terpisah dari blok <style>
st.markdown('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">', unsafe_allow_html=True)
st.markdown('<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">', unsafe_allow_html=True)

# CSS Global Formal Frutiger Aero (Merah, Putih, Abu-abu, Biru)
_html("""
<style>
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
#MainMenu, footer { visibility: hidden; }
.stApp {
    background:
        radial-gradient(circle at 12% 8%, rgba(29, 111, 217, 0.13) 0%, transparent 38%),
        radial-gradient(circle at 88% 15%, rgba(200, 30, 43, 0.08) 0%, transparent 34%),
        linear-gradient(180deg, #EBF2FA 0%, #F5F8FC 45%, #EEF2F6 100%);
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #0F172A;
}
.block-container { max-width: 1080px; padding-top: 1.2rem; padding-bottom: 2.5rem; }
.kp-header {
    display: flex; justify-content: space-between; align-items: center; gap: 16px;
    padding: 18px 24px; border-radius: 20px; margin-bottom: 12px;
    background: linear-gradient(180deg, rgba(255,255,255,0.94) 0%, rgba(241,245,251,0.86) 100%);
    backdrop-filter: blur(14px); border: 1px solid rgba(203, 213, 225, 0.9);
    box-shadow: 0 10px 28px rgba(11, 61, 145, 0.08), inset 0 1px 0 rgba(255,255,255,1);
}
.kp-brand-title {
    font-family: 'Outfit', sans-serif; font-size: 26px; font-weight: 800;
    letter-spacing: -0.5px; color: #0B3D91; margin: 0; line-height: 1.1;
}
.kp-brand-title span { color: #C81E2B; }
.kp-brand-sub { font-size: 12.5px; color: #475569; margin-top: 4px; }
.kp-status-pill {
    display: flex; align-items: center; gap: 12px; padding: 8px 14px; border-radius: 14px;
    background: linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%);
    border: 1px solid #CBD5E1;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05), inset 0 1px 0 #FFFFFF;
}
.kp-avatar {
    width: 38px; height: 38px; border-radius: 11px; color: white;
    background: linear-gradient(180deg, #2B7DE9 0%, #0B3D91 100%);
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 14px;
    box-shadow: inset 0 1px 1px rgba(255,255,255,0.55), 0 3px 8px rgba(11,61,145,0.28);
}
.tix-loc-bar {
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
    background: rgba(255,255,255,0.88); border: 1px solid #DCE5F0; border-radius: 12px;
    padding: 8px 16px; font-size: 13px; color: #334155; margin: 6px 0 14px 0;
    box-shadow: 0 2px 8px rgba(15,23,42,0.03);
}
.aero-hero {
    position: relative; overflow: hidden; border-radius: 22px; padding: 26px 28px;
    color: white; margin-bottom: 16px;
    background: linear-gradient(135deg, #092C6B 0%, #1256B8 58%, #B91C26 100%);
    box-shadow: 0 14px 32px rgba(11, 61, 145, 0.22), inset 0 1px 1px rgba(255,255,255,0.45);
}
.aero-hero::before {
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 48%;
    background: linear-gradient(180deg, rgba(255,255,255,0.26) 0%, rgba(255,255,255,0.03) 100%);
    pointer-events: none;
}
.aero-hero h2 {
    font-family: 'Outfit', sans-serif; color: white !important;
    font-size: 26px; font-weight: 800; margin: 8px 0 6px 0;
}
.aero-hero p { color: #E2EEFF; font-size: 14px; margin: 0; max-width: 650px; }
.aero-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(255,255,255,0.18); border: 1px solid rgba(255,255,255,0.35);
    padding: 4px 12px; border-radius: 999px; font-size: 11px; font-weight: 700;
    letter-spacing: 0.6px; text-transform: uppercase;
}
.tix-vip-strip {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 12px;
}
.aero-stat-card {
    background: linear-gradient(180deg, rgba(255,255,255,0.95) 0%, rgba(241,245,249,0.86) 100%);
    backdrop-filter: blur(10px); border: 1px solid #CBD5E1; border-radius: 16px; padding: 14px 18px;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.05), inset 0 1px 0 #FFFFFF;
}
.aero-stat-label {
    font-size: 12px; font-weight: 600; color: #64748B;
    text-transform: uppercase; letter-spacing: 0.4px;
}
.aero-stat-val {
    font-family: 'Outfit', sans-serif; font-size: 24px; font-weight: 800; margin-top: 2px;
}
.compact-bar {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
    background: linear-gradient(180deg, rgba(255,255,255,0.94) 0%, rgba(238,243,250,0.88) 100%);
    border: 1px solid #CBD5E1; border-radius: 14px; padding: 10px 16px;
    margin-bottom: 16px; font-size: 13px;
    box-shadow: 0 4px 12px rgba(11,61,145,0.05), inset 0 1px 0 #FFFFFF;
}
.section-kicker {
    font-size: 11px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 1px; color: #C81E2B; margin-bottom: 2px;
}
.section-title {
    font-family: 'Outfit', sans-serif; font-size: 22px; font-weight: 800;
    color: #0B3D91; margin: 0 0 10px 0;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(255,255,255,0.92) 0%, rgba(248,250,252,0.84) 100%) !important;
    backdrop-filter: blur(10px); border: 1px solid #CBD5E1 !important; border-radius: 16px !important;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05), inset 0 1px 0 rgba(255,255,255,0.95) !important;
}
.stButton > button {
    border-radius: 11px !important; font-weight: 700 !important; font-size: 14px !important;
    transition: all 0.2s ease !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.5), 0 3px 8px rgba(15,23,42,0.08) !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(180deg, #E0313F 0%, #B81724 100%) !important;
    border: 1px solid #991B1B !important; color: white !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(180deg, #EF4444 0%, #C81E2B 100%) !important;
    transform: translateY(-1px);
    box-shadow: inset 0 1px 1px rgba(255,255,255,0.6), 0 6px 14px rgba(200,30,43,0.28) !important;
}
.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"] {
    background: linear-gradient(180deg, #FFFFFF 0%, #E2E8F0 100%) !important;
    border: 1px solid #CBD5E1 !important; color: #0B3D91 !important;
}
.stButton > button[kind="secondary"]:hover,
.stButton > button[data-testid="stBaseButton-secondary"]:hover {
    border-color: #0B3D91 !important; transform: translateY(-1px);
}
div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #0B3D91 0%, #2563EB 60%, #C81E2B 100%) !important;
}
.kp-footer {
    margin-top: 32px; padding: 18px 22px; border-radius: 16px;
    background: linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%);
    border: 1px solid #CBD5E1; display: flex; justify-content: space-between;
    align-items: center; flex-wrap: wrap; gap: 10px; font-size: 12px; color: #64748B;
}
@media (max-width: 768px) {
    .kp-header { flex-direction: column; align-items: flex-start; padding: 14px 16px; }
    .tix-vip-strip { grid-template-columns: 1fr; }
    .aero-hero { padding: 18px; }
    .aero-hero h2 { font-size: 20px; }
}
</style>
""")

# State Akun & Navigasi
if "user" not in st.session_state:
    st.session_state.user = muat_akun("U01", "Budi Komuter")
user = st.session_state.user

DAFTAR_MENU = ["Beranda", "Peta Interaktif", "Task & Event", "E-Money & Tiket", "Redeem Point"]
if "menu_nav" not in st.session_state:
    st.session_state.menu_nav = DAFTAR_MENU[0]
if "nav_version" not in st.session_state:
    st.session_state.nav_version = 0


def pindah_menu(tujuan: str) -> None:
    st.session_state.menu_nav = tujuan
    st.session_state.nav_version += 1


# Top Brand Header
inisial = "".join(kata[0] for kata in user.nama.split()[:2]).upper()
_html(f"""
<div class="kp-header">
  <div>
    <div class="kp-brand-title"><i class="fa-solid fa-train-subway"></i> KOMUTER<span>PLAY</span></div>
    <div class="kp-brand-sub">Integrasi Transportasi Publik Jakarta &amp; Sistem Gamifikasi Komuter</div>
  </div>
  <div class="kp-status-pill">
    <div class="kp-avatar">{inisial}</div>
    <div style="font-size:12.5px; line-height:1.3;">
      <div style="font-weight:700; color:#0F172A;">{user.nama}</div>
      <div style="color:#0B3D91; font-weight:600; font-size:11.5px;">
        <i class="fa-solid fa-medal" style="color:#C81E2B;"></i> {user.get_level()} &bull;
        <i class="fa-solid fa-fire" style="color:#DC2626;"></i> {user.streak} Hari
      </div>
    </div>
  </div>
</div>
""")

# Top Horizontal Navbar
selected_menu = option_menu(
    menu_title=None,
    options=DAFTAR_MENU,
    icons=["house-fill", "map-fill", "trophy-fill", "credit-card-2-front-fill", "gift-fill"],
    default_index=DAFTAR_MENU.index(st.session_state.menu_nav),
    orientation="horizontal",
    key=f"top_nav_{st.session_state.nav_version}",
    styles={
        "container": {
            "padding": "6px",
            "background": "linear-gradient(180deg, #FFFFFF 0%, #E8EFF8 100%)",
            "border-radius": "16px",
            "border": "1px solid #CBD5E1",
            "box-shadow": "0 4px 14px rgba(11, 61, 145, 0.06)",
            "margin-bottom": "10px",
        },
        "icon": {"font-size": "15px"},
        "nav-link": {
            "font-size": "13.5px",
            "font-weight": "600",
            "text-align": "center",
            "border-radius": "11px",
            "color": "#334155",
            "padding": "9px 10px",
        },
        "nav-link-selected": {
            "background": "linear-gradient(180deg, #1E6FD9 0%, #0B3D91 100%)",
            "color": "white",
            "font-weight": "700",
            "box-shadow": "inset 0 1px 1px rgba(255,255,255,0.45), 0 4px 10px rgba(11,61,145,0.28)",
        },
    },
)

if selected_menu != st.session_state.menu_nav:
    st.session_state.menu_nav = selected_menu
    st.rerun()

menu = st.session_state.menu_nav
progress_val, progress_text = info_progres_level(user.get_poin())

# Corridor & Status Bar
if menu == "Beranda":
    _html("""
    <div class="tix-loc-bar">
      <div><i class="fa-solid fa-location-dot" style="color:#C81E2B; margin-right:6px;"></i> <b>Koridor Aktif:</b> Sudirman &ndash; Thamrin &ndash; Blok M (MRT &bull; KRL &bull; Transjakarta)</div>
      <span style="color:#0B3D91; font-weight:700; font-size:12px;"><i class="fa-solid fa-circle-check"></i> SQLite Sync Aktif</span>
    </div>
    """)
    _html(f"""
    <div class="aero-hero">
      <div class="aero-chip"><i class="fa-solid fa-sparkles"></i> Smart Mobility Rewards</div>
      <h2>Halo, {user.nama}! Siap Berangkat Hari Ini?</h2>
      <p>Rencanakan rute antarmoda tercepat, bayar satu klik dengan KomuterPay &amp; KMT, dan kumpulkan poin untuk ditukar hadiah menarik.</p>
    </div>
    """)
    _html(f"""
    <div class="tix-vip-strip">
      <div class="aero-stat-card">
        <div class="aero-stat-label"><i class="fa-solid fa-wallet" style="color:#0B3D91;"></i> Saldo KomuterPay</div>
        <div class="aero-stat-val" style="color:#0B3D91;">Rp {user.dompet.get_saldo():,}</div>
      </div>
      <div class="aero-stat-card">
        <div class="aero-stat-label"><i class="fa-solid fa-coins" style="color:#C81E2B;"></i> Komuter VIP Points</div>
        <div class="aero-stat-val" style="color:#C81E2B;">{user.get_poin()} Poin</div>
      </div>
      <div class="aero-stat-card">
        <div class="aero-stat-label"><i class="fa-solid fa-fire" style="color:#0B3D91;"></i> Daily Streak</div>
        <div class="aero-stat-val" style="color:#1E293B;">{user.streak} Hari</div>
      </div>
    </div>
    """)
    st.progress(progress_val, text=progress_text)
else:
    _html(f"""
    <div class="compact-bar">
      <div><i class="fa-solid fa-location-dot" style="color:#C81E2B;"></i> <b>Jakarta Transit Hub</b></div>
      <div style="display:flex; gap:18px; flex-wrap:wrap; font-weight:700;">
        <span style="color:#0B3D91;"><i class="fa-solid fa-wallet"></i> Rp {user.dompet.get_saldo():,}</span>
        <span style="color:#C81E2B;"><i class="fa-solid fa-coins"></i> {user.get_poin()} Poin</span>
        <span style="color:#334155;"><i class="fa-solid fa-fire" style="color:#DC2626;"></i> {user.streak} Hari</span>
      </div>
    </div>
    """)

# Konten Halaman
if menu == "Beranda":
    _html('<div class="section-kicker">Akses Cepat Layanan</div><div class="section-title">Mau ke Mana Hari Ini?</div>')
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("#### <i class='fa-solid fa-map-location-dot' style='color:#0B3D91;'></i> Peta & Rute Antarmoda", unsafe_allow_html=True)
            st.write("Cari jalur Dijkstra tercepat antar stasiun MRT/KRL/Transjakarta, info UMKM sekitar, dan check-in Discovery Pins.")
            st.button("Buka Peta Interaktif", type="primary", use_container_width=True, on_click=pindah_menu, args=("Peta Interaktif",))
        with st.container(border=True):
            st.markdown("#### <i class='fa-solid fa-bullseye' style='color:#C81E2B;'></i> Misi Harian & Event", unsafe_allow_html=True)
            st.write("Jaga daily streak dan selesaikan misi perjalanan harian untuk naik ke level Komuter Andalan & Sultan.")
            st.button("Lihat Task & Event", use_container_width=True, on_click=pindah_menu, args=("Task & Event",))
    with c2:
        with st.container(border=True):
            st.markdown("#### <i class='fa-solid fa-ticket' style='color:#0B3D91;'></i> Dompet, KMT & Tiket QR", unsafe_allow_html=True)
            st.write("Isi saldo KomuterPay, beli tiket QR sekali klik ala GoTransit, hubungkan kartu KMT, dan pesan Ojol penghubung.")
            st.button("Buka E-Money & Tiket", type="primary", use_container_width=True, on_click=pindah_menu, args=("E-Money & Tiket",))
        with st.container(border=True):
            st.markdown("#### <i class='fa-solid fa-gift' style='color:#C81E2B;'></i> Katalog Redeem Point", unsafe_allow_html=True)
            st.write("Tukarkan poin perjalananmu dengan potongan tiket transum, voucher kopi stasiun, atau cashback saldo E-Money.")
            st.button("Buka Redeem Point", use_container_width=True, on_click=pindah_menu, args=("Redeem Point",))

elif menu == "Peta Interaktif":
    if MAP_AVAILABLE:
        render_map(user)
    else:
        st.info("Modul ui/map_view.py belum tersedia.")
elif menu == "Task & Event":
    render_task_event(user)
elif menu == "E-Money & Tiket":
    render_wallet(user)
elif menu == "Redeem Point":
    render_redeem(user)

# Footer
_html("""
<div class="kp-footer">
  <div><b style="color:#0B3D91;">KOMUTER<span style="color:#C81E2B;">PLAY</span></b> &bull; Proyek Kelompok DDP 1 Fasilkom UI (2026)</div>
  <div><i class="fa-solid fa-shield-halved" style="color:#0B3D91;"></i> Powered by Python, Streamlit, Folium &amp; SQLite</div>
</div>
""")