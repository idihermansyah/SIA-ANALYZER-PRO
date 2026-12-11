import os
import shutil
import hashlib
from datetime import datetime


def hitung_sha256(path_berkas):
    """Menghitung sidik jari kriptografis SHA-256 untuk verifikasi integritas bit data."""
    sha = hashlib.sha256()
    with open(path_berkas, "rb") as f:
        for blok in iter(lambda: f.read(65536), b""):
            sha.update(blok)
    return sha.hexdigest()


def jalankan_backup_dan_verifikasi_data(folder_data="data_storage", folder_backup="backup_data_aman"):
    """Mencadangkan seluruh data transaksi, akun pengguna, dan log audit sebelum pembaruan kode."""
    if not os.path.exists(folder_data):
        print("[INFO] Direktori data_storage belum terbentuk. Aman untuk deployment awal.")
        return
    stempel = datetime.now().strftime("%Y%m%d_%H%M%S")
    tujuan = os.path.join(folder_backup, f"snapshot_{stempel}")
    os.makedirs(tujuan, exist_ok=True)
    for nama_file in os.listdir(folder_data):
        sumber = os.path.join(folder_data, nama_file)
        if os.path.isfile(sumber):
            dest = os.path.join(tujuan, nama_file)
            shutil.copy2(sumber, dest)
            hash_asli = hitung_sha256(sumber)
            hash_salin = hitung_sha256(dest)
            assert hash_asli == hash_salin, f"Gagal verifikasi integritas pada {nama_file}!"
            print(f"[TERVERIFIKASI SHA-256] {nama_file} -> {hash_asli[:16]}...")
    print(f"[SUKSES] Seluruh data produksi aman tercadangkan di: {tujuan}")


if __name__ == "__main__":
    jalankan_backup_dan_verifikasi_data()
