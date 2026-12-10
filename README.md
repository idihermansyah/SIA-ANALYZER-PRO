# 📊 SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

Aplikasi web interaktif untuk audit pengendalian internal, validasi keseimbangan *double-entry*, rekonsiliasi Buku Besar, dan evaluasi 7 aspek Standar Operasional Prosedur (SOP) berbasis data **Direktorat Pengamanan**.

## 📂 Struktur Repositori (5 File Root)
- `app.py` : Antarmuka utama web Streamlit (Pencarian, Filter, Ceklis, Ceklis All, Edit, Hapus, Cetak PDF Semua, Download Excel Semua).
- `audit_engine.py` : Modul mesin validasi 8 kontrol internal & pembukuan Buku Besar otomatis.
- `requirements.txt` : Spesifikasi pustaka Python untuk deployment Streamlit Cloud.
- `.gitignore` : Pengecualian berkas sementara dan cadangan otomatis.
- `README.md` : Dokumentasi teknis dan panduan deployment.

## 🚀 Cara Share di Streamlit Cloud
1. Unggah ke-5 file di atas ke repositori GitHub Anda.
2. Buka [share.streamlit.io](https://share.streamlit.io) dan hubungkan repositori GitHub tersebut.
3. Atur **Main file path** ke `app.py`, lalu klik **Deploy**.
