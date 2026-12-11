# Panduan Lengkap Upload ke GitHub & Share di Streamlit Cloud

## Langkah 1: Persiapan Berkas dari Folder `04_Siap_Upload_Github_Streamlit`
Pastikan seluruh berkas berikut diunggah ke direktori **root** repositori GitHub Anda:
1. `app.py` (Kode utama Aplikasi Analisis Sistem Akuntansi — 100% Bebas Biaya / Gratis Rp 0)
2. `requirements.txt` (Daftar pustaka Python wajib)
3. `runtime.txt` (Penetapan versi Python 3.11 yang stabil di Streamlit Cloud)
4. `packages.txt` (Pustaka font sistem untuk rendering grafik & PDF)
5. `ads.txt` (Berkas verifikasi inventaris Google AdSense)
6. `.streamlit/config.toml` (Konfigurasi tema antarmuka terang & profesional)

## Langkah 2: Mengunggah ke GitHub
1. Masuk ke akun **GitHub** Anda (https://github.com) lalu klik **New Repository**.
2. Beri nama repositori, misalnya `sia-analyzer-pro`, pilih **Public**, lalu klik **Create repository**.
3. Klik **Add file -> Upload files**, seret seluruh isi folder `04_Siap_Upload_Github_Streamlit` ke halaman unggah, lalu klik **Commit changes**.

## Langkah 3: Melakukan Deploy & Share di Streamlit Community Cloud
1. Buka https://share.streamlit.io dan masuk menggunakan akun GitHub Anda.
2. Klik **New app**, pilih repositori `sia-analyzer-pro`, cabang `main`, dan Main file path `app.py`.
3. Klik **Deploy!** dan tunggu 1–2 menit hingga tautan HTTPS (`https://*.streamlit.app`) aktif dan siap dibagikan.