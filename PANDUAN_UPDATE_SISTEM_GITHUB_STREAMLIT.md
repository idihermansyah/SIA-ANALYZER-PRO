# PANDUAN UPDATE SISTEM TANPA MENGGANGGU DATA YANG SUDAH ADA

## Prinsip Pemisahan Kode & Data (Non-Destructive Architecture)
1. **Seluruh kode aplikasi** (`app.py`, `audit_engine.py`, `requirements.txt`) terpisah sepenuhnya dari **folder penyimpanan data** (`data_storage/`).
2. Saat melakukan pembaruan fitur di GitHub:
   - Buka repositori GitHub Anda, klik berkas **`app.py`** atau **`audit_engine.py`** -> klik ikon **Edit (Pensil)** -> tempel kode pembaruan -> klik **Commit changes**.
   - **JANGAN** menghapus atau menimpa folder `data_storage/` apabila Anda menjalankan server secara persisten/lokal.
   - Streamlit Cloud akan mendeteksi *commit* baru pada GitHub dan melakukan *hot-reload* otomatis tanpa merusak struktur data user yang telah terdaftar.
3. Untuk pembaruan lokal, jalankan `python update_sistem_aman.py` terlebih dahulu untuk membuat cadangan otomatis berstempel waktu disertai verifikasi integritas bit **SHA-256**.
