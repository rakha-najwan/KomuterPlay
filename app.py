import streamlit as st
from core.database import muat_akun
from core.gamification import info_progres_level
from ui.gamify_view import render_task_event, render_redeem
from ui.wallet_view import render_wallet

# Pengaman otomatis untuk fitur Peta Interaktif Anggota 2
try:
    from ui.map_view import render_map
    MAP_AVAILABLE = True
except ImportError:
    MAP_AVAILABLE = False

# 1. Pengaturan halaman
st.set_page_config(
    page_title="KomuterPlay - Transportasi & Poin",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. CSS Kustom: Modern, kontras tinggi, ramah anak hingga lansia
st.markdown("""
    <style>
    .block-container {
        max-width: 980px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    html, body, [class*="css"] {
        font-size: 16px;
        color: #1A2530;
    }

    .hero-banner {
        background: linear-gradient(135deg, #0B3D91 0%, #0066B3 100%);
        color: white;
        padding: 1.5rem 1.8rem;
        border-radius: 16px;
        border-bottom: 5px solid #F26522;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(11, 61, 145, 0.12);
    }
    .hero-banner h1 {
        color: white !important;
        margin: 0;
        font-size: 1.9rem;
        font-weight: 700;
    }
    .hero-banner p {
        color: #E3F0FF;
        margin: 0.35rem 0 0 0;
        font-size: 1.05rem;
    }

    .info-card {
        background-color: #FFFFFF;
        border: 1px solid #DCE5F0;
        border-radius: 14px;
        padding: 1.1rem 1.3rem;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
        margin-bottom: 0.8rem;
    }
    .info-label {
        font-size: 0.92rem;
        color: #52657A;
        font-weight: 600;
        margin-bottom: 0.25rem;
    }
    .info-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0B3D91;
    }
    .info-value-orange {
        font-size: 1.6rem;
        font-weight: 700;
        color: #D9531E;
    }

    .level-badge {
        display: inline-block;
        background-color: #FFF0E6;
        color: #C84B11;
        border: 1px solid #F8C4A8;
        padding: 0.3rem 0.8rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.9rem;
    }

    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #DCE5F0;
    }
    section[data-testid="stSidebar"] .stRadio label {
        font-size: 1.05rem !important;
        padding: 0.45rem 0.3rem;
        font-weight: 500;
    }

    .stButton > button {
        border-radius: 10px;
        padding: 0.6rem 1.1rem;
        font-weight: 600;
        font-size: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Muat data akun asli dari SQLite (core/database.py)
if "user" not in st.session_state:
    st.session_state.user = muat_akun("U01", "Budi Komuter")
user = st.session_state.user

# Daftar menu utama
DAFTAR_MENU = [
    "🏠 Beranda",
    "🗺️ Peta Interaktif",
    "🎯 Task & Event",
    "💳 E-Money & Tiket",
    "🎁 Redeem Point"
]

if "menu_nav" not in st.session_state:
    st.session_state.menu_nav = DAFTAR_MENU[0]

def pindah_menu(tujuan):
    st.session_state.menu_nav = tujuan

# 4. Sidebar Navigasi
with st.sidebar:
    st.markdown("### 🚆 KomuterPlay")
    st.caption("Aplikasi Transportasi Publik & Poin Harian")
    st.divider()

    menu = st.radio(
        "Pilih Halaman:",
        DAFTAR_MENU,
        key="menu_nav"
    )

    st.divider()
    st.markdown(f"**Akun Aktif:** {user.nama}")
    st.markdown(f"<span class='level-badge'>⭐ {user.get_level()}</span>", unsafe_allow_html=True)
    st.caption(f"🔥 Streak Harian: {user.streak} hari berturut-turut")

# 5. Header Utama
st.markdown(f"""
    <div class="hero-banner">
        <h1>🚆 KomuterPlay</h1>
        <p>Halo, <b>{user.nama}</b>! Perjalanan nyaman dengan transportasi umum, makin untung dengan poin.</p>
    </div>
""", unsafe_allow_html=True)

# 6. Ringkasan Saldo, Poin, dan Streak (Data asli dari AkunKomuter)
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
        <div class="info-card">
            <div class="info-label">💳 Saldo E-Money</div>
            <div class="info-value">Rp {user.dompet.get_saldo():,}</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="info-card">
            <div class="info-label">⭐ Total Poin Kamu</div>
            <div class="info-value-orange">{user.get_poin()} Poin</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="info-card">
            <div class="info-label">🔥 Streak Harian</div>
            <div class="info-value">{user.streak} Hari</div>
        </div>
    """, unsafe_allow_html=True)

# Progress bar menuju level berikutnya
progress_val, progress_text = info_progres_level(user.get_poin())
st.progress(progress_val, text=progress_text)

st.divider()

# 7. Konten Tiap Halaman
if menu == "🏠 Beranda":
    st.subheader("Akses Cepat")
    st.write("Pilih layanan yang ingin kamu gunakan hari ini:")

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("#### 🗺️ Cari Rute & Stasiun")
            st.write("Lihat peta interaktif MRT, LRT, KRL, dan TransJakarta di sekitarmu.")
            st.button("Buka Peta Interaktif", use_container_width=True, on_click=pindah_menu, args=("🗺️ Peta Interaktif",))

        with st.container(border=True):
            st.markdown("#### 🎯 Misi Harian & Event")
            st.write("Selesaikan perjalanan harian untuk mengumpulkan poin tambahan.")
            st.button("Lihat Task & Event", use_container_width=True, on_click=pindah_menu, args=("🎯 Task & Event",))

    with c2:
        with st.container(border=True):
            st.markdown("#### 💳 Dompet & Tiket")
            st.write("Cek saldo e-money, isi saldo, dan beli tiket transportasi terpadu.")
            st.button("Buka E-Money & Tiket", use_container_width=True, on_click=pindah_menu, args=("💳 E-Money & Tiket",))

        with st.container(border=True):
            st.markdown("#### 🎁 Tukar Poin")
            st.write("Tukarkan poin perjalananmu dengan voucher makanan, minuman, atau tiket.")
            st.button("Buka Redeem Point", use_container_width=True, on_click=pindah_menu, args=("🎁 Redeem Point",))

elif menu == "🗺️ Peta Interaktif":
    if MAP_AVAILABLE:
        render_map(user)
    else:
        st.subheader("🗺️ Peta Interaktif Transportasi Publik")
        with st.container(border=True):
            st.info("Mesin rute (`core/transit_engine.py`) sudah masuk! Menunggu Anggota 2 menyelesaikan tampilan `ui/map_view.py` (`render_map(user)`).")

elif menu == "🎯 Task & Event":
    render_task_event(user)

elif menu == "💳 E-Money & Tiket":
    render_wallet(user)

elif menu == "🎁 Redeem Point":
    render_redeem(user)