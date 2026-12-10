# SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi

Aplikasi web berbasis **Python & Streamlit** untuk analisis sistem akuntansi, validasi integritas *double-entry*, *document matching*, evaluasi 7 aspek SOP, buku besar otomatis, dan jejak audit (*audit trail*).

## Cara Menjalankan & Deploy ke Streamlit Cloud
1. Unggah seluruh isi folder `04_Siap_Upload_Github_Streamlit` ke repositori GitHub Anda.
2. Buka [share.streamlit.io](https://share.streamlit.io), pilih repositori Anda, dan arahkan *Main file path* ke `app.py`.
3. Folder `data_storage/` terisolasi dari kode mesin (`audit_engine.py`), sehingga pembaruan fitur tidak akan menghapus data transaksi yang sudah masuk.
