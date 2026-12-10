# ==============================================================================
# MODUL MESIN ANALISIS & AUDIT SISTEM AKUNTANSI (audit_engine.py)
# Arsitektur Modular: Kode ini dapat diperbarui tanpa menyentuh data_storage/
# ==============================================================================
import pandas as pd

ENGINE_VERSION = "1.0.0"
COA_AKTIF_DEFAULT = {"1101", "1102", "1103", "1201", "2101", "3101", "4101", "5101", "5102", "5103"}

def proses_audit_dan_buku_besar(df_transaksi, batas_nominal=50000000, jam_mulai="08:00", jam_selesai="17:00"):
    """Menjalankan validasi integritas jurnal, document matching, 7 kontrol SOP & Buku Besar."""
    df = df_transaksi.copy()
    if 'Nominal_Debit' not in df.columns:
        df['Nominal_Debit'] = df['Nominal_Transaksi']
    if 'Nominal_Kredit' not in df.columns:
        df['Nominal_Kredit'] = df['Nominal_Transaksi']
    if 'Nominal_Dokumen_Dasar' not in df.columns:
        df['Nominal_Dokumen_Dasar'] = df['Nominal_Transaksi']
    if 'Tanggal_Dokumen_Dasar' not in df.columns:
        df['Tanggal_Dokumen_Dasar'] = df['Tanggal_Kegiatan']
    if 'Status_Lampiran_Bukti' not in df.columns:
        df['Status_Lampiran_Bukti'] = "TERVERIFIKASI (PDF/SCAN)"

    frek_bukti = df['No_Dokumen_Bukti'].astype(str).str.strip().value_counts().to_dict()
    list_selisih, list_validasi_impor, jml_temuan, list_risiko, list_catatan, list_status = [], [], [], [], [], []
    
    for _, row in df.iterrows():
        temuan = []
        risiko = "RENDAH"
        validasi_imp = "VALID (SIAP POSTING)"
        
        nom_d = float(row.get('Nominal_Debit', row.get('Nominal_Transaksi', 0)))
        nom_k = float(row.get('Nominal_Kredit', row.get('Nominal_Transaksi', 0)))
        selisih_dk = nom_d - nom_k
        ak_d = str(row.get('Kode_Akun_Debit', '')).strip()
        ak_k = str(row.get('Kode_Akun_Kredit', '')).strip()
        maker = str(row.get('Pembuat_Dokumen_Maker', '')).strip()
        approver = str(row.get('Pejabat_Penyetuju_Approver', '')).strip()
        if approver.lower() == 'nan':
            approver = ''
        no_bukti = str(row.get('No_Dokumen_Bukti', '')).strip()
        tgl = str(row.get('Tanggal_Kegiatan', '')).strip()
        tgl_dok = str(row.get('Tanggal_Dokumen_Dasar', tgl)).strip()
        nom_dok = float(row.get('Nominal_Dokumen_Dasar', nom_d))
        lampiran = str(row.get('Status_Lampiran_Bukti', '')).strip()
        waktu = str(row.get('Waktu_Input', '09:00')).strip()
        
        if abs(selisih_dk) > 0.01:
            temuan.append(f"Jurnal Tidak Seimbang (Selisih Rp {selisih_dk:,.0f})")
            risiko = "TINGGI"
            validasi_imp = "DITOLAK (UNBALANCED)"
        if ak_d not in COA_AKTIF_DEFAULT or ak_k not in COA_AKTIF_DEFAULT:
            temuan.append("Kode Akun Tidak Terdaftar / Nonaktif di COA")
            risiko = "TINGGI"
            validasi_imp = "DITOLAK (COA INVALID)"
        if not approver:
            temuan.append("Tanpa Otorisasi Approver")
            risiko = "TINGGI"
            if validasi_imp == "VALID (SIAP POSTING)":
                validasi_imp = "PERLU PERBAIKAN"
        elif maker == approver:
            temuan.append("Pelanggaran SoD (Maker = Approver)")
            risiko = "TINGGI"
            validasi_imp = "DITOLAK (BENTURAN SOD)"
        if frek_bukti.get(no_bukti, 0) > 1:
            temuan.append(f"Duplikasi No. Bukti ({no_bukti})")
            risiko = "TINGGI"
            validasi_imp = "DITOLAK (DUPLIKAT)"
        if tgl.startswith("2025-12"):
            temuan.append("Periode Terkunci (2025-12)")
            risiko = "TINGGI"
            validasi_imp = "DITOLAK (PERIODE TERKUNCI)"
        if abs(nom_d - nom_dok) > 0.01 or tgl != tgl_dok or "BELUM" in lampiran.upper():
            temuan.append("Document Matching: Selisih Nominal/Tanggal atau Tanpa Lampiran")
            if risiko != "TINGGI":
                risiko = "SEDANG"
            if validasi_imp == "VALID (SIAP POSTING)":
                validasi_imp = "PERLU PERBAIKAN"
        if nom_d > batas_nominal:
            temuan.append("High-Value Outlier")
            if risiko != "TINGGI":
                risiko = "SEDANG"
        if waktu < jam_mulai or waktu > jam_selesai:
            temuan.append(f"Di Luar Jam Kerja ({waktu})")
            if risiko != "TINGGI":
                risiko = "SEDANG"
                
        status = "TERTANDA ANOMALI / DITOLAK" if risiko == "TINGGI" else (
            "DISETUJUI / POSTED (CATATAN AUDIT)" if risiko == "SEDANG" else "DISETUJUI / POSTED"
        )
        list_selisih.append(selisih_dk)
        list_validasi_impor.append(validasi_imp)
        jml_temuan.append(len(temuan))
        list_risiko.append(risiko)
        list_catatan.append("; ".join(temuan) if temuan else "Lolos Seluruh Uji Integritas & SOP")
        list_status.append(status)
        
    df['Selisih_Debit_Kredit'] = list_selisih
    df['Status_Validasi_Impor'] = list_validasi_impor
    df['Jumlah_Temuan'] = jml_temuan
    df['Tingkat_Risiko'] = list_risiko
    df['Catatan_Audit_SIA'] = list_catatan
    df['Status_Workflow'] = list_status
    return df
