import streamlit as st
from core.models import AkunKomuter
from core.gamification import (
    DEFAULT_TASKS,
    REDEEM_CATALOG,
    checkin_harian,
    klaim_misi,
    tukar_poin,
)


def _html(markup: str) -> None:
    bersih = "\n".join(baris.strip() for baris in markup.splitlines() if baris.strip())
    st.markdown(bersih, unsafe_allow_html=True)


def _init_gamify_state():
    if "misi_selesai" not in st.session_state:
        st.session_state.misi_selesai = set()
    if "sudah_checkin" not in st.session_state:
        st.session_state.sudah_checkin = False


def render_task_event(user: AkunKomuter):
    """Halaman Check-in Harian, Task, dan Event bergaya Formal Frutiger Aero."""
    _init_gamify_state()

    _html('<div class="section-kicker">Gamifikasi Komuter</div><div class="section-title">Task Harian &amp; Event Spesial</div>')

    # Strip Check-in Harian ala TIX VIP Banner
    with st.container(border=True):
        c_info, c_btn = st.columns([3.2, 1.2])
        with c_info:
            _html(f"""
            <div style="display:flex; align-items:center; gap:12px;">
              <div style="width:44px; height:44px; border-radius:12px; background:linear-gradient(180deg,#E0313F,#B81724); color:white; display:flex; align-items:center; justify-content:center; font-size:20px; box-shadow:inset 0 1px 1px rgba(255,255,255,0.5);">
                <i class="fa-solid fa-fire"></i>
              </div>
              <div>
                <div style="font-weight:800; font-size:16px; color:#0B3D91;">Check-in Harian (Streak: {user.streak} Hari)</div>
                <div style="font-size:13px; color:#475569;">Klaim bonus harianmu sekarang untuk menjaga streak perjalanan aktif.</div>
              </div>
            </div>
            """)
        with c_btn:
            if st.session_state.sudah_checkin:
                st.button("✅ Sudah Check-in", disabled=True, use_container_width=True)
            else:
                if st.button("Check-in +15 Poin", type="primary", use_container_width=True):
                    sukses, pesan = checkin_harian(user, st.session_state.sudah_checkin)
                    if sukses:
                        st.session_state.sudah_checkin = True
                        st.toast(pesan, icon="🔥")
                        st.rerun()

    tab_harian, tab_event = st.tabs(["📅 Misi Harian", "🎉 Event Spesial"])

    with tab_harian:
        for task in [t for t in DEFAULT_TASKS if t["kategori"] == "Misi Harian"]:
            _render_task_card(user, task)

    with tab_event:
        for task in [t for t in DEFAULT_TASKS if t["kategori"] == "Event Spesial"]:
            _render_task_card(user, task)


def _render_task_card(user: AkunKomuter, task: dict):
    sudah_klaim = task["id"] in st.session_state.misi_selesai

    with st.container(border=True):
        col_info, col_aksi = st.columns([3.2, 1.2])
        with col_info:
            _html(f"""
            <div style="margin-bottom:4px;">
              <span style="font-weight:800; font-size:16px; color:#0F172A;">{task['ikon']} {task['judul']}</span>
              <span style="margin-left:8px; background:#DBEAFE; color:#0B3D91; border:1px solid #93C5FD; padding:2px 9px; border-radius:999px; font-size:11.5px; font-weight:700;">+{task['poin']} Poin</span>
            </div>
            <div style="font-size:13.5px; color:#475569;">{task['deskripsi']}</div>
            """)

        with col_aksi:
            if sudah_klaim:
                st.button("✅ Selesai", key=f"btn_{task['id']}", disabled=True, use_container_width=True)
            else:
                if st.button(f"Klaim +{task['poin']}", key=f"btn_{task['id']}", type="primary", use_container_width=True):
                    sukses, pesan = klaim_misi(user, task["id"], st.session_state.misi_selesai)
                    if sukses:
                        st.toast(pesan, icon="🎉")
                        st.rerun()
                    else:
                        st.warning(pesan)


def render_redeem(user: AkunKomuter):
    """Halaman Katalog Redeem Point & Voucher Aktif."""
    _init_gamify_state()
    poin_user = user.get_poin()

    _html('<div class="section-kicker">Hadiah &amp; Kemitraan</div><div class="section-title">Katalog Redeem Point</div>')

    col1, col2 = st.columns(2)
    for idx, voucher in enumerate(REDEEM_CATALOG):
        target_col = col1 if idx % 2 == 0 else col2
        cukup = poin_user >= voucher["harga_poin"]
        badge_style = (
            "background:#DCFCE7; color:#166534; border:1px solid #86EFAC;"
            if cukup else
            "background:#F1F5F9; color:#64748B; border:1px solid #CBD5E1;"
        )
        badge_text = "Siap Ditukar" if cukup else f"Kurang {voucher['harga_poin'] - poin_user} Poin"

        with target_col:
            with st.container(border=True):
                _html(f"""
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px; margin-bottom:6px;">
                  <div style="font-weight:800; font-size:16px; color:#0B3D91;">{voucher['ikon']} {voucher['nama']}</div>
                  <span style="{badge_style} padding:2px 9px; border-radius:999px; font-size:11px; font-weight:700; white-space:nowrap;">{badge_text}</span>
                </div>
                <div style="font-size:13px; color:#475569; margin-bottom:10px;">{voucher['deskripsi']}</div>
                <div style="font-size:13.5px; font-weight:800; color:#C81E2B; margin-bottom:8px;">
                  <i class="fa-solid fa-coins"></i> {voucher['harga_poin']} Poin
                </div>
                """)

                if st.button(
                    "Tukar Poin Sekarang" if cukup else "Poin Belum Cukup",
                    key=f"redeem_{voucher['id']}",
                    type="primary" if cukup else "secondary",
                    disabled=not cukup,
                    use_container_width=True,
                ):
                    sukses, pesan = tukar_poin(user, voucher["id"])
                    if sukses:
                        st.balloons()
                        st.toast(pesan, icon="🎁")
                        st.rerun()
                    else:
                        st.error(pesan)

    if user.voucher_aktif:
        st.divider()
        _html('<div class="section-kicker">Dompet Hadiah</div><div class="section-title">Voucher Milikmu</div>')
        for i, nama_vcr in enumerate(user.voucher_aktif, start=1):
            _html(f"""
            <div style="background:linear-gradient(180deg,#FFFFFF,#F1F5F9); border:1px solid #CBD5E1; border-left:5px solid #0B3D91; padding:12px 16px; border-radius:12px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
              <div style="font-weight:700; color:#0F172A;"><i class="fa-solid fa-ticket" style="color:#C81E2B; margin-right:8px;"></i>{i}. {nama_vcr}</div>
              <span style="background:#DBEAFE; color:#0B3D91; padding:3px 10px; border-radius:999px; font-size:11.5px; font-weight:700;">Siap Digunakan</span>
            </div>
            """)