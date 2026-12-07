# ui/gamify_view.py
import streamlit as st
from core.models import AkunKomuter
from core.gamification import (
    DEFAULT_TASKS,
    REDEEM_CATALOG,
    checkin_harian,
    klaim_misi,
    tukar_poin,
)


def _init_gamify_state():
    """Menyiapkan state sesi untuk pelacakan misi & check-in harian."""
    if "misi_selesai" not in st.session_state:
        st.session_state.misi_selesai = set()
    if "sudah_checkin" not in st.session_state:
        st.session_state.sudah_checkin = False


def render_task_event(user: AkunKomuter):
    """Menampilkan halaman Check-in Harian, Task, dan Event."""
    _init_gamify_state()

    st.subheader("🎯 Task & Event Harian")
    st.write("Selesaikan misi perjalanan di bawah ini untuk mengumpulkan poin dan naik level.")

    # Kartu Check-in Harian (Streak)
    with st.container(border=True):
        c_info, c_btn = st.columns([3, 1])
        with c_info:
            st.markdown(f"#### 🔥 Check-in Harian (Streak: {user.streak} Hari)")
            st.write("Ambil bonus harianmu sekarang untuk menjaga streak perjalanan!")
        with c_btn:
            st.write("")
            if st.session_state.sudah_checkin:
                st.button("✅ Sudah Check-in", disabled=True, use_container_width=True)
            else:
                if st.button("Check-in +15", type="primary", use_container_width=True):
                    sukses, pesan = checkin_harian(user, st.session_state.sudah_checkin)
                    if sukses:
                        st.session_state.sudah_checkin = True
                        st.toast(pesan, icon="🔥")
                        st.rerun()

    tab_harian, tab_event = st.tabs(["📅 Misi Harian", "🎉 Event Spesial"])

    with tab_harian:
        misi_harian = [t for t in DEFAULT_TASKS if t["kategori"] == "Misi Harian"]
        for task in misi_harian:
            _render_task_card(user, task)

    with tab_event:
        event_spesial = [t for t in DEFAULT_TASKS if t["kategori"] == "Event Spesial"]
        for task in event_spesial:
            _render_task_card(user, task)


def _render_task_card(user: AkunKomuter, task: dict):
    sudah_klaim = task["id"] in st.session_state.misi_selesai

    with st.container(border=True):
        col_info, col_aksi = st.columns([3, 1])

        with col_info:
            st.markdown(f"#### {task['ikon']} {task['judul']}")
            st.write(task["deskripsi"])
            st.caption(f"Hadiah: **+{task['poin']} Poin**")

        with col_aksi:
            st.write("")
            if sudah_klaim:
                st.button(
                    "✅ Selesai",
                    key=f"btn_{task['id']}",
                    disabled=True,
                    use_container_width=True
                )
            else:
                if st.button(
                    f"Klaim +{task['poin']}",
                    key=f"btn_{task['id']}",
                    type="primary",
                    use_container_width=True
                ):
                    sukses, pesan = klaim_misi(user, task["id"], st.session_state.misi_selesai)
                    if sukses:
                        st.toast(pesan, icon="🎉")
                        st.rerun()
                    else:
                        st.warning(pesan)


def render_redeem(user: AkunKomuter):
    """Menampilkan halaman Katalog Redeem Point & Voucher tersimpan di DB."""
    _init_gamify_state()

    poin_user = user.get_poin()
    st.subheader("🎁 Katalog Redeem Point")
    st.write(f"Poin kamu saat ini: **{poin_user} Poin**. Pilih hadiah yang ingin kamu tukarkan:")

    col1, col2 = st.columns(2)
    for idx, voucher in enumerate(REDEEM_CATALOG):
        target_col = col1 if idx % 2 == 0 else col2
        with target_col:
            with st.container(border=True):
                st.markdown(f"#### {voucher['ikon']} {voucher['nama']}")
                st.write(voucher["deskripsi"])
                st.markdown(f"**Harga: {voucher['harga_poin']} Poin**")

                cukup = poin_user >= voucher["harga_poin"]
                if st.button(
                    "Tukar Poin" if cukup else "Poin Belum Cukup",
                    key=f"redeem_{voucher['id']}",
                    type="primary" if cukup else "secondary",
                    disabled=not cukup,
                    use_container_width=True
                ):
                    sukses, pesan = tukar_poin(user, voucher["id"])
                    if sukses:
                        st.balloons()
                        st.toast(pesan, icon="🎁")
                        st.rerun()
                    else:
                        st.error(pesan)

    # Tampilkan voucher aktif yang tersimpan di AkunKomuter / SQLite
    if user.voucher_aktif:
        st.divider()
        st.subheader("🎟️ Voucher Milikmu")
        for i, nama_vcr in enumerate(user.voucher_aktif, start=1):
            st.success(f"{i}. {nama_vcr} — *Siap digunakan*")