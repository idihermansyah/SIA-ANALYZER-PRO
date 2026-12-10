# ==============================================================================
# SKRIP PEMBARUAN SISTEM NON-DESTRUKTIF (update_sistem_aman.py)
# Menjamin Pembaruan Kode Aplikasi Tanpa Menghapus atau Mengubah Data Aktif
# ==============================================================================
import os  # Mengimpor modul os untuk navigasi berkas
import json  # Mengimpor modul json untuk pencatatan riwayat pembaruan
import shutil  # Mengimpor modul shutil untuk penyalinan aman
import hashlib  # Mengimpor modul hashlib untuk verifikasi integritas SHA-256
from datetime import datetime  # Mengimpor datetime untuk penanda waktu cadangan

def hitung_sha256(jalur_file):
    """Menghitung sidik jari kriptografi SHA-256 suatu berkas untuk menjamin keutuhan bit data."""
    if not os.path.exists(jalur_file):
        return "FILE_BELUM_ADA"
    h = hashlib.sha256()
    with open(jalur_file, "rb") as f:
        for blok in iter(lambda: f.read(4096), b""):
            h.update(blok)
    return h.hexdigest()

def jalankan_update_sistem_aman(folder_aplikasi, folder_kode_baru):
    """Mencadangkan folder data_storage terlebih dahulu, memverifikasi SHA-256, lalu memperbarui file kode."""
    folder_data = os.path.join(folder_aplikasi, "data_storage")
    folder_backup = os.path.join(folder_aplikasi, "backup_otomatis", f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    os.makedirs(folder_backup, exist_ok=True)

    # Langkah 1: Mencadangkan seluruh data aktif sebelum menyentuh file kode apa pun
    manifest_sha = {}
    if os.path.exists(folder_data):
        for nama_f in os.listdir(folder_data):
            sumber_data = os.path.join(folder_data, nama_f)
            if os.path.isfile(sumber_data):
                hash_sebelum = hitung_sha256(sumber_data)
                shutil.copy2(sumber_data, os.path.join(folder_backup, nama_f))
                manifest_sha[nama_f] = {"sha256_sebelum": hash_sebelum}

    # Langkah 2: Memperbarui hanya berkas kode program (.py, .txt, .md), tidak pernah menyentuh data_storage
    file_kode_diperbarui = []
    for nama_kode in ["app.py", "audit_engine.py", "requirements.txt", "README.md", ".gitignore"]:
        src_kode = os.path.join(folder_kode_baru, nama_kode)
        if os.path.exists(src_kode):
            shutil.copy2(src_kode, os.path.join(folder_aplikasi, nama_kode))
            file_kode_diperbarui.append(nama_kode)

    # Langkah 3: Memverifikasi ulang SHA-256 data aktif pasca-update untuk memastikan 0% perubahan data
    for nama_f, info_h in manifest_sha.items():
        hash_sesudah = hitung_sha256(os.path.join(folder_data, nama_f))
        info_h["sha256_sesudah"] = hash_sesudah
        info_h["integritas_terjaga"] = (info_h["sha256_sebelum"] == hash_sesudah)

    log_update = {
        "waktu_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "lokasi_backup_data": folder_backup,
        "file_kode_diperbarui": file_kode_diperbarui,
        "verifikasi_integritas_data": manifest_sha
    }
    with open(os.path.join(folder_aplikasi, "update_log.json"), "w", encoding="utf-8") as f_log:
        json.dump(log_update, f_log, indent=4)
    return log_update

if __name__ == "__main__":
    print("Modul Update Non-Destruktif Siap Digunakan.")
