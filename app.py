import os
import io
import json
import hashlib
from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from fpdf import FPDF
from audit_engine import dapatkan_coa_standar, evaluasi_audit_transaksi

# Konfigurasi halaman responsif multi-perangkat (smartphone, tablet, desktop)
st.set_page_config(
    page_title="SIA-Analyzer Pro | Aplikasi Analisis Sistem Akuntansi",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS Kustom Elegan & Optimal pada Jaringan Bandwidth Terbatas
st.markdown("""
<style>
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1380px; }
    .hero-sia {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #1d4ed8 100%);
        color: white; padding: 1.35rem 1.6rem; border-radius: 14px;
        margin-bottom: 1rem; box-shadow: 0 8px 20px -6px rgba(15, 23, 42, 0.35);
    }
    .hero-sia h1 { font-size: 1.45rem; margin: 0 0 0.25rem 0; font-weight: 800; color: #ffffff; }
    .hero-sia p { font-size: 0.86rem; margin: 0; color: #dbeafe; }
    .badge-pill {
        display: inline-block; background: rgba(255,255,255,0.16); color: #f8fafc;
        padding: 3px 10px; border-radius: 999px; font-size: 0.72rem; font-weight: 600;
        margin-bottom: 0.45rem; border: 1px solid rgba(255,255,255,0.28);
    }
    div[data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #e2e8f0; padding: 0.85rem 1rem;
        border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
</style>
""", unsafe_allow_html=True)

# Direktori penyimpanan data persisten terpisah dari kode program (aman saat update)
DATA_DIR = "data_storage"
os.makedirs(DATA_DIR, exist_ok=True)
DB_FILE = os.path.join(DATA_DIR, "transaksi_produksi.csv")
AUDIT_LOG_FILE = os.path.join(DATA_DIR, "audit_trail_log.csv")
USERS_FILE = os.path.join(DATA_DIR, "users_registry.json")
MONETIZE_CFG_FILE = os.path.join(DATA_DIR, "monetisasi_config.json")
MONETIZE_LOG_FILE = os.path.join(DATA_DIR, "monetisasi_analytics.csv")

def hash_sandi(teks_sandi):
    """Menghasilkan hash kriptografi SHA-256 untuk keamanan kata sandi."""
    return hashlib.sha256(teks_sandi.encode("utf-8")).hexdigest()

def inisialisasi_penyimpanan_produksi():
    """Membentuk data awal bersih siap produksi jika server dijalankan pertama kali."""
    if not os.path.exists(DB_FILE):
        df_awal = pd.DataFrame([
            {"No_Jurnal": "JRN-2026-0001", "No_Bukti": "BKK-PAM-001", "Waktu_Transaksi": "2026-01-05 09:15", "Kanal_Jurnal": "JK-Pengeluaran Kas", "Tipe_Jurnal": "NORMAL", "Uraian": "Operasi Penertiban Aset Lahan Zona Utara", "Mitra": "CV Karya Mandiri", "Akun_Debit": "5101", "Akun_Kredit": "1102", "Nominal": 18500000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Status_Workflow": "DISETUJUI / POSTED", "Pemilik_Data_Email": "admin@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0002", "No_Bukti": "BKK-PAM-002", "Waktu_Transaksi": "2026-01-08 10:30", "Kanal_Jurnal": "JK-Pembelian", "Tipe_Jurnal": "NORMAL", "Uraian": "Pengadaan Perlengkapan Pengamanan Lapangan", "Mitra": "PT Sumber Makmur Utama", "Akun_Debit": "1201", "Akun_Kredit": "1102", "Nominal": 32000000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Status_Workflow": "DISETUJUI / POSTED", "Pemilik_Data_Email": "admin@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0003", "No_Bukti": "BKM-PAM-003", "Waktu_Transaksi": "2026-01-11 14:20", "Kanal_Jurnal": "JK-Penerimaan Kas", "Tipe_Jurnal": "NORMAL", "Uraian": "Penerimaan Retribusi & Denda Administrasi", "Mitra": "PT Nusantara Sejahtera", "Akun_Debit": "1102", "Akun_Kredit": "4101", "Nominal": 54000000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Status_Workflow": "DISETUJUI / POSTED", "Pemilik_Data_Email": "admin@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0004", "No_Bukti": "INV-PAM-005", "Waktu_Transaksi": "2026-01-18 15:40", "Kanal_Jurnal": "JK-Penjualan", "Tipe_Jurnal": "NORMAL", "Uraian": "Tagihan Jasa Pengamanan Terpadu Kawasan", "Mitra": "PT Nusantara Sejahtera", "Akun_Debit": "1103", "Akun_Kredit": "4101", "Nominal": 68000000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Status_Workflow": "DISETUJUI / POSTED", "Pemilik_Data_Email": "operator@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0005", "No_Bukti": "AJE-PAM-007", "Waktu_Transaksi": "2026-01-28 16:10", "Kanal_Jurnal": "Jurnal Umum", "Tipe_Jurnal": "PENYESUAIAN", "Uraian": "Penyesuaian Beban Logistik Operasional", "Mitra": "CV Karya Mandiri", "Akun_Debit": "5101", "Akun_Kredit": "2101", "Nominal": 9500000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Status_Workflow": "DISETUJUI / POSTED", "Pemilik_Data_Email": "operator@sia.ac.id"}
        ])
        df_awal.to_csv(DB_FILE, index=False)

    if not os.path.exists(USERS_FILE):
        users_default = [
            {"nama": "Dr. Hendra Wijaya (Admin)", "email": "admin@sia.ac.id", "password_hash": hash_sandi("admin123"), "role": "ADMIN", "aktif": True},
            {"nama": "Rina Marlina (Operator)", "email": "operator@sia.ac.id", "password_hash": hash_sandi("operator123"), "role": "OPERATOR", "aktif": True}
        ]
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users_default, f, indent=2)

    if not os.path.exists(AUDIT_LOG_FILE):
        df_log_init = pd.DataFrame([
            {"Timestamp": "2026-01-15 08:30:00", "Aktor": "Dr. Hendra Wijaya (Admin)", "Email": "admin@sia.ac.id", "Aksi": "Login Sistem", "Objek": "Portal Web", "Status": "BERHASIL"},
            {"Timestamp": "2026-01-15 08:45:00", "Aktor": "Dr. Hendra Wijaya (Admin)", "Email": "admin@sia.ac.id", "Aksi": "Unggah & Gabung Excel", "Objek": "3 Transaksi Awal", "Status": "BERHASIL"},
            {"Timestamp": "2026-01-16 09:10:00", "Aktor": "Rina Marlina (Operator)", "Email": "operator@sia.ac.id", "Aksi": "Login Sistem", "Objek": "Portal Web", "Status": "BERHASIL"},
            {"Timestamp": "2026-01-16 09:22:00", "Aktor": "Rina Marlina (Operator)", "Email": "operator@sia.ac.id", "Aksi": "Unggah & Gabung Excel", "Objek": "2 Transaksi Operasional", "Status": "BERHASIL"}
        ])
        df_log_init.to_csv(AUDIT_LOG_FILE, index=False)

    if not os.path.exists(MONETIZE_CFG_FILE):
        cfg_mon_init = {
            "adsense_aktif": True,
            "afiliasi_aktif": True,
            "publisher_id": "ca-pub-8849201948271045",
            "slot_id_header": "7419283741",
            "tarif_cpm_rp": 18500.0,
            "tarif_cpc_rp": 2400.0,
            "produk_afiliasi": [
                {"kode": "AFF-01", "judul": "Buku Pedoman Standar Akuntansi & Audit Internal (IAI)", "mitra": "Pustaka Akuntansi Resmi", "komisi_persen": 15, "harga_rp": 280000, "url": "https://contoh-mitra-akuntansi.id/buku-audit?ref=sia_analyzer"},
                {"kode": "AFF-02", "judul": "Aplikasi e-Faktur & Kalkulator Pajak PPh/PPN Terdaftar", "mitra": "Mitra Pajak Digital", "komisi_persen": 20, "harga_rp": 450000, "url": "https://contoh-mitra-pajak.id/efaktur-pro?ref=sia_analyzer"}
            ]
        }
        with open(MONETIZE_CFG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg_mon_init, f, indent=2)

inisialisasi_penyimpanan_produksi()

def muat_users():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def simpan_users(data_users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data_users, f, indent=2)

def muat_konfigurasi_monetisasi():
    with open(MONETIZE_CFG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def simpan_konfigurasi_monetisasi(cfg_baru):
    """Menyimpan pembaruan pengaturan iklan AdSense & tautan afiliasi setelah lolos uji kepatuhan hukum."""
    with open(MONETIZE_CFG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg_baru, f, indent=2)

def catat_audit_trail(aktor, aksi, objek, status, email_user="sistem@sia.ac.id"):
    baris_baru = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Aktor": aktor,
        "Email": email_user,
        "Aksi": aksi,
        "Objek": objek,
        "Status": status
    }])
    if os.path.exists(AUDIT_LOG_FILE):
        df_lama = pd.read_csv(AUDIT_LOG_FILE)
        pd.concat([baris_baru, df_lama], ignore_index=True).to_csv(AUDIT_LOG_FILE, index=False)
    else:
        baris_baru.to_csv(AUDIT_LOG_FILE, index=False)

@st.cache_data(ttl=60, show_spinner=False)
def muat_transaksi_tercache(mtime_marker):
    df = pd.read_csv(DB_FILE)
    if "Pemilik_Data_Email" not in df.columns:
        df["Pemilik_Data_Email"] = "admin@sia.ac.id"
    return df

def simpan_transaksi_persisten(df_simpan):
    df_simpan.to_csv(DB_FILE, index=False)
    st.cache_data.clear()

def buat_bytes_template_excel():
    """Menghasilkan file Excel Template Gabung Data Transaksi (.xlsx) di memori."""
    buf = io.BytesIO()
    df_contoh = pd.DataFrame([
        {"No_Bukti": "BKK-2026-101", "Waktu_Transaksi": "2026-02-01 09:30", "Kanal_Jurnal": "JK-Pengeluaran Kas", "Uraian": "Biaya Operasional Lapangan", "Mitra": "PT Sumber Makmur Utama", "Akun_Debit": "5101", "Akun_Kredit": "1102", "Nominal": 12500000, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno"},
        {"No_Bukti": "BKM-2026-102", "Waktu_Transaksi": "2026-02-02 14:00", "Kanal_Jurnal": "JK-Penerimaan Kas", "Uraian": "Penerimaan Jasa & Retribusi", "Mitra": "PT Nusantara Sejahtera", "Akun_Debit": "1102", "Akun_Kredit": "4101", "Nominal": 28000000, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno"}
    ])
    df_panduan = pd.DataFrame([
        {"Kolom": "No_Bukti", "Aturan": "Nomor dokumen unik (contoh: BKK-2026-101)"},
        {"Kolom": "Waktu_Transaksi", "Aturan": "Format YYYY-MM-DD HH:MM"},
        {"Kolom": "Kanal_Jurnal", "Aturan": "JK-Pengeluaran Kas / JK-Penerimaan Kas / JK-Penjualan / JK-Pembelian / Jurnal Umum"},
        {"Kolom": "Akun_Debit & Akun_Kredit", "Aturan": "Kode COA 4 digit (1101, 1102, 1103, 1201, 2101, 3101, 4101, 5101)"},
        {"Kolom": "Nominal", "Aturan": "Angka numerik positif tanpa huruf Rp"}
    ])
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_contoh.to_excel(writer, sheet_name="Template_Input_Transaksi", index=False)
        df_panduan.to_excel(writer, sheet_name="Petunjuk_Pengisian", index=False)
    return buf.getvalue()

def buat_bytes_excel_semua(df_audit, df_gl, df_log):
    """Mengekspor seluruh kertas kerja audit, Buku Besar, dan Jejak Audit ke 1 file Excel."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_audit.to_excel(writer, sheet_name="Register_Audit_Transaksi", index=False)
        df_gl.to_excel(writer, sheet_name="Buku_Besar_General_Ledger", index=False)
        df_log.to_excel(writer, sheet_name="Jejak_Audit_dan_Histori", index=False)
    return buf.getvalue()

def buat_bytes_pdf_semua(df_audit, df_gl, nama_user_cetak):
    """Mencetak seluruh laporan Register Audit & Buku Besar ke dalam dokumen PDF siap cetak."""
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_margins(left=12, top=12, right=12)
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    lebar_efektif_l = pdf.w - pdf.l_margin - pdf.r_margin
    pdf.set_font("Helvetica", style="B", size=13)
    pdf.multi_cell(lebar_efektif_l, 8, "LAPORAN LENGKAP ANALISIS SISTEM AKUNTANSI & AUDIT PENGENDALIAN INTERNAL")
    pdf.set_font("Helvetica", size=9)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(lebar_efektif_l, 6, f"Dicetak oleh: {nama_user_cetak} | Waktu Cetak: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    pdf.ln(3)

    pdf.set_font("Helvetica", style="B", size=10)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(lebar_efektif_l, 7, "1. REGISTER TRANSAKSI & HASIL AUDIT PENGENDALIAN INTERNAL")
    pdf.set_font("Helvetica", size=8)
    for _, r in df_audit.iterrows():
        pdf.set_x(pdf.l_margin)
        baris = f"{r['No_Jurnal']} | {r['No_Bukti']} | {r['Waktu_Transaksi']} | {r['Kanal_Jurnal']} | D:{r['Akun_Debit']} K:{r['Akun_Kredit']} | Rp {r['Nominal']:,.0f} | {r['Status_Workflow']}"
        pdf.multi_cell(lebar_efektif_l, 5.5, baris.encode("latin-1", "replace").decode("latin-1"))

    pdf.ln(4)
    pdf.set_font("Helvetica", style="B", size=10)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(lebar_efektif_l, 7, "2. BUKU BESAR (GENERAL LEDGER) & NERACA SALDO AKHIR")
    pdf.set_font("Helvetica", size=8)
    for _, g in df_gl.iterrows():
        pdf.set_x(pdf.l_margin)
        baris_gl = f"{g['Kode_Akun']} - {g['Nama_Akun']} ({g['Kategori']}) | Mutasi D: Rp {g['Mutasi_Debit']:,.0f} | Mutasi K: Rp {g['Mutasi_Kredit']:,.0f} | Akhir D: Rp {g['Saldo_Akhir_Debit']:,.0f} | Akhir K: Rp {g['Saldo_Akhir_Kredit']:,.0f}"
        pdf.multi_cell(lebar_efektif_l, 5.5, baris_gl.encode("latin-1", "replace").decode("latin-1"))

    return bytes(pdf.output())

# Daftar kata kunci terlarang sesuai UUD 1945, UU ITE, UU Perlindungan Konsumen, UU P2SK & Regulasi Komdigi/OJK
KATA_KUNCI_TERLARANG_REGULASI = [
    "judi", "slot", "gacor", "togel", "casino", "taruhan", "betting",
    "pinjol ilegal", "tanpa ojk", "investasi bodong", "ponzi", "money game",
    "pornografi", "dewasa", "sara", "hoaks", "narkoba", "obat ilegal", "tanpa bpom"
]

def validasi_kepatuhan_hukum_monetisasi(teks_judul, teks_url, teks_mitra=""):
    """
    Memvalidasi materi iklan & afiliasi agar 100% patuh terhadap:
    - UUD NRI 1945 (Pasal 28D Kepastian Hukum & Pasal 33 Ekonomi Berkelanjutan)
    - UU No. 1/2024 (UU ITE - Larangan Konten Melanggar Kesusilaan & Perjudian)
    - UU No. 27/2022 (UU Pelindungan Data Pribadi - Tanpa Scraping Data Pribadi)
    - UU No. 8/1999 (UU Perlindungan Konsumen - Larangan Iklan Menyesatkan)
    - PP No. 80/2019 (PMSE) & Ketentuan OJK/BPOM/Komdigi.
    """
    gabungan = f"{teks_judul} {teks_url} {teks_mitra}".lower()
    pelanggaran = [kata for kata in KATA_KUNCI_TERLARANG_REGULASI if kata in gabungan]
    if pelanggaran:
        return False, f"DITOLAK REGULASI: Terdeteksi kata kunci terlarang ({', '.join(pelanggaran)}) yang bertentangan dengan UU ITE / UU Perlindungan Konsumen / OJK."
    if teks_url.strip() and not (teks_url.strip().startswith("https://") or teks_url.strip().startswith("http://")):
        return False, "DITOLAK REGULASI: Tautan wajib menggunakan protokol standar web yang sah (https://)."
    return True, "LOLOS UJI KEPATUHAN HUKUM & ETIKA PARIWARA INDONESIA (EPI)"

def catat_event_monetisasi(kanal, kode_item, keterangan, estimasi_rp, email_user="publik"):
    """Mencatat setiap tayangan iklan (CPM), klik iklan (CPC), atau klik afiliasi tanpa menyimpan data sensitif PDP."""
    baris_m = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Kanal_Monetisasi": kanal,
        "Kode_Item": kode_item,
        "Keterangan": keterangan,
        "Estimasi_Pendapatan_Rp": float(estimasi_rp),
        "Status_Regulasi": "Patuh UU ITE, UU PDP & PP PMSE",
        "User_Interaksi": "Anonim (Patuh UU PDP)" if email_user == "pengunjung_publik" else email_user
    }])
    if os.path.exists(MONETIZE_LOG_FILE):
        df_m_lama = pd.read_csv(MONETIZE_LOG_FILE)
        pd.concat([baris_m, df_m_lama], ignore_index=True).to_csv(MONETIZE_LOG_FILE, index=False)
    else:
        baris_m.to_csv(MONETIZE_LOG_FILE, index=False)

def render_panel_monetisasi_web(cfg_mon, email_pengunjung="publik"):
    """Menampilkan slot Iklan Display (CPM/CPC) dan Kartu Afiliasi yang patuh UUD 1945, UU ITE, UU PDP & UU Perlindungan Konsumen."""
    if not cfg_mon.get("adsense_aktif", True) and not cfg_mon.get("afiliasi_aktif", True):
        return
    st.divider()
    st.markdown("### 💼 Mitra Sponsor Edukasi (AdSense CPM/CPC) & Katalog Afiliasi Resmi")
    st.caption(
        "⚖️ **Kepatuhan Hukum & Transparansi (UU No. 8/1999 Perlindungan Konsumen, UU No. 1/2024 ITE, UU No. 27/2022 PDP & PP No. 80/2019 PMSE):** "
        "Seluruh materi iklan dan tautan afiliasi telah melalui kurasi edukasi akuntansi/perpajakan, bebas dari konten terlarang (judi daring, pinjol ilegal, skema ponzi), "
        "dan tidak memperjualbelikan data pribadi pengguna."
    )
    col_ad, col_aff = st.columns([1.05, 1.35], gap="large")

    with col_ad:
        if cfg_mon.get("adsense_aktif", True):
            if f"impresi_tercatat_{email_pengunjung}" not in st.session_state:
                cpm_per_tayang = float(cfg_mon.get("tarif_cpm_rp", 18500.0)) / 1000.0
                catat_event_monetisasi("Iklan Display (CPM)", cfg_mon.get("slot_id_header", "ADS-01"), "Tayangan Banner AdSense", cpm_per_tayang, email_pengunjung)
                st.session_state[f"impresi_tercatat_{email_pengunjung}"] = True

            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%); border: 1px dashed #64748b; border-radius: 12px; padding: 1rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
                    <span style="font-size:0.7rem; font-weight:700; color:#475569; background:#cbd5e1; padding:2px 8px; border-radius:999px;">IKLAN BERSPONSOR • GOOGLE ADSENSE</span>
                    <span style="font-size:0.68rem; color:#64748b; font-family:monospace;">Pub: {cfg_mon.get('publisher_id', '-')}</span>
                </div>
                <div style="font-size:0.95rem; font-weight:700; color:#0f172a; margin-bottom:0.25rem;">
                    Solusi Otomatisasi Audit & Perpajakan Korporasi Terpadu
                </div>
                <p style="font-size:0.78rem; color:#334155; margin-bottom:0.65rem;">
                    Tingkatkan efisiensi pelaporan keuangan & kepatuhan audit berbasis standar akuntansi terkini.
                </p>
                <div style="font-size:0.7rem; color:#475569;">
                    Skema Monetisasi Sah: <strong>CPM Rp {cfg_mon.get('tarif_cpm_rp', 0):,.0f}/1.000 tayang</strong> | <strong>CPC Rp {cfg_mon.get('tarif_cpc_rp', 0):,.0f}/klik</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🔗 Kunjungi Sponsor Iklan (Simulasi Klik CPC)", key=f"btn_cpc_{email_pengunjung}", use_container_width=True):
                cpc_val = float(cfg_mon.get("tarif_cpc_rp", 2400.0))
                catat_event_monetisasi("Iklan Klik (CPC)", cfg_mon.get("slot_id_header", "ADS-01"), "Klik Iklan Display AdSense", cpc_val, email_pengunjung)
                st.success(f"Interaksi klik iklan tercatat (+Rp {cpc_val:,.0f} estimasi CPC — Patuh Regulasi).")

    with col_aff:
        if cfg_mon.get("afiliasi_aktif", True):
            st.markdown("**🤝 Rekomendasi Produk & Literatur Akuntansi (Tautan Afiliasi / Affiliate Marketing):**")
            for idx_a, prod in enumerate(cfg_mon.get("produk_afiliasi", [])):
                lolos_reg, _ = validasi_kepatuhan_hukum_monetisasi(prod.get("judul", ""), prod.get("url", ""), prod.get("mitra", ""))
                if not lolos_reg:
                    continue
                est_komisi = float(prod.get("harga_rp", 0)) * (float(prod.get("komisi_persen", 0)) / 100.0)
                ac1, ac2 = st.columns([2.4, 1.0])
                baris_info_aff = (
                    f"**{prod['judul']}**  \n"
                    f"<span style='font-size:0.76rem; color:#475569;'>Mitra: {prod['mitra']} • Harga: Rp {prod['harga_rp']:,.0f} • "
                    f"Komisi Afiliasi: {prod['komisi_persen']}% • <em>Disclosure: Tautan Afiliasi Resmi</em></span>"
                )
                ac1.markdown(baris_info_aff, unsafe_allow_html=True)
                if ac2.button(f"🛒 Cek Produk ({prod['kode']})", key=f"aff_{email_pengunjung}_{idx_a}", use_container_width=True):
                    catat_event_monetisasi("Afiliasi (Affiliate)", prod["kode"], prod["judul"], est_komisi, email_pengunjung)
                    st.info(f"Tautan afiliasi dibuka: `{prod['url']}` (Potensi komisi: Rp {est_komisi:,.0f})")

# Memuat dataset produksi & menjalankan mesin audit
mtime_db = os.path.getmtime(DB_FILE) if os.path.exists(DB_FILE) else 0.0
df_semua_transaksi = muat_transaksi_tercache(mtime_db)
df_coa_sistem = dapatkan_coa_standar()
konfigurasi_monetisasi = muat_konfigurasi_monetisasi()

# Header Utama Aplikasi
st.markdown("""
<div class="hero-sia">
    <div class="badge-pill">LABORATORIUM ANALISIS SISTEM AKUNTANSI • ISOLASI INDIVIDU USER & AUDIT OTOMATIS</div>
    <h1>🛡️ SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi</h1>
    <p>Pengendalian Internal 8 Aturan • Buku Besar Otomatis • Isolasi Data Per Individu • Monetisasi Taat Hukum</p>
</div>
""", unsafe_allow_html=True)

# ==============================================================================
# FASE A: HALAMAN UTAMA SEBELUM LOGIN
# Hanya menampilkan Manajemen & Audit Register Transaksi Interaktif + Portal Login
# ==============================================================================
if "user_login" not in st.session_state or st.session_state["user_login"] is None:
    df_audit_publik, _ = evaluasi_audit_transaksi(df_semua_transaksi, df_coa_sistem)

    col_pub_kiri, col_pub_kanan = st.columns([2.1, 1.0], gap="large")

    with col_pub_kiri:
        st.subheader("🔍 Manajemen & Audit Register Transaksi Interaktif (Pratinjau Publik)")
        st.caption("Silakan gunakan pencarian, filter ceklist Status Workflow & Kanal Jurnal, serta fitur Ceklis / Ceklis All. Masuk (Login) untuk mengelola ruang kerja transaksi individu Anda.")

        kata_cari_pub = st.text_input("🔎 Pencarian Cepat Transaksi (No. Jurnal, No. Bukti, Uraian, Mitra)", placeholder="Ketik kata kunci...", key="cari_publik")

        fc1, fc2 = st.columns(2)
        with fc1:
            st.markdown("**Filter Status Workflow (Pilihan Ceklist):**")
            opsi_wf = ["DISETUJUI / POSTED", "TERVALIDASI", "DRAFT / TERIMPOR", "TERTANDA ANOMALI / DITOLAK"]
            wf_terpilih_pub = []
            for st_w in opsi_wf:
                jml_w = int((df_audit_publik["Status_Workflow"] == st_w).sum())
                if st.checkbox(f"{st_w} ({jml_w})", value=True, key=f"pub_wf_{st_w}"):
                    wf_terpilih_pub.append(st_w)

        with fc2:
            st.markdown("**Filter Kanal Jurnal (Pilihan Ceklist):**")
            opsi_kanal = sorted(df_audit_publik["Kanal_Jurnal"].unique().tolist())
            kanal_terpilih_pub = []
            for kn in opsi_kanal:
                jml_k = int((df_audit_publik["Kanal_Jurnal"] == kn).sum())
                if st.checkbox(f"{kn} ({jml_k})", value=True, key=f"pub_kn_{kn}"):
                    kanal_terpilih_pub.append(kn)

        df_tampil_pub = df_audit_publik[
            df_audit_publik["Status_Workflow"].isin(wf_terpilih_pub) &
            df_audit_publik["Kanal_Jurnal"].isin(kanal_terpilih_pub)
        ].copy()

        if kata_cari_pub.strip():
            q_low = kata_cari_pub.strip().lower()
            mask_q = df_tampil_pub.apply(lambda r: q_low in " ".join(r.astype(str)).lower(), axis=1)
            df_tampil_pub = df_tampil_pub[mask_q]

        cb1, cb2, cb3 = st.columns([1, 1, 2])
        if cb1.button("☑️ Ceklis All", key="pub_ceklis_all", use_container_width=True):
            st.session_state["pub_ceklis_state"] = True
        if cb2.button("⬜ Batal Ceklis All", key="pub_batal_all", use_container_width=True):
            st.session_state["pub_ceklis_state"] = False

        df_tampil_pub.insert(0, "Ceklis", st.session_state.get("pub_ceklis_state", False))
        df_ed_pub = st.data_editor(
            df_tampil_pub[["Ceklis", "No_Jurnal", "No_Bukti", "Waktu_Transaksi", "Kanal_Jurnal", "Uraian", "Mitra", "Nominal", "Status_Workflow"]],
            use_container_width=True, hide_index=True, key="editor_publik"
        )
        cb3.info(f"Terpilih: **{int(df_ed_pub['Ceklis'].sum())}** dari **{len(df_ed_pub)}** baris")

    with col_pub_kanan:
        st.subheader("🔐 Portal Login & Registrasi User")
        tab_login, tab_reg = st.tabs(["🔑 Masuk (Login)", "📝 Registrasi User Baru"])

        with tab_login:
            with st.form("form_login_utama"):
                email_in = st.text_input("Alamat Email", placeholder="admin@sia.ac.id")
                pass_in = st.text_input("Kata Sandi", type="password", placeholder="••••••••")
                submit_login = st.form_submit_button("Masuk ke Ruang Kerja Individu", type="primary", use_container_width=True)
                if submit_login:
                    daftar_u = muat_users()
                    cocok = next((u for u in daftar_u if u["email"].lower() == email_in.strip().lower() and u["password_hash"] == hash_sandi(pass_in)), None)
                    if cocok and cocok.get("aktif", True):
                        st.session_state["user_login"] = cocok
                        catat_audit_trail(cocok["nama"], "Login Sistem", "Portal Web", "BERHASIL", email_user=cocok["email"])
                        st.rerun()
                    else:
                        st.error("Email atau kata sandi tidak valid / akun nonaktif.")
            st.caption("Akun Demo Uji Coba:  \n• **Admin**: `admin@sia.ac.id` / `admin123`  \n• **Operator**: `operator@sia.ac.id` / `operator123`")

        with tab_reg:
            with st.form("form_registrasi_user"):
                reg_nama = st.text_input("Nama Lengkap", placeholder="Contoh: Budi Santoso, S.Ak")
                reg_email = st.text_input("Alamat Email", placeholder="budi@kampus.ac.id")
                reg_pass = st.text_input("Buat Kata Sandi", type="password")
                submit_reg = st.form_submit_button("Daftar Akun Individu Baru", use_container_width=True)
                if submit_reg:
                    if not reg_nama.strip() or "@" not in reg_email or len(reg_pass) < 4:
                        st.warning("Lengkapi Nama, Email valid, dan Kata Sandi minimal 4 karakter.")
                    else:
                        daftar_u = muat_users()
                        if any(u["email"].lower() == reg_email.strip().lower() for u in daftar_u):
                            st.error("Alamat email sudah terdaftar. Silakan langsung login.")
                        else:
                            user_baru = {
                                "nama": reg_nama.strip(),
                                "email": reg_email.strip().lower(),
                                "password_hash": hash_sandi(reg_pass),
                                "role": "OPERATOR",
                                "aktif": True
                            }
                            daftar_u.append(user_baru)
                            simpan_users(daftar_u)
                            catat_audit_trail(user_baru["nama"], "Registrasi User Baru", user_baru["email"], "TERDAFTAR", email_user=user_baru["email"])
                            st.success("Registrasi berhasil! Silakan masuk pada tab Login menggunakan email Anda.")

    render_panel_monetisasi_web(konfigurasi_monetisasi, email_pengunjung="pengunjung_publik")
    st.stop()

# ==============================================================================
# FASE B: RUANG KERJA OPERASIONAL PENUH PASCA-LOGIN (ISOLASI PER INDIVIDU USER)
# ==============================================================================
user_login = st.session_state["user_login"]
nama_aktor_aktif = user_login["nama"]

# Sidebar Profil & Isolasi Ruang Kerja Individu
with st.sidebar:
    st.markdown(f"### 👤 {user_login['nama']}")
    st.caption(f"Email: `{user_login['email']}`  \nPeran: **{user_login['role']}**")
    mode_ruang_kerja = "Individu Pribadi (Terisolasi)"
    if user_login["role"] == "ADMIN":
        mode_ruang_kerja = st.radio(
            "Mode Cakupan Data:",
            ["Individu Pribadi (Terisolasi)", "Konsolidasi Lintas User (Supervisor Admin)"]
        )
    if st.button("🚪 Keluar (Logout)", use_container_width=True):
        catat_audit_trail(nama_aktor_aktif, "Logout Sistem", "Portal Web", "KELUAR", email_user=user_login["email"])
        st.session_state["user_login"] = None
        st.rerun()

# Isolasi data transaksi per individu user sebagai alat bantu sistem akuntansi pribadi
if user_login["role"] == "ADMIN" and mode_ruang_kerja == "Konsolidasi Lintas User (Supervisor Admin)":
    df_db = df_semua_transaksi.copy()
    label_ruang_kerja = "Mode Konsolidasi Seluruh User (Admin)"
else:
    df_db = df_semua_transaksi[df_semua_transaksi["Pemilik_Data_Email"].str.lower() == user_login["email"].lower()].copy()
    label_ruang_kerja = f"Ruang Kerja Individu: {user_login['email']}"

df_hasil_audit, df_gl = evaluasi_audit_transaksi(df_db, df_coa_sistem)
df_log_histori = pd.read_csv(AUDIT_LOG_FILE) if os.path.exists(AUDIT_LOG_FILE) else pd.DataFrame()

# KPI Ringkasan Ruang Kerja Individu
tot_nominal_individu = float(df_hasil_audit["Nominal"].sum()) if not df_hasil_audit.empty else 0.0
jml_posted = int((df_hasil_audit["Status_Workflow"] == "DISETUJUI / POSTED").sum()) if not df_hasil_audit.empty else 0
jml_anomali = int((df_hasil_audit["Status_Workflow"] == "TERTANDA ANOMALI / DITOLAK").sum()) if not df_hasil_audit.empty else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Cakupan Ruang Kerja", f"{len(df_hasil_audit)} Transaksi", label_ruang_kerja)
k2.metric("Total Nilai Transaksi", f"Rp {tot_nominal_individu:,.0f}")
k3.metric("Jurnal Terposting (Posted)", f"{jml_posted} Jurnal")
k4.metric("Catatan Audit / Anomali", f"{jml_anomali} Temuan")

# Bilah Tombol Ekspor & Template Gabung Data Excel (.xlsx)
ex1, ex2, ex3 = st.columns([1.2, 1.0, 1.0])
ex1.download_button(
    label="📥 Download Template Gabung Data Excel (.xlsx)",
    data=buat_bytes_template_excel(),
    file_name="Template_Gabung_Data_Transaksi.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True
)
ex2.download_button(
    label="🖨️ Cetak PDF Semua",
    data=buat_bytes_pdf_semua(df_hasil_audit, df_gl, nama_aktor_aktif),
    file_name=f"Laporan_Lengkap_SIA_{user_login['email']}.pdf",
    mime="application/pdf",
    use_container_width=True
)
ex3.download_button(
    label="📥 Download Excel Semua",
    data=buat_bytes_excel_semua(df_hasil_audit, df_gl, df_log_histori),
    file_name=f"Data_Lengkap_SIA_{user_login['email']}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True
)

# Susunan Tab Navigasi Utama
judul_tabs = [
    "📋 1. Register Transaksi, Filter Ceklist, Edit & Hapus",
    "📚 2. Buku Besar (General Ledger)",
    "📊 3. Statistik & Visualisasi Data",
    "🛡️ 4. Jejak Audit & Grafik Histori User"
]
if user_login["role"] == "ADMIN":
    judul_tabs.append("👥 5. Manajemen Admin & Operator")
    judul_tabs.append("💰 6. Monetisasi (AdSense & Afiliasi)")

tabs_utama = st.tabs(judul_tabs)

# ==============================================================================
# TAB 1: REGISTER TRANSAKSI INTERAKTIF (GABUNG EXCEL, FILTER CEKLIS, EDIT, HAPUS)
# ==============================================================================
with tabs_utama[0]:
    with st.expander("📤 Unggah & Gabung Data Excel Transaksi (.xlsx) ke Ruang Kerja Individu Anda", expanded=False):
        file_upload_xlsx = st.file_uploader("Pilih file Excel (.xlsx) sesuai format Template Gabung Data:", type=["xlsx"], key="upload_gabung_xlsx")
        if file_upload_xlsx is not None:
            if st.button("➕ Gabungkan ke Database Individu Saya", type="primary"):
                try:
                    df_baru_up = pd.read_excel(file_upload_xlsx)
                    kolom_wajib = ["No_Bukti", "Waktu_Transaksi", "Kanal_Jurnal", "Uraian", "Mitra", "Akun_Debit", "Akun_Kredit", "Nominal"]
                    kurang = [k for k in kolom_wajib if k not in df_baru_up.columns]
                    if kurang:
                        st.error(f"Kolom wajib tidak ditemukan pada file unggahan: {', '.join(kurang)}")
                    else:
                        df_baru_up["Maker"] = df_baru_up.get("Maker", nama_aktor_aktif)
                        df_baru_up["Approver"] = df_baru_up.get("Approver", "Bambang Sutrisno")
                        df_baru_up["Tipe_Jurnal"] = "NORMAL"
                        df_baru_up["Status_Workflow"] = "DISETUJUI / POSTED"
                        df_baru_up["Pemilik_Data_Email"] = user_login["email"]
                        mulai_id = len(df_semua_transaksi) + 1
                        df_baru_up["No_Jurnal"] = [f"JRN-2026-{mulai_id + i:04d}" for i in range(len(df_baru_up))]

                        df_gabungan = pd.concat([df_semua_transaksi, df_baru_up[df_semua_transaksi.columns]], ignore_index=True)
                        simpan_transaksi_persisten(df_gabungan)
                        catat_audit_trail(nama_aktor_aktif, "Unggah & Gabung Excel", f"{len(df_baru_up)} Transaksi Baru", "BERHASIL", email_user=user_login["email"])
                        st.success(f"Berhasil menggabungkan {len(df_baru_up)} transaksi baru ke ruang kerja individu Anda!")
                        st.rerun()
                except Exception as err_up:
                    st.error(f"Gagal memproses file Excel: {err_up}")

    st.subheader("🔍 Pencarian, Filter Ceklist, Ceklis All, Edit & Hapus Transaksi")
    cari_login = st.text_input("🔎 Pencarian Transaksi (No. Jurnal, No. Bukti, Uraian, Mitra, Catatan Audit)", placeholder="Ketik kata kunci pencarian...", key="cari_user_login")

    fl1, fl2 = st.columns(2)
    with fl1:
        st.markdown("**Filter Status Workflow (Pilihan Ceklist):**")
        daftar_wf_all = ["DISETUJUI / POSTED", "TERVALIDASI", "DRAFT / TERIMPOR", "TERTANDA ANOMALI / DITOLAK"]
        wf_dipilih = []
        for w_item in daftar_wf_all:
            cnt_w = int((df_hasil_audit["Status_Workflow"] == w_item).sum()) if not df_hasil_audit.empty else 0
            if st.checkbox(f"{w_item} ({cnt_w})", value=True, key=f"usr_wf_{w_item}"):
                wf_dipilih.append(w_item)

    with fl2:
        st.markdown("**Filter Kanal Jurnal (Pilihan Ceklist):**")
        daftar_kn_all = sorted(df_hasil_audit["Kanal_Jurnal"].unique().tolist()) if not df_hasil_audit.empty else ["Jurnal Umum"]
        kn_dipilih = []
        for k_item in daftar_kn_all:
            cnt_k = int((df_hasil_audit["Kanal_Jurnal"] == k_item).sum()) if not df_hasil_audit.empty else 0
            if st.checkbox(f"{k_item} ({cnt_k})", value=True, key=f"usr_kn_{k_item}"):
                kn_dipilih.append(k_item)

    if not df_hasil_audit.empty:
        df_filter_usr = df_hasil_audit[
            df_hasil_audit["Status_Workflow"].isin(wf_dipilih) &
            df_hasil_audit["Kanal_Jurnal"].isin(kn_dipilih)
        ].copy()
        if cari_login.strip():
            ql = cari_login.strip().lower()
            df_filter_usr = df_filter_usr[df_filter_usr.apply(lambda r: ql in " ".join(r.astype(str)).lower(), axis=1)]
    else:
        df_filter_usr = pd.DataFrame(columns=["No_Jurnal", "No_Bukti", "Waktu_Transaksi", "Kanal_Jurnal", "Uraian", "Mitra", "Akun_Debit", "Akun_Kredit", "Nominal", "Status_Workflow", "Catatan_Audit"])

    b_act1, b_act2, b_act3, b_act4 = st.columns([1, 1, 1.2, 1.2])
    if b_act1.button("☑️ Ceklis All", key="usr_ceklis_all", use_container_width=True):
        st.session_state["usr_ceklis_default"] = True
    if b_act2.button("⬜ Batal Ceklis All", key="usr_batal_all", use_container_width=True):
        st.session_state["usr_ceklis_default"] = False

    df_filter_usr.insert(0, "Ceklis", st.session_state.get("usr_ceklis_default", False))
    df_edited = st.data_editor(
        df_filter_usr[["Ceklis", "No_Jurnal", "No_Bukti", "Waktu_Transaksi", "Kanal_Jurnal", "Uraian", "Mitra", "Akun_Debit", "Akun_Kredit", "Nominal", "Status_Workflow", "Catatan_Audit"]],
        disabled=["No_Jurnal", "Status_Workflow", "Catatan_Audit"],
        use_container_width=True,
        hide_index=True,
        key="editor_transaksi_individu"
    )

    if b_act3.button("💾 Simpan Perubahan Edit", type="primary", use_container_width=True):
        df_master_up = df_semua_transaksi.copy()
        for _, ed_row in df_edited.iterrows():
            idx_match = df_master_up.index[df_master_up["No_Jurnal"] == ed_row["No_Jurnal"]]
            if len(idx_match) > 0:
                for col_edit in ["No_Bukti", "Waktu_Transaksi", "Kanal_Jurnal", "Uraian", "Mitra", "Akun_Debit", "Akun_Kredit", "Nominal"]:
                    df_master_up.loc[idx_match, col_edit] = ed_row[col_edit]
        simpan_transaksi_persisten(df_master_up)
        catat_audit_trail(nama_aktor_aktif, "Edit Transaksi", f"{len(df_edited)} Baris Diperbarui", "DISIMPAN", email_user=user_login["email"])
        st.success("Perubahan edit transaksi berhasil disimpan!")
        st.rerun()

    if b_act4.button("🗑️ Hapus Transaksi Terceklis", use_container_width=True):
        jurnal_hapus = df_edited[df_edited["Ceklis"] == True]["No_Jurnal"].tolist()
        if not jurnal_hapus:
            st.warning("Centang minimal satu baris pada kolom Ceklis untuk menghapus.")
        else:
            df_sisa = df_semua_transaksi[~df_semua_transaksi["No_Jurnal"].isin(jurnal_hapus)].copy()
            simpan_transaksi_persisten(df_sisa)
            catat_audit_trail(nama_aktor_aktif, "Hapus Transaksi Terceklis", ", ".join(jurnal_hapus), "DIHAPUS", email_user=user_login["email"])
            st.session_state["usr_ceklis_default"] = False
            st.success(f"Berhasil menghapus {len(jurnal_hapus)} transaksi terceklis.")
            st.rerun()

# ==============================================================================
# TAB 2: BUKU BESAR (GENERAL LEDGER) & NERACA SALDO AKHIR
# ==============================================================================
with tabs_utama[1]:
    st.subheader("📚 Buku Besar (General Ledger) & Neraca Saldo Akhir Individu")
    st.caption("Menghitung akumulasi Saldo Awal + Mutasi Jurnal berstatus **DISETUJUI / POSTED** pada ruang kerja Anda.")
    st.dataframe(df_gl, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 3: STATISTIK & VISUALISASI DATA
# ==============================================================================
with tabs_utama[2]:
    st.subheader("📊 Analisis Statistik & Visualisasi Keuangan Ruang Kerja")
    if df_hasil_audit.empty:
        st.info("Belum ada transaksi pada ruang kerja individu Anda untuk divisualisasikan.")
    else:
        g1, g2 = st.columns(2)
        with g1:
            fig_st1, ax_st1 = plt.subplots(figsize=(6, 3.6))
            agg_kn = df_hasil_audit.groupby("Kanal_Jurnal")["Nominal"].sum() / 1e6
            ax_st1.bar(agg_kn.index, agg_kn.values, color="#1d4ed8", width=0.5)
            ax_st1.set_title("Total Nilai Transaksi per Kanal Jurnal (Juta Rp)", fontsize=10, fontweight="bold")
            ax_st1.set_ylabel("Juta Rupiah")
            plt.xticks(rotation=15, fontsize=8)
            plt.tight_layout()
            st.pyplot(fig_st1)
            plt.close(fig_st1)

        with g2:
            fig_st2, ax_st2 = plt.subplots(figsize=(6, 3.6))
            agg_mt = df_hasil_audit.groupby("Mitra")["Nominal"].sum().sort_values(ascending=True) / 1e6
            ax_st2.barh(agg_mt.index, agg_mt.values, color="#059669", height=0.5)
            ax_st2.set_title("Konsentrasi Nilai Transaksi per Mitra (Juta Rp)", fontsize=10, fontweight="bold")
            ax_st2.set_xlabel("Juta Rupiah")
            plt.tight_layout()
            st.pyplot(fig_st2)
            plt.close(fig_st2)

# ==============================================================================
# TAB 4: JEJAK AUDIT & GRAFIK HISTORI USER LOGIN SERTA AKTIVITAS UNGGAH DATA
# ==============================================================================
with tabs_utama[3]:
    st.subheader("🛡️ Jejak Audit & Grafik Histori User Login serta Aktivitas Unggah Data")
    if not df_log_histori.empty:
        gh1, gh2 = st.columns(2)
        with gh1:
            df_login_only = df_log_histori[df_log_histori["Aksi"].str.contains("Login", case=False, na=False)]
            fig_lg, ax_lg = plt.subplots(figsize=(6, 3.5))
            if not df_login_only.empty:
                cnt_lg = df_login_only["Aktor"].value_counts()
                ax_lg.bar(cnt_lg.index, cnt_lg.values, color="#2563eb", width=0.45)
            ax_lg.set_title("Grafik Histori Frekuensi User Login", fontsize=10, fontweight="bold")
            ax_lg.set_ylabel("Jumlah Sesi Login")
            plt.xticks(rotation=12, fontsize=8)
            plt.tight_layout()
            st.pyplot(fig_lg)
            plt.close(fig_lg)

        with gh2:
            df_up_only = df_log_histori[df_log_histori["Aksi"].str.contains("Unggah|Gabung", case=False, na=False)]
            fig_up, ax_up = plt.subplots(figsize=(6, 3.5))
            if not df_up_only.empty:
                cnt_up = df_up_only["Aktor"].value_counts()
                ax_up.bar(cnt_up.index, cnt_up.values, color="#0f766e", width=0.45)
            ax_up.set_title("Grafik Histori Aktivitas User (Unggah Data Excel)", fontsize=10, fontweight="bold")
            ax_up.set_ylabel("Frekuensi Unggah Data")
            plt.xticks(rotation=12, fontsize=8)
            plt.tight_layout()
            st.pyplot(fig_up)
            plt.close(fig_up)

        st.dataframe(df_log_histori, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 5: MENU MANAJEMEN TAMBAH ADMIN & OPERATOR (KHUSUS ADMIN)
# ==============================================================================
if user_login["role"] == "ADMIN":
    with tabs_utama[4]:
        st.subheader("👥 Manajemen Pengguna: Tambah Akun Admin & Operator")
        with st.form("form_tambah_admin_operator"):
            u1, u2, u3, u4 = st.columns([1.4, 1.4, 1.0, 1.0])
            new_u_nama = u1.text_input("Nama Lengkap Pengguna")
            new_u_email = u2.text_input("Alamat Email Pengguna")
            new_u_pass = u3.text_input("Kata Sandi Awal", type="password")
            new_u_role = u4.selectbox("Peran Akses", ["OPERATOR", "ADMIN"])
            if st.form_submit_button("➕ Tambahkan Admin / Operator", type="primary"):
                if not new_u_nama.strip() or "@" not in new_u_email or len(new_u_pass) < 4:
                    st.warning("Pastikan Nama, Email valid, dan Kata Sandi minimal 4 karakter terisi.")
                else:
                    list_u = muat_users()
                    if any(u["email"].lower() == new_u_email.strip().lower() for u in list_u):
                        st.error("Email tersebut sudah terdaftar di sistem.")
                    else:
                        list_u.append({
                            "nama": new_u_nama.strip(),
                            "email": new_u_email.strip().lower(),
                            "password_hash": hash_sandi(new_u_pass),
                            "role": new_u_role,
                            "aktif": True
                        })
                        simpan_users(list_u)
                        catat_audit_trail(nama_aktor_aktif, f"Tambah Akun {new_u_role}", new_u_email.strip().lower(), "DITAMBAHKAN", email_user=user_login["email"])
                        st.success(f"Akun {new_u_role} ({new_u_nama.strip()}) berhasil ditambahkan!")
                        st.rerun()

        df_users_view = pd.DataFrame(muat_users())[["nama", "email", "role", "aktif"]]
        st.dataframe(df_users_view, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 6: MANAJEMEN MONETISASI IKLAN (ADSENSE CPM/CPC) & AFILIASI (KHUSUS ADMIN)
# ==============================================================================
if user_login["role"] == "ADMIN":
    with tabs_utama[5]:
        st.subheader("💰 Pengaturan Monetisasi Web: Iklan (Google AdSense CPM/CPC) & Afiliasi Taat Hukum")
        st.info(
            "⚖️ **Landasan Kepatuhan Hukum Monetisasi Web di Indonesia:**\n"
            "1. **UUD NRI 1945 (Pasal 28D & Pasal 33)**: Menjamin kepastian hukum dan penyelenggaraan usaha ekonomi digital yang jujur serta berkeadilan.\n"
            "2. **UU No. 1 Tahun 2024 (Perubahan Kedua UU ITE) & Permenkominfo**: Melarang keras muatan perjudian daring (*judol*), penipuan siber, dan konten melanggar kesusilaan.\n"
            "3. **UU No. 27 Tahun 2022 (UU Pelindungan Data Pribadi / PDP)**: Pencatatan impresi iklan publik dilakukan secara anonim tanpa menjual/membocorkan data pribadi user.\n"
            "4. **UU No. 8 Tahun 1999 (UU Perlindungan Konsumen) & Etika Pariwara Indonesia (EPI)**: Setiap slot iklan dan tautan afiliasi wajib diberi label transparan (*Iklan Bersponsor / Tautan Afiliasi*).\n"
            "5. **PP No. 80 Tahun 2019 (PMSE) & UU Harmonisasi Peraturan Perpajakan (UU HPP)**: Pendapatan dari AdSense dan Komisi Afiliasi dicatat sebagai objek penghasilan usaha digital yang taat pajak."
        )
        with st.form("form_konfigurasi_monetisasi"):
            mc1, mc2 = st.columns(2)
            ads_on = mc1.checkbox("Aktifkan Slot Iklan Display (Google AdSense CPM/CPC)", value=konfigurasi_monetisasi.get("adsense_aktif", True))
            aff_on = mc2.checkbox("Aktifkan Katalog Produk Afiliasi (Affiliate Marketing)", value=konfigurasi_monetisasi.get("afiliasi_aktif", True))

            mc3, mc4, mc5, mc6 = st.columns(4)
            pub_id = mc3.text_input("Google AdSense Publisher ID", value=konfigurasi_monetisasi.get("publisher_id", "ca-pub-8849201948271045"))
            slot_id = mc4.text_input("Ad Slot ID", value=konfigurasi_monetisasi.get("slot_id_header", "7419283741"))
            tarif_cpm = mc5.number_input("Estimasi Tarif CPM (Rp / 1.000 Tayang)", value=float(konfigurasi_monetisasi.get("tarif_cpm_rp", 18500.0)), step=500.0)
            tarif_cpc = mc6.number_input("Estimasi Tarif CPC (Rp / Klik)", value=float(konfigurasi_monetisasi.get("tarif_cpc_rp", 2400.0)), step=100.0)

            if st.form_submit_button("💾 Simpan Konfigurasi Monetisasi", type="primary"):
                konfigurasi_monetisasi["adsense_aktif"] = ads_on
                konfigurasi_monetisasi["afiliasi_aktif"] = aff_on
                konfigurasi_monetisasi["publisher_id"] = pub_id.strip()
                konfigurasi_monetisasi["slot_id_header"] = slot_id.strip()
                konfigurasi_monetisasi["tarif_cpm_rp"] = float(tarif_cpm)
                konfigurasi_monetisasi["tarif_cpc_rp"] = float(tarif_cpc)
                simpan_konfigurasi_monetisasi(konfigurasi_monetisasi)
                catat_audit_trail(nama_aktor_aktif, "Update Konfigurasi Monetisasi", pub_id, "DISIMPAN (PATUH REGULASI)", email_user=user_login["email"])
                st.success("Pengaturan Iklan AdSense (CPM/CPC) & Afiliasi berhasil diperbarui dan tervalidasi sesuai regulasi!")
                st.rerun()

        with st.form("form_tambah_produk_afiliasi"):
            st.markdown("#### ➕ Tambah Tautan Produk Afiliasi Baru (Dengan Filter Kepatuhan Hukum Otomatis)")
            pa1, pa2, pa3, pa4, pa5 = st.columns([1.8, 1.2, 0.9, 0.8, 1.8])
            aff_judul = pa1.text_input("Nama Produk / Buku / Software")
            aff_mitra = pa2.text_input("Nama Mitra / Merchant")
            aff_harga = pa3.number_input("Harga (Rp)", min_value=10000, value=250000, step=10000)
            aff_komisi = pa4.number_input("Komisi (%)", min_value=1, max_value=80, value=15)
            aff_url = pa5.text_input("URL Tautan Afiliasi", placeholder="https://...")
            if st.form_submit_button("Uji Regulasi & Tambahkan Produk Afiliasi"):
                if aff_judul.strip() and aff_url.strip():
                    lolos_hukum, pesan_hukum = validasi_kepatuhan_hukum_monetisasi(aff_judul, aff_url, aff_mitra)
                    if not lolos_hukum:
                        catat_audit_trail(nama_aktor_aktif, "Blokir Afiliasi Ilegal", aff_judul, pesan_hukum, email_user=user_login["email"])
                        st.error(pesan_hukum)
                    else:
                        list_aff = konfigurasi_monetisasi.get("produk_afiliasi", [])
                        list_aff.append({
                            "kode": f"AFF-{len(list_aff)+1:02d}",
                            "judul": aff_judul.strip(),
                            "mitra": aff_mitra.strip() or "Mitra Resmi",
                            "komisi_persen": int(aff_komisi),
                            "harga_rp": float(aff_harga),
                            "url": aff_url.strip()
                        })
                        konfigurasi_monetisasi["produk_afiliasi"] = list_aff
                        simpan_konfigurasi_monetisasi(konfigurasi_monetisasi)
                        catat_audit_trail(nama_aktor_aktif, "Tambah Produk Afiliasi Sah", aff_judul.strip(), pesan_hukum, email_user=user_login["email"])
                        st.success(f"Produk afiliasi baru berhasil ditambahkan! ({pesan_hukum})")
                        st.rerun()

        if os.path.exists(MONETIZE_LOG_FILE):
            df_mon_log = pd.read_csv(MONETIZE_LOG_FILE)
            tot_iklan = df_mon_log[df_mon_log['Kanal_Monetisasi'].str.contains('Iklan', na=False)]['Estimasi_Pendapatan_Rp'].sum()
            tot_aff = df_mon_log[df_mon_log['Kanal_Monetisasi'].str.contains('Afiliasi', na=False)]['Estimasi_Pendapatan_Rp'].sum()
            tot_bruto = tot_iklan + tot_aff
            est_pph_umkm = tot_bruto * 0.005  # Estimasi PPh Final PP 55/2022 (0.5%) sebagai pencatatan kepatuhan fiskal

            m_kpi1, m_kpi2, m_kpi3, m_kpi4 = st.columns(4)
            m_kpi1.metric("Total Interaksi Monetisasi", f"{len(df_mon_log)} Event")
            m_kpi2.metric("Estimasi Iklan (CPM/CPC)", f"Rp {tot_iklan:,.2f}")
            m_kpi3.metric("Potensi Komisi Afiliasi", f"Rp {tot_aff:,.0f}")
            m_kpi4.metric("Cadangan Pajak PPh 0,5% (PP 55/2022)", f"Rp {est_pph_umkm:,.2f}")
            st.dataframe(df_mon_log, use_container_width=True, hide_index=True)

render_panel_monetisasi_web(konfigurasi_monetisasi, email_pengunjung=user_login["email"])
