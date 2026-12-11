import os
import shutil
import hashlib
from datetime import datetime

def hitung_sha256(path_file):
    h = hashlib.sha256()
    with open(path_file, "rb") as f:
        for blok in iter(lambda: f.read(65536), b""):
            h.update(blok)
    return h.hexdigest()

def jalankan_update_non_destruktif(folder_kode_baru="."):
    """Memperbarui app.py & audit_engine.py sambil mencadangkan data_storage/ dengan SHA-256."""
    data_dir = "data_storage"
    cap_waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"backup_data_aman_{cap_waktu}"

    if os.path.exists(data_dir):
        shutil.copytree(data_dir, backup_dir)
        print(f"[BACKUP OK] Seluruh database user dicadangkan ke: {backup_dir}")
        for nama_f in os.listdir(data_dir):
            p_f = os.path.join(data_dir, nama_f)
            if os.path.isfile(p_f):
                print(f"  • {nama_f} -> SHA256: {hitung_sha256(p_f)[:16]}...")

    for file_kode in ["app.py", "audit_engine.py", "requirements.txt"]:
        sumber = os.path.join(folder_kode_baru, file_kode)
        if os.path.exists(sumber) and os.path.abspath(sumber) != os.path.abspath(file_kode):
            shutil.copy2(sumber, file_kode)
            print(f"[UPDATE KODE OK] {file_kode} berhasil diperbarui tanpa menyentuh data_storage/.")

if __name__ == "__main__":
    jalankan_update_non_destruktif()
