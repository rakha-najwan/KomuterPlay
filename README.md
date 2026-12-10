# 🚆 KomuterPlay — Aplikasi Gamifikasi & Integrasi Transportasi Umum Jakarta

Proyek Kelompok **Dasar-Dasar Pemrograman 1 (DDP 1)** — Semester Gasal 2026/2027  
Fakultas Ilmu Komputer, Universitas Indonesia  
Kelas, Kelompok: D, Kelompok 15

> **🔗 Tautan Penting:**
> - **Live Web App (Streamlit):** [Buka Aplikasi KomuterPlay](https://komuter-play.streamlit.app)
> - **Video Demonstrasi (YouTube):** [Tonton Demo dan Bedah Kode Aplikasi](https://youtu.be/R7tkhdutmMk)

---

## 📌 Latar Belakang, Bukti Masalah & Solusi

### 🎯 Pengguna Sasaran
Mahasiswa dan pekerja harian komuter wilayah Jabodetabek usia **18–35 tahun**, khususnya pengguna aktif koridor percontohan **Sudirman – Thamrin – Blok M** yang mengandalkan kombinasi KRL, MRT, Transjakarta, dan ojek online penghubung.

### 📊 Bukti Pendukung Masalah
1. **Data Sekunder Transportasi Jakarta:**
   - Jangkauan infrastruktur transportasi publik Jakarta telah mencapai **93% wilayah**, namun tingkat penggunaannya (*mode share*) baru sekitar **22%**—menunjukkan bahwa hambatan utama bukan hanya armada, melainkan pengalaman transit yang masih rumit dan kurang menarik.
   - Menurut *TomTom Traffic Index 2025*, rata-rata tingkat kemacetan Jakarta mencapai **59,8%** dengan **125 jam per tahun** terbuang di kemacetan jam sibuk, sementara total perjalanan Transjakarta, MRT, dan LRT menembus **461 juta perjalanan**.

2. **Hasil Mini-Wawancara Pengguna KRL (3 Responden Komuter):**
   - **Kesulitan Transit & Navigasi Stasiun (3/3 responden):** Responden mengeluhkan jarak pindah moda KRL–MRT yang melelahkan, kebingungan menentukan rute transit, serta sulitnya mencari pintu keluar (*exit gate*) atau arah stasiun transit saat pertama kali berkunjung.
   - **Fragmentasi Aplikasi:** Pengguna masih harus berpindah hingga **3 aplikasi berbeda** (*Google Maps*, *Gojek*, dan *MyMRTJ*) dalam satu perjalanan bila tidak membawa kartu fisik atau belum hafal lokasi.
   - **Kebutuhan *Value Proposition* Baru:** Sebagian pengguna sudah nyaman dengan Google Maps untuk sekadar cek rute, sehingga dibutuhkan nilai tambah nyata (kemudahan tiket terpadu + insentif poin/voucher) agar mereka tertarik beralih dan rutin naik transportasi umum (2/3 menyatakan tertarik langsung, 1/3 siap mempertimbangkan jika ada *value proposition* lebih).

### 💡 Solusi & Dampak Positif **KomuterPlay**
**KomuterPlay** menyatukan pencarian rute antarmoda tercepat (Dijkstra), peta interaktif berinfo lokal (UMKM & ruang publik), pembayaran terpadu (E-Money, Tiket QR, simulasi KMT, Ojol), serta gamifikasi (*Daily Streak, Task & Event, Discovery Pins, Redeem Point*) dalam satu aplikasi web.

**Dampak Positif:**
- **Bagi Komuter:** Memangkas perpindahan 3–4 aplikasi menjadi satu alur terpadu dan memberikan keuntungan finansial langsung melalui penukaran poin.
- **Bagi Lingkungan & Kota:** Mendorong peralihan kebiasaan dari kendaraan pribadi ke transportasi umum untuk membantu menekan kemacetan dan emisi karbon.
- **Bagi UMKM Lokal:** Meningkatkan eksposur kuliner dan ruang publik sekitar stasiun melalui *pop-up* info organik dan *Discovery Pins*.

### 🏆 Keunikan & Nilai Tambah Solusi (Perbandingan Benchmark)

| Aplikasi / Platform | Rute Antarmoda | Ojol Penghubung | Tiket QR & KMT | Peta Info UMKM & *Discovery Pins* | Gamifikasi (*Streak, Task, Redeem*) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **KomuterPlay** | Ya (Dijkstra) | Ya (Simulasi) | Ya (QR + KMT) | Ya | Ya (Lengkap) |
| **JakLingko (JLI)** | Ya | Tidak | Ya (QR + NFC) | Tidak | Tidak |
| **GoTransit (Gojek)** | Terbatas (KRL) | Ya | QR saja | Tidak | Tidak |
| **MyMRTJ** | Khusus MRT | Tidak | QR MRT saja | Info tenant saja | Poin & Voucher saja |
| **Google Maps** | Ya | Tidak | Tidak | Tidak | Tidak |
| **BetterPoints (Global)** | Pelacak saja | Tidak | Tidak | Tidak | Ya (Lengkap) |

---

## ✨ Fitur Utama

1. **🗺️ Peta Interaktif & Pencarian Rute Antarmoda (`ui/map_view.py`, `core/transit_engine.py`)**
   - Pencarian jalur tercepat antar stasiun koridor percontohan (*Sudirman – Thamrin – Blok M*) menggunakan **algoritma Dijkstra** pada graf dua arah.
   - Peta interaktif berbasis **Folium & OpenStreetMap** lengkap dengan garis rute (*PolyLine*), warna marker dinamis, serta *pop-up* informasi organik UMKM kuliner sekitar stasiun.
   - Fitur **Discovery Pins** yang memungkinkan pengguna melakukan *check-in* titik ruang publik untuk mendapatkan bonus poin (dilengkapi pencegahan klaim ganda).

2. **💳 KomuterPay (E-Money), Tiket QR Terpadu, KMT & Ojol (`ui/wallet_view.py`, `core/payment_kmt.py`)**
   - **Dompet E-Money In-App:** Simulasi *Quick Top-Up* dan pemotongan saldo otomatis dengan validasi kecukupan saldo.
   - **Single Checkout & E-Ticket QR:** Pembelian tiket terpadu sekali klik ala GoTransit yang langsung menghasilkan **QR Code** unik di memori (`BytesIO`) dan dapat diunduh sebagai file `.png`.
   - **Integrasi Kartu Multi Trip (KMT):** Penautan nomor kartu KMT, isi saldo, serta simulasi *tap-in/tap-out* yang otomatis menyinkronkan poin gamifikasi.
   - **Ojol Penghubung (*First-Mile / Last-Mile*):** Simulasi pemesanan ojek online menuju/dari stasiun dengan kalkulasi tarif otomatis berbasis jarak.

3. **🎯 Gamifikasi & Katalog Redeem Point (`ui/gamify_view.py`, `core/gamification.py`)**
   - **Point Tracking, Level & Streak:** Kenaikan level otomatis (*Komuter Pemula* $\rightarrow$ *Komuter Andalan* $\rightarrow$ *Komuter Sultan*) beserta *progress bar* dan bonus *Daily Streak*.
   - **Task Harian & Event Spesial:** Daftar misi tervalidasi dengan pencegahan klaim ganda.
   - **Redeem Point:** Penukaran poin menjadi potongan tarif transum, voucher kopi stasiun, atau *cashback* saldo E-Money yang tersimpan permanen.

4. **💾 Penyimpanan Persisten & Arsitektur OOP (`core/models.py`, `core/database.py`)**
   - Penerapan *Object-Oriented Programming* (OOP) dengan **enkapsulasi atribut privat** (`__saldo`, `__poin`) agar seluruh mutasi data aman melalui *method* resmi.
   - Penyimpanan data lokal menggunakan **SQLite** sehingga saldo, mutasi, tiket, poin, dan voucher tidak hilang saat halaman di-*refresh*.

---

## 🛠️ Tech Stack & Konsep Pemrograman

| Kategori | Teknologi / Modul | Kegunaan |
| :--- | :--- | :--- |
| **Bahasa Utama** | Python 3.10+ | Logika OOP, algoritma Dijkstra, dan *backend* aplikasi |
| **Antarmuka Web (GUI)** | `streamlit`, `streamlit-option-menu`, CSS3 | Tata letak *top-navbar* responsif (*cross-device*) & gaya visual kustom |
| **Peta Interaktif** | `folium`, `streamlit-folium` | Rendering peta Jakarta, *PolyLine* rute, dan *pop-up* info UMKM |
| **Tiket Digital** | `qrcode`, `Pillow` | Generator gambar QR Code tiket perjalanan terpadu |
| **Penyimpanan Data** | `sqlite3`, `json` | Persistensi akun/transaksi lokal (`komuterplay.db`) & dataset rute (`rute_jakarta.json`) |

---

## 📂 Struktur Direktori

```text
KomuterPlay/
├── app.py                   # Titik masuk utama aplikasi, top-navbar, & integrasi modul
├── requirements.txt         # Daftar library eksternal Python
├── README.md                # Dokumentasi proyek & panduan instalasi
├── data/
│   ├── komuterplay.db       # Database SQLite lokal (akun, mutasi, tiket, voucher)
│   └── rute_jakarta.json    # Dataset stasiun, koneksi antarmoda, UMKM, & Discovery Pins
├── core/
│   ├── __init__.py
│   ├── models.py            # Class OOP: AkunKomuter, DompetEmoney, KartuMultiTrip, TiketPerjalanan, Misi
│   ├── database.py          # Skema tabel & operasi CRUD SQLite (muat_akun, simpan_akun)
│   ├── payment_kmt.py       # Logika E-Money, generator QR Code, simulasi KMT, & Ojol
│   ├── transit_engine.py    # Mesin pencari rute antarmoda berbasis Dijkstra
│   └── gamification.py      # Logika poin, progres level, daily streak, misi, & redeem
└── ui/
    ├── __init__.py
    ├── wallet_view.py       # Antarmuka KomuterPay, E-Ticket QR, KMT, & Ojol
    ├── map_view.py          # Antarmuka peta interaktif Folium & check-in Discovery Pins
    └── gamify_view.py       # Antarmuka Task & Event serta Katalog Redeem Point
```

---

## 🚀 Cara Instalasi & Menjalankan Aplikasi

1. **Clone repositori ini:**
   ```bash
   git clone [https://github.com/rakha-najwan/KomuterPlay.git](https://github.com/rakha-najwan/KomuterPlay.git)
   cd KomuterPlay
   ```

2. **Buat dan aktifkan *virtual environment*:**
   ```bash
   python -m venv venv
   ```
   - **Windows (PowerShell/CMD):**
     ```bash
     venv\Scripts\activate
     ```
   - **Windows (Git Bash):**
     ```bash
     source venv/Scripts/activate
     ```
   - **macOS / Linux:**
     ```bash
     source venv/bin/activate
     ```

3. **Instal seluruh *library* yang dibutuhkan:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan aplikasi Streamlit:**
   ```bash
   streamlit run app.py
   ```
   Aplikasi akan otomatis terbuka di browser pada alamat `http://localhost:8501`.

---

## 👥 Pembagian Tugas & Kontribusi Tim

| Peran | Nama & NPM | Akun GitHub | Wilayah File & Kontribusi Utama |
| :--- | :--- | :--- | :--- |
| **Anggota 1** *(Lead Backend, OOP, Database & Transaksi)* | Rakha Najwan Andira, 2606806843 | `@rakha-najwan` | `core/models.py`, `core/database.py`, `core/payment_kmt.py`, `ui/wallet_view.py`, `data/komuterplay.db`, penyempurnaan `ui/map_view.py` & UI global, `README.md` |
| **Anggota 2** *(Mesin Rute Antarmoda & Dataset)* | Arditya Bima Pradana 2606858922 | `@ArdityaMayfield` | `data/rute_jakarta.json` (koordinat stasiun, koneksi, info UMKM, Discovery Pins) & `core/transit_engine.py` (algoritma Dijkstra) |
| **Anggota 3** *(Integrator GUI & Sistem Gamifikasi)* |  Samuel Malvin Sitorus 2606806894 | `@brawldude82` | `app.py` (kerangka navigasi & integrasi), `core/gamification.py`, & `ui/gamify_view.py` (*Task & Event, Redeem Point*) |

---

## 📝 Catatan Pengembangan

- Seluruh transaksi E-Money, KMT, dan pemesanan Ojol pada versi ini bersifat **simulasi lokal** berbasis SQLite untuk keperluan purwarupa proyek DDP 1.
- Apabila ingin mengembalikan saldo dan poin ke kondisi awal bersih (`Rp50.000`, `120 Poin`), hapus file `data/komuterplay.db` lalu jalankan ulang `streamlit run app.py`.
- Pengembangan dilakukan menggunakan alur *branching* Git (`feat/core-wallet`, `feat/map-transit`, `feat/ui-gamify`) yang digabungkan ke `main` melalui *Pull Request*.

---

Proyek Kelompok DDP 1, Kelompok 15 — Fakultas Ilmu Komputer Universitas Indonesia 2026.