# 📊 SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

Aplikasi web interaktif untuk audit pengendalian internal, validasi keseimbangan *double-entry*, rekonsiliasi Buku Besar, dan evaluasi 7 aspek Standar Operasional Prosedur (SOP) berbasis data **Direktorat Pengamanan**. Dirancang responsif untuk **Smartphone, Tablet, maupun Laptop** serta dilengkapi **Cache Memori & Session Buffer** agar tetap ringan pada jaringan kurang stabil.

## 📂 Struktur Repositori (5 File Root)
- `app.py` : Antarmuka utama web Streamlit (Pencarian, Filter, Ceklis, Ceklis All, Edit, Hapus, Cetak PDF Semua, Download Excel Semua).
- `audit_engine.py` : Modul mesin validasi 8 kontrol internal & pembukuan Buku Besar otomatis.
- `requirements.txt` : Spesifikasi pustaka Python untuk deployment Streamlit Cloud.
- `.gitignore` : Pengecualian berkas sementara dan cadangan otomatis.
- `README.md` : Dokumentasi teknis dan panduan deployment.

## 🚀 Panduan Upload di GitHub & Share di Streamlit Cloud
1. **Upload ke GitHub**: Buat repositori baru di GitHub (misal: `sia-analyzer-pro`), lalu unggah ke-5 file dari folder `04_Siap_Upload_Github_Streamlit` sejajar di direktori utama (*root*).
2. **Deploy ke Streamlit**: Buka [share.streamlit.io](https://share.streamlit.io) $\rightarrow$ klik **New app** $\rightarrow$ pilih repositori `sia-analyzer-pro`, branch `main`, dan isi **Main file path** dengan `app.py` $\rightarrow$ klik **Deploy**.
3. **Bagikan Tautan**: Setelah status aplikasi aktif (*Running*), salin URL aplikasi (`https://....streamlit.app`) untuk dibagikan kepada mahasiswa, auditor, maupun pimpinan unit kerja di perangkat apa pun.
