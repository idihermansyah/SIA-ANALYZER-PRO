# PANDUAN LENGKAP UPLOAD KE GITHUB & DEPLOY DI STREAMLIT CLOUD

## Langkah 1: Unggah 5 File Utama ke Repositori GitHub
1. Buka **https://github.com** dan buat repositori baru (misal: `sia-analyzer-pro`).
2. Klik **Add file -> Upload files**, lalu unggah **5 file root** dari folder `04_Siap_Upload_Github_Streamlit`:
   - `app.py` (Wajib)
   - `audit_engine.py` (Wajib)
   - `requirements.txt` (Wajib)
   - `.gitignore` (Disarankan)
   - `README.md` (Disarankan)
3. Klik **Commit changes** pada cabang `main`.

## Langkah 2: Tayangkan Online di Streamlit Cloud
1. Buka **https://share.streamlit.io** dan masuk menggunakan akun GitHub Anda.
2. Klik **New app**, pilih repositori `sia-analyzer-pro`, Branch `main`, dan isi **Main file path** tepat dengan: `app.py`.
3. Klik **Deploy!** dan tunggu 1-2 menit hingga aplikasi online dan siap diakses dari HP, tablet, maupun laptop.
