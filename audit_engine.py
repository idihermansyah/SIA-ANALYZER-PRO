# ==============================================================================
# MODUL MESIN AUDIT SISTEM AKUNTANSI (audit_engine.py)
# Fokus: Pengujian 8 Kontrol Internal, Workflow Status & Pembukuan Buku Besar
# ==============================================================================
import pandas as pd  # Mengimpor Pandas untuk manipulasi tabel jurnal dan buku besar

ENGINE_VERSION = "3.2.0-GitHub-Streamlit-Ready"  # Versi mesin audit terstandar

COA_VALID = {
    "1101": ("Kas Bendahara Pengeluaran", "Aset", "Debit"),
    "1102": ("Bank Operasional", "Aset", "Debit"),
    "1103": ("Piutang PNBP / Tagihan", "Aset", "Debit"),
    "1201": ("Peralatan & Perlengkapan", "Aset", "Debit"),
    "2101": ("Utang Usaha Pihak Ketiga", "Liabilitas", "Kredit"),
    "3101": ("Ekuitas Dana Lancar", "Ekuitas", "Kredit"),
    "4101": ("Pendapatan Penerimaan Negara/PNBP", "Pendapatan", "Kredit"),
    "5101": ("Beban Operasional Lapangan", "Beban", "Debit"),
    "5102": ("Beban Penertiban & Hukum", "Beban", "Debit")
}

def proses_audit_dan_buku_besar(df_input, batas_nominal=50000000.0, jam_mulai="08:00", jam_selesai="17:00"):
    """Menjalankan 8 pengujian pengendalian internal dan menyusun Buku Besar dari jurnal POSTED."""
    df = df_input.copy()  # Menyalin DataFrame agar data asal tetap utuh
    for col_num in ["Nominal_Debit", "Nominal_Kredit", "Nominal_Transaksi", "Nominal_Dokumen_Dasar"]:
        if col_num in df.columns:
            df[col_num] = pd.to_numeric(df[col_num], errors="coerce").fillna(0.0)

    hitung_bukti = df["No_Dokumen_Bukti"].astype(str).value_counts()
    hasil_audit_list = []

    for _, row in df.iterrows():
        temuan = []
        nom_d = float(row.get("Nominal_Debit", 0.0))
        nom_k = float(row.get("Nominal_Kredit", 0.0))
        nom_tx = float(row.get("Nominal_Transaksi", nom_d))
        nom_dok = float(row.get("Nominal_Dokumen_Dasar", nom_tx))

        if abs(nom_d - nom_k) > 0.01 or nom_d <= 0:
            temuan.append(f"Jurnal Tidak Seimbang (Selisih Rp {abs(nom_d - nom_k):,.0f})")

        ak_d = str(row.get("Kode_Akun_Debit", "")).strip()
        ak_k = str(row.get("Kode_Akun_Kredit", "")).strip()
        if ak_d not in COA_VALID or ak_k not in COA_VALID:
            temuan.append(f"Kode Akun Tidak Terdaftar di COA ({ak_d}/{ak_k})")

        maker = str(row.get("Pembuat_Dokumen_Maker", "")).strip()
        approver = str(row.get("Pejabat_Penyetuju_Approver", "")).strip()
        if approver == "" or approver.lower() == "nan":
            temuan.append("Tanpa Otorisasi Approver (Kosong)")
        elif maker == approver:
            temuan.append(f"Benturan Pemisahan Tugas / SoD ({maker})")

        no_bukti = str(row.get("No_Dokumen_Bukti", "")).strip()
        if hitung_bukti.get(no_bukti, 0) > 1:
            temuan.append(f"Duplikasi Nomor Dokumen Bukti ({no_bukti})")

        tgl_tx = str(row.get("Tanggal_Kegiatan", "2026-01-01")).strip()
        if tgl_tx < "2026-01-01":
            temuan.append(f"Transaksi pada Periode Terkunci ({tgl_tx})")

        status_lamp = str(row.get("Status_Lampiran_Bukti", "")).strip()
        if abs(nom_tx - nom_dok) > 0.01 or "TERVERIFIKASI" not in status_lamp.upper():
            temuan.append("Selisih Nominal / Lampiran Dokumen Belum Terverifikasi")

        jam_tx = str(row.get("Waktu_Input", "09:00")).strip()
        if nom_tx > float(batas_nominal):
            temuan.append(f"Nominal Melebihi Ambang Batas (> Rp {batas_nominal:,.0f})")
        if jam_tx < jam_mulai or jam_tx > jam_selesai:
            temuan.append(f"Diinput di Luar Jam Kerja Normal ({jam_tx})")

        if len(temuan) == 0:
            status_wf = "DISETUJUI / POSTED"
            catatan = "Valid — Lolos 8 Pengujian Kontrol Internal"
        elif len(temuan) == 1 and "Tanpa Otorisasi" in temuan[0]:
            status_wf = "TERVALIDASI (MENUNGGU OTORISASI)"
            catatan = temuan[0]
        else:
            status_wf = "TERTANDA ANOMALI / DITOLAK"
            catatan = " | ".join(temuan)

        hasil_audit_list.append({"Status_Workflow": status_wf, "Jumlah_Temuan": len(temuan), "Catatan_Audit": catatan})

    df_res = pd.concat([df.reset_index(drop=True), pd.DataFrame(hasil_audit_list)], axis=1)
    df_posted = df_res[df_res["Status_Workflow"] == "DISETUJUI / POSTED"]
    gl_rows = []
    for kode, (nama, kat, normal) in COA_VALID.items():
        mut_d = df_posted.loc[df_posted["Kode_Akun_Debit"].astype(str) == kode, "Nominal_Debit"].sum()
        mut_k = df_posted.loc[df_posted["Kode_Akun_Kredit"].astype(str) == kode, "Nominal_Kredit"].sum()
        saldo_net = (mut_d - mut_k) if normal == "Debit" else (mut_k - mut_d)
        gl_rows.append({
            "Kode_Akun": kode, "Nama_Akun": nama, "Kategori": kat, "Saldo_Normal": normal,
            "Total_Mutasi_Debit": float(mut_d), "Total_Mutasi_Kredit": float(mut_k), "Saldo_Akhir_Net": float(saldo_net)
        })
    return df_res, pd.DataFrame(gl_rows)
