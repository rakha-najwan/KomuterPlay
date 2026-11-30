import streamlit as st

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
    /* Batasi lebar konten agar nyaman dibaca di layar lebar */
    .block-container {
        max-width: 980px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    /* Perbesar teks dasar agar mudah dibaca semua usia */
    html, body, [class*="css"] {
        font-size: 16px;
        color: #1A2530;
    }

    /* Header Banner bergaya transportasi publik */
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

    /* Kartu informasi (Saldo, Poin, Level) */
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

    /* Badge Level */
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

    /* Sidebar lebih rapi dan lega */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #DCE5F0;
    }
    section[data-testid="stSidebar"] .stRadio label {
        font-size: 1.05rem !important;
        padding: 0.45rem 0.3rem;
        font-weight: 500;
    }

    /* Tombol besar, jelas, dan mudah ditekan */
    .stButton > button {
        border-radius: 10px;
        padding: 0.6rem 1.1rem;
        font-weight: 600;
        font-size: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Dummy data sementara (nanti diganti metode dari models.py milik Anggota 1)
dummy_user = {
    "nama": "Budi Komuter",
    "saldo": 50000,
    "poin": 120,
    "target_poin_level": 200,
    "level": "Level 1 • Pejalan Pemula",
    "streak": 3
}

# Daftar menu utama
DAFTAR_MENU = [
    "🏠 Beranda",
    "🗺️ Peta Interaktif",
    "🎯 Task & Event",
    "💳 E-Money & Tiket",
    "🎁 Redeem Point"
]

# State navigasi agar tombol pintasan di Beranda bisa pindah halaman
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
    st.markdown(f"**Akun Aktif:** {dummy_user['nama']}")
    st.markdown(f"<span class='level-badge'>⭐ {dummy_user['level']}</span>", unsafe_allow_html=True)
    st.caption(f"🔥 Streak Harian: {dummy_user['streak']} hari berturut-turut")

# 5. Header Utama (Selalu tampil rapi di atas)
st.markdown(f"""
    <div class="hero-banner">
        <h1>🚆 KomuterPlay</h1>
        <p>Halo, <b>{dummy_user['nama']}</b>! Perjalanan nyaman dengan transportasi umum, makin untung dengan poin.</p>
    </div>
""", unsafe_allow_html=True)

# 6. Ringkasan Saldo, Poin, dan Level (3 Kartu Kontras Tinggi)
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
        <div class="info-card">
            <div class="info-label">💳 Saldo E-Money</div>
            <div class="info-value">Rp {dummy_user['saldo']:,}</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="info-card">
            <div class="info-label">⭐ Total Poin Kamu</div>
            <div class="info-value-orange">{dummy_user['poin']} Poin</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="info-card">
            <div class="info-label">🔥 Streak Harian</div>
            <div class="info-value">{dummy_user['streak']} Hari</div>
        </div>
    """, unsafe_allow_html=True)

# Progress bar menuju level berikutnya
progress_val = min(dummy_user["poin"] / dummy_user["target_poin_level"], 1.0)
st.progress(
    progress_val,
    text=f"Progres Level: {dummy_user['poin']} / {dummy_user['target_poin_level']} poin menuju Level 2"
)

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
    st.subheader("🗺️ Peta Interaktif Transportasi Publik")
    with st.container(border=True):
        st.info("Area integrasi **Anggota 2**: Nanti fungsi `render_map(user)` akan ditampilkan langsung di sini.")
        st.write("Pengguna dapat melihat rute KRL, MRT, LRT, dan TransJakarta dengan penanda stasiun yang jelas.")

elif menu == "🎯 Task & Event":
    st.subheader("🎯 Task & Event Harian")
    with st.container(border=True):
        st.info("Area fitur **Anggota 3 (Gamifikasi)**: Nanti akan dihubungkan ke `ui/gamify_view.py` dan `core/gamification.py`.")
        st.write("Contoh tampilan misi yang akan dibuat:")
        st.checkbox("Naik transportasi umum hari ini (+20 Poin)", disabled=True)
        st.checkbox("Tap-in di 2 moda transportasi berbeda (+50 Poin)", disabled=True)

elif menu == "💳 E-Money & Tiket":
    st.subheader("💳 E-Money & Tiket Terpadu")
    with st.container(border=True):
        st.info("Area integrasi **Anggota 1**: Nanti fungsi `render_wallet(user)` akan ditampilkan langsung di sini.")
        st.write("Pengguna dapat memantau saldo, riwayat transaksi, dan tiket aktif.")

elif menu == "🎁 Redeem Point":
    st.subheader("🎁 Katalog Redeem Point")
    with st.container(border=True):
        st.info("Area fitur **Anggota 3 (Gamifikasi)**: Nanti katalog voucher akan dihubungkan ke `ui/gamify_view.py`.")
        st.write("Pengguna dapat menukarkan poin dengan potongan tiket atau voucher merchant.")