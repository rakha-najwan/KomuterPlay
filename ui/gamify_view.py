# ui/gamify_view.py
import streamlit as st
from core.gamification import (
    DEFAULT_TASKS,
    REDEEM_CATALOG,
    klaim_misi,
    tukar_poin,
)


def _init_gamify_state():
    """Menyiapkan state sementara agar progres misi & voucher tersimpan saat diklik."""
    if "misi_selesai" not in st.session_state:
        st.session_state.misi_selesai = set()
    if "voucher_dimiliki" not in st.session_state:
        st.session_state.voucher_dimiliki = []


def render_task_event(user: dict):
    """Menampilkan halaman Task & Event."""
    _init_gamify_state()

    st.subheader("🎯 Task & Event Harian")
    st.write("Selesaikan misi perjalanan di bawah ini untuk mengumpulkan poin dan naik level.")

    tab_harian, tab_event = st.tabs(["📅 Misi Harian", "🎉 Event Spesial"])

    with tab_harian:
        misi_harian = [t for t in DEFAULT_TASKS if t["kategori"] == "Misi Harian"]
        for task in misi_harian:
            _render_task_card(user, task)

    with tab_event:
        event_spesial = [t for t in DEFAULT_TASKS if t["kategori"] == "Event Spesial"]
        for task in event_spesial:
            _render_task_card(user, task)


def _render_task_card(user: dict, task: dict):
    sudah_klaim = task["id"] in st.session_state.misi_selesai

    with st.container(border=True):
        col_info, col_aksi = st.columns([3, 1])

        with col_info:
            st.markdown(f"#### {task['ikon']} {task['judul']}")
            st.write(task["deskripsi"])
            st.caption(f"Hadiah: **+{task['poin']} Poin**")

        with col_aksi:
            st.write("")  # spasi biar tombol sejajar tengah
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


def render_redeem(user: dict):
    """Menampilkan halaman Katalog Redeem Point."""
    _init_gamify_state()

    st.subheader("🎁 Katalog Redeem Point")
    st.write(f"Poin kamu saat ini: **{user['poin']} Poin**. Pilih hadiah yang ingin kamu tukarkan:")

    col1, col2 = st.columns(2)
    for idx, voucher in enumerate(REDEEM_CATALOG):
        target_col = col1 if idx % 2 == 0 else col2
        with target_col:
            with st.container(border=True):
                st.markdown(f"#### {voucher['ikon']} {voucher['nama']}")
                st.write(voucher["deskripsi"])
                st.markdown(f"**Harga: {voucher['harga_poin']} Poin**")

                cukup = user["poin"] >= voucher["harga_poin"]
                if st.button(
                    "Tukar Poin" if cukup else "Poin Belum Cukup",
                    key=f"redeem_{voucher['id']}",
                    type="primary" if cukup else "secondary",
                    disabled=not cukup,
                    use_container_width=True
                ):
                    sukses, pesan = tukar_poin(
                        user, voucher["id"], st.session_state.voucher_dimiliki
                    )
                    if sukses:
                        st.balloons()
                        st.toast(pesan, icon="🎁")
                        st.rerun()
                    else:
                        st.error(pesan)

    # Tampilkan voucher yang sudah berhasil ditukar
    if st.session_state.voucher_dimiliki:
        st.divider()
        st.subheader("🎟️ Voucher Milikmu")
        for i, nama_vcr in enumerate(st.session_state.voucher_dimiliki, start=1):
            st.success(f"{i}. {nama_vcr} — *Siap digunakan*")