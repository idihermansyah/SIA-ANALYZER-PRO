# 📘 PANDUAN LENGKAP: UPLOAD KE GITHUB & SHARE DI STREAMLIT CLOUD

## Tahap A — Menyiapkan & Mengunggah File ke GitHub
1. Masuk ke akun **GitHub** Anda di [https://github.com](https://github.com).
2. Klik tombol **New** (atau tanda **+** di pojok kanan atas $\rightarrow$ **New repository**).
3. Isi nama repositori, misalnya: `aplikasi-analisis-sistem-akuntansi`, pilih **Public** (atau Private), lalu klik **Create repository**.
4. Klik tautan **uploading an existing file**.
5. Buka folder `04_Siap_Upload_Github_Streamlit` di Google Drive Anda, lalu seret (*drag & drop*) **ke-5 file berikut** ke halaman GitHub:
   - `.gitignore`
   - `README.md`
   - `app.py`
   - `audit_engine.py`
   - `requirements.txt`
6. Klik tombol hijau **Commit changes** untuk menyimpan ke-5 file tersebut ke repositori GitHub.

## Tahap B — Publikasi & Share di Streamlit Cloud
1. Buka [https://share.streamlit.io](https://share.streamlit.io) dan login menggunakan akun GitHub Anda (**Continue with GitHub**).
2. Klik tombol **Create app** / **New app**.
3. Pilih repositori `aplikasi-analisis-sistem-akuntansi`, pastikan **Branch** = `main`, dan **Main file path** = `app.py`.
4. Klik **Deploy!** dan tunggu proses instalasi pustaka selesai (~1–2 menit).
5. Klik tombol **Share** di pojok kanan atas aplikasi Streamlit untuk menyalin tautan publik dan membagikannya ke seluruh perangkat (HP, Tablet, PC).
