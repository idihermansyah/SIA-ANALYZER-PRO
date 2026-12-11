import pandas as pd
import numpy as np

def dapatkan_coa_standar():
    """Mengembalikan Bagan Akun (COA) standar beserta saldo awal cut-off."""
    return pd.DataFrame([
        {"Kode_Akun": "1101", "Nama_Akun": "Kas Besar Bendahara", "Kategori": "Aset", "Saldo_Normal": "Debit", "Status": "Aktif", "Saldo_Awal_Debit": 35000000.0, "Saldo_Awal_Kredit": 0.0},
        {"Kode_Akun": "1102", "Nama_Akun": "Bank Mandiri Operasional", "Kategori": "Aset", "Saldo_Normal": "Debit", "Status": "Aktif", "Saldo_Awal_Debit": 215000000.0, "Saldo_Awal_Kredit": 0.0},
        {"Kode_Akun": "1103", "Nama_Akun": "Piutang Usaha & Jasa", "Kategori": "Aset", "Saldo_Normal": "Debit", "Status": "Aktif", "Saldo_Awal_Debit": 65000000.0, "Saldo_Awal_Kredit": 0.0},
        {"Kode_Akun": "1104", "Nama_Akun": "Persediaan Perlengkapan", "Kategori": "Aset", "Saldo_Normal": "Debit", "Status": "Aktif", "Saldo_Awal_Debit": 45000000.0, "Saldo_Awal_Kredit": 0.0},
        {"Kode_Akun": "1201", "Nama_Akun": "Peralatan & Inventaris", "Kategori": "Aset", "Saldo_Normal": "Debit", "Status": "Aktif", "Saldo_Awal_Debit": 140000000.0, "Saldo_Awal_Kredit": 0.0},
        {"Kode_Akun": "2101", "Nama_Akun": "Utang Usaha & Akrual", "Kategori": "Liabilitas", "Saldo_Normal": "Kredit", "Status": "Aktif", "Saldo_Awal_Debit": 0.0, "Saldo_Awal_Kredit": 60000000.0},
        {"Kode_Akun": "2102", "Nama_Akun": "Utang Pajak (PPN & PPh)", "Kategori": "Liabilitas", "Saldo_Normal": "Kredit", "Status": "Aktif", "Saldo_Awal_Debit": 0.0, "Saldo_Awal_Kredit": 15000000.0},
        {"Kode_Akun": "3101", "Nama_Akun": "Modal Disetor / Ekuitas Awal", "Kategori": "Ekuitas", "Saldo_Normal": "Kredit", "Status": "Aktif", "Saldo_Awal_Debit": 0.0, "Saldo_Awal_Kredit": 325000000.0},
        {"Kode_Akun": "3102", "Nama_Akun": "Saldo Laba Ditahan", "Kategori": "Ekuitas", "Saldo_Normal": "Kredit", "Status": "Aktif", "Saldo_Awal_Debit": 0.0, "Saldo_Awal_Kredit": 100000000.0},
        {"Kode_Akun": "4101", "Nama_Akun": "Pendapatan Jasa & Penertiban", "Kategori": "Pendapatan", "Saldo_Normal": "Kredit", "Status": "Aktif", "Saldo_Awal_Debit": 0.0, "Saldo_Awal_Kredit": 0.0},
        {"Kode_Akun": "5101", "Nama_Akun": "Beban Operasional & Lapangan", "Kategori": "Beban", "Saldo_Normal": "Debit", "Status": "Aktif", "Saldo_Awal_Debit": 0.0, "Saldo_Awal_Kredit": 0.0}
    ])

def evaluasi_audit_transaksi(df_trx, df_coa, batas_nominal=50000000.0):
    """Menjalankan 8 aturan audit pengendalian internal dan menyusun Buku Besar."""
    if df_trx.empty:
        return pd.DataFrame(), dapatkan_coa_standar()

    coa_valid = set(df_coa["Kode_Akun"].astype(str))
    coa_aktif = set(df_coa[df_coa["Status"] == "Aktif"]["Kode_Akun"].astype(str))
    frek_bukti = df_trx["No_Bukti"].astype(str).value_counts().to_dict()

    hasil_audit = []
    for _, row in df_trx.iterrows():
        flags = []
        ak_d = str(row.get("Akun_Debit", "")).strip()
        ak_k = str(row.get("Akun_Kredit", "")).strip()
        nom = float(row.get("Nominal", 0) or 0)
        mk = str(row.get("Maker", "")).strip()
        ap = str(row.get("Approver", "")).strip() if pd.notna(row.get("Approver", "")) else ""
        nb = str(row.get("No_Bukti", "")).strip()
        wf_asal = str(row.get("Status_Workflow", "DISETUJUI / POSTED")).strip()

        if ak_d not in coa_valid or ak_k not in coa_valid:
            flags.append("Kode akun tidak terdaftar di COA")
        elif ak_d not in coa_aktif or ak_k not in coa_aktif:
            flags.append("Menggunakan akun berstatus Nonaktif")

        if nom <= 0:
            flags.append("Nominal transaksi <= Rp 0")

        if not ap or ap.lower() == "nan":
            flags.append("Approver kosong (tanpa otorisasi)")
        elif mk.lower() == ap.lower():
            flags.append(f"Pelanggaran SoD: Maker & Approver sama ({mk})")

        if frek_bukti.get(nb, 0) > 1:
            flags.append(f"Duplikasi nomor dokumen ({nb})")

        if nom > batas_nominal:
            flags.append(f"Transaksi bernilai tinggi (> Rp {batas_nominal:,.0f})")

        try:
            dt = pd.to_datetime(row.get("Waktu_Transaksi"))
            jm = dt.strftime("%H:%M")
            if jm < "08:00" or jm > "17:00":
                flags.append(f"Input di luar jam kerja ({jm})")
            if dt.dayofweek >= 5:
                flags.append("Input pada akhir pekan")
        except Exception:
            flags.append("Format tanggal tidak standar")

        if wf_asal == "DRAFT / TERIMPOR":
            status_final = "DRAFT / TERIMPOR"
        elif len(flags) == 0:
            status_final = "DISETUJUI / POSTED"
        elif len(flags) == 1 and "Approver kosong" in flags[0]:
            status_final = "TERVALIDASI"
        else:
            status_final = "TERTANDA ANOMALI / DITOLAK"

        hasil_audit.append({
            "No_Jurnal": row.get("No_Jurnal", "-"),
            "No_Bukti": nb,
            "Waktu_Transaksi": row.get("Waktu_Transaksi", "-"),
            "Kanal_Jurnal": row.get("Kanal_Jurnal", "Jurnal Umum"),
            "Uraian": row.get("Uraian", "-"),
            "Mitra": row.get("Mitra", "-"),
            "Akun_Debit": ak_d,
            "Akun_Kredit": ak_k,
            "Nominal": nom,
            "Maker": mk,
            "Approver": ap if ap else "(Kosong)",
            "Status_Workflow": status_final,
            "Pemilik_Data_Email": row.get("Pemilik_Data_Email", "admin@sia.ac.id"),
            "Catatan_Audit": "Valid & Lulus Kontrol" if not flags else "; ".join(flags)
        })

    df_res = pd.DataFrame(hasil_audit)

    # Hitung Buku Besar (General Ledger) khusus transaksi berstatus DISETUJUI / POSTED
    df_posted = df_res[df_res["Status_Workflow"] == "DISETUJUI / POSTED"]
    gl_rows = []
    for _, ak in df_coa.iterrows():
        kd = str(ak["Kode_Akun"])
        mut_d = float(df_posted[df_posted["Akun_Debit"].astype(str) == kd]["Nominal"].sum())
        mut_k = float(df_posted[df_posted["Akun_Kredit"].astype(str) == kd]["Nominal"].sum())
        net_awal = float(ak["Saldo_Awal_Debit"]) - float(ak["Saldo_Awal_Kredit"])
        net_akhir = net_awal + mut_d - mut_k
        gl_rows.append({
            "Kode_Akun": kd,
            "Nama_Akun": ak["Nama_Akun"],
            "Kategori": ak["Kategori"],
            "Saldo_Awal_Debit": float(ak["Saldo_Awal_Debit"]),
            "Saldo_Awal_Kredit": float(ak["Saldo_Awal_Kredit"]),
            "Mutasi_Debit": mut_d,
            "Mutasi_Kredit": mut_k,
            "Saldo_Akhir_Debit": net_akhir if net_akhir > 0 else 0.0,
            "Saldo_Akhir_Kredit": abs(net_akhir) if net_akhir < 0 else 0.0
        })

    return df_res, pd.DataFrame(gl_rows)
