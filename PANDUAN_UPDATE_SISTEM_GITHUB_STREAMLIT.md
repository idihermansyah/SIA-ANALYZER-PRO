# 🛡️ PANDUAN UPDATE SISTEM TANPA MENGGANGGU DATA (GITHUB & STREAMLIT)

## Prinsip Pemisahan Kode & Data (Non-Destructive Architecture)
Aplikasi **SIA-Analyzer Pro** memisahkan **file kode program** (`app.py`, `audit_engine.py`, `requirements.txt`) dari **folder penyimpanan data aktif** (`data_storage/database_transaksi_aktif.xlsx` dan `audit_trail_aktivitas.csv`).

## Langkah 1 — Cadangkan Data Aktif Sebelum Pembaruan
1. Sebelum melakukan pembaruan besar pada aplikasi web Streamlit, klik tombol **`📥 Download Excel Semua`** pada aplikasi yang sedang berjalan untuk menyimpan cadangan lokal terbaru.
2. Jika menjalankan pembaruan pada server lokal/Drive, jalankan skrip `update_sistem_aman.py` yang otomatis membuat salinan ke folder `backup_otomatis/backup_YYYYMMDD_HHMMSS` dan memverifikasi integritas bit menggunakan sidik jari **SHA-256**.

## Langkah 2 — Update Kode Program di GitHub
1. Buka repositori GitHub Anda (`aplikasi-analisis-sistem-akuntansi`).
2. Klik file kode yang ingin diperbarui (misalnya `app.py` atau `audit_engine.py`), klik ikon **pensil (Edit this file)** atau pilih **Add file $\rightarrow$ Upload files** untuk menimpa file kode dengan versi terbaru.
3. **Catatan Penting**: Jangan mengunggah atau menimpa folder `data_storage/` ke GitHub agar data transaksi berjalan tetap aman.
4. Klik **Commit changes**.

## Langkah 3 — Sinkronisasi Otomatis di Streamlit Cloud
1. **Streamlit Cloud** secara otomatis mendeteksi *commit* baru dari GitHub dalam hitungan detik dan memuat ulang kode terbaru tanpa menghapus sesi data yang sedang aktif.
2. Jika diperlukan muat ulang manual, buka **Manage app** (pojok kanan bawah layar Streamlit) $\rightarrow$ klik **Reboot app**.
3. Apabila Anda melakukan pembaruan besar yang mereset kontainer cloud, cukup unggah kembali file cadangan Excel dari Langkah 1 melalui tombol **`📤 Unggah / Gabung Data Excel Transaksi (.xlsx)`** di bagian atas aplikasi.
