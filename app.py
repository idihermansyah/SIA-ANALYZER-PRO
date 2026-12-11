import os
import re
import io
import json
import shutil
import hashlib
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from fpdf import FPDF

# ==============================================================================
# KONFIGURASI HALAMAN & OPTIMASI RINGAN UNTUK JARINGAN KURANG STABIL / MOBILE
# ==============================================================================
st.set_page_config(
    page_title="SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Elegan, Responsif Multi-Perangkat & Safe-Zone Slot Iklan Anti-Accidental Clicks
st.markdown("""
<style>
    .block-container { padding-top: 1.2rem; padding-bottom: 2.5rem; max-width: 1280px; }
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #0369a1 100%);
        color: #ffffff; padding: 1.25rem 1.5rem; border-radius: 14px;
        margin-bottom: 1rem; box-shadow: 0 6px 18px rgba(15, 23, 42, 0.14);
    }
    .hero-banner h2 { margin: 0; font-size: 1.38rem; font-weight: 700; letter-spacing: -0.01em; }
    .hero-banner p { margin: 0.35rem 0 0 0; font-size: 0.86rem; color: #e2e8f0; }
    .ad-safe-zone {
        margin-top: 1.1rem; margin-bottom: 1.1rem; padding: 0.9rem 1.1rem;
        border: 1px dashed #94a3b8; border-radius: 12px; background-color: #f8fafc;
    }
    .legal-footer {
        margin-top: 2rem; padding: 1rem 1.25rem; border-top: 1px solid #cbd5e1;
        background-color: #f1f5f9; border-radius: 10px; font-size: 0.8rem; color: #334155;
    }
    @media (max-width: 768px) {
        .hero-banner h2 { font-size: 1.12rem; }
        .block-container { padding-left: 0.75rem; padding-right: 0.75rem; }
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# INISIALISASI PENYIMPANAN PERSISTEN PERMANEN (TERPISAH DARI KODE PROGRAM)
# ==============================================================================
DATA_DIR = "data_storage"
os.makedirs(DATA_DIR, exist_ok=True)

# Folder pencadangan permanen otomatis apabila Google Drive terpasang
DRIVE_BACKUP_DIR = "/content/drive/MyDrive/AKUNTANSI/Output_Penelitian/data_storage_permanen"
if os.path.exists("/content/drive/MyDrive"):
    os.makedirs(DRIVE_BACKUP_DIR, exist_ok=True)

FILE_TRANSAKSI = os.path.join(DATA_DIR, "transaksi_produksi.csv")
FILE_USERS = os.path.join(DATA_DIR, "users_registry.json")
FILE_AUDIT_LOG = os.path.join(DATA_DIR, "audit_trail_history.csv")
FILE_MONETISASI = os.path.join(DATA_DIR, "monetisasi_config.json")
FILE_MONETISASI_LOG = os.path.join(DATA_DIR, "monetisasi_analytics.csv")


def format_rp(nilai):
    try:
        v = float(nilai)
        return f"-Rp {abs(v):,.0f}".replace(",", ".") if v < 0 else f"Rp {v:,.0f}".replace(",", ".")
    except Exception:
        return "Rp 0"


def sinkron_ke_drive_permanen(path_lokal):
    """Menyalin berkas data ke Google Drive secara otomatis jika tersedia agar permanen lintas sesi."""
    try:
        if os.path.exists("/content/drive/MyDrive") and os.path.exists(path_lokal):
            os.makedirs(DRIVE_BACKUP_DIR, exist_ok=True)
            shutil.copy2(path_lokal, os.path.join(DRIVE_BACKUP_DIR, os.path.basename(path_lokal)))
    except Exception:
        pass


def pulihkan_dari_drive_jika_perlu(path_lokal):
    """Memulihkan berkas permanen dari Google Drive apabila penyimpanan lokal baru diinisialisasi."""
    try:
        kandidat_drive = os.path.join(DRIVE_BACKUP_DIR, os.path.basename(path_lokal))
        if not os.path.exists(path_lokal) and os.path.exists(kandidat_drive):
            shutil.copy2(kandidat_drive, path_lokal)
    except Exception:
        pass


def simpan_json_aman(path_file, objek_data):
    """Menyimpan data JSON secara permanen dengan flush, os.fsync, dan sinkronisasi Drive."""
    with open(path_file, "w", encoding="utf-8") as f:
        json.dump(objek_data, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    sinkron_ke_drive_permanen(path_file)


def muat_users_persisten():
    """Memuat daftar akun Admin, Operator, dan User Registrasi (100% Bebas Biaya / Gratis)."""
    pulihkan_dari_drive_jika_perlu(FILE_USERS)
    default_users = [
        {"nama": "Dr. Hendra Wijaya (Admin)", "email": "admin@sia.ac.id", "role": "ADMIN", "aktif": True, "biaya_layanan": "Gratis (Rp 0)", "sumber_daftar": "Sistem Utama", "waktu_daftar": "2026-01-01 08:00"},
        {"nama": "Rina Marlina (Operator)", "email": "operator@sia.ac.id", "role": "OPERATOR", "aktif": True, "biaya_layanan": "Gratis (Rp 0)", "sumber_daftar": "Panel Admin", "waktu_daftar": "2026-01-01 08:05"},
        {"nama": "Dosen Peneliti Akuntansi", "email": "dosen@sia.ac.id", "role": "USER", "aktif": True, "biaya_layanan": "Gratis (Rp 0)", "sumber_daftar": "Registrasi Mandiri", "waktu_daftar": "2026-01-01 08:10"},
    ]
    if not os.path.exists(FILE_USERS):
        simpan_json_aman(FILE_USERS, default_users)
        return default_users
    try:
        with open(FILE_USERS, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) and len(data) > 0 else default_users
    except Exception:
        return default_users


def simpan_users_persisten(daftar_users):
    simpan_json_aman(FILE_USERS, daftar_users)


def muat_transaksi_persisten():
    """Memuat register transaksi produksi beserta isolasi pemilik data (Pemilik_Data_Email)."""
    pulihkan_dari_drive_jika_perlu(FILE_TRANSAKSI)
    if not os.path.exists(FILE_TRANSAKSI):
        df_init = pd.DataFrame([
            {"No_Jurnal": "JRN-2026-0001", "No_Dokumen": "BKK-2026-001", "Tanggal": "2026-01-05 09:15", "Uraian_Kegiatan": "Operasional Penertiban Wilayah Sektor Utara", "Unit_Kerja": "Dit. Pengamanan", "Jenis_Transaksi": "Pengeluaran Operasional", "Nominal": 45000000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Kanal_Jurnal": "JK-Pengeluaran Kas", "Akun_Debit": "5101", "Akun_Kredit": "1102", "Status_Workflow": "DISETUJUI / POSTED", "Catatan_Audit": "Valid & Patuh Kontrol COSO", "Pemilik_Data_Email": "dosen@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0002", "No_Dokumen": "BKM-2026-002", "Tanggal": "2026-01-07 10:30", "Uraian_Kegiatan": "Penerimaan Dana Alokasi Pengamanan Terpadu", "Unit_Kerja": "Dit. Pengamanan", "Jenis_Transaksi": "Penerimaan Anggaran", "Nominal": 185000000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Kanal_Jurnal": "JK-Penerimaan Kas", "Akun_Debit": "1102", "Akun_Kredit": "4101", "Status_Workflow": "DISETUJUI / POSTED", "Catatan_Audit": "Valid & Patuh Kontrol COSO", "Pemilik_Data_Email": "dosen@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0003", "No_Dokumen": "BKK-2026-003", "Tanggal": "2026-01-09 14:20", "Uraian_Kegiatan": "Pengadaan Perangkat Komunikasi Lapangan", "Unit_Kerja": "Subdit Logistik", "Jenis_Transaksi": "Belanja Peralatan", "Nominal": 68500000.0, "Maker": "Rina Marlina", "Approver": "Bambang Sutrisno", "Kanal_Jurnal": "JK-Pembelian", "Akun_Debit": "1201", "Akun_Kredit": "1102", "Status_Workflow": "DISETUJUI / POSTED", "Catatan_Audit": "High-Value (> Rp 50 Jt) Terotorisasi", "Pemilik_Data_Email": "dosen@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0004", "No_Dokumen": "BKK-2026-004", "Tanggal": "2026-01-11 21:45", "Uraian_Kegiatan": "Penertiban Malam & Pengawalan Logistik Khusus", "Unit_Kerja": "Dit. Pengamanan", "Jenis_Transaksi": "Pengeluaran Operasional", "Nominal": 54000000.0, "Maker": "Rina Marlina", "Approver": "Rina Marlina", "Kanal_Jurnal": "JK-Pengeluaran Kas", "Akun_Debit": "5101", "Akun_Kredit": "1102", "Status_Workflow": "TERTANDA ANOMALI / DITOLAK", "Catatan_Audit": "Pelanggaran SoD (Maker = Approver)", "Pemilik_Data_Email": "dosen@sia.ac.id"},
            {"No_Jurnal": "JRN-2026-0005", "No_Dokumen": "BKK-2026-008", "Tanggal": "2026-01-22 10:00", "Uraian_Kegiatan": "Sosialisasi Kepatuhan & Penertiban Administrasi", "Unit_Kerja": "Subdit Pembinaan", "Jenis_Transaksi": "Pengeluaran Operasional", "Nominal": 19750000.0, "Maker": "Rina Marlina", "Approver": "", "Kanal_Jurnal": "JK-Pengeluaran Kas", "Akun_Debit": "5101", "Akun_Kredit": "1102", "Status_Workflow": "TERVALIDASI", "Catatan_Audit": "Menunggu Otorisasi Approver", "Pemilik_Data_Email": "dosen@sia.ac.id"}
        ])
        df_init.to_csv(FILE_TRANSAKSI, index=False)
        sinkron_ke_drive_permanen(FILE_TRANSAKSI)
        return df_init
    df = pd.read_csv(FILE_TRANSAKSI)
    if "Pemilik_Data_Email" not in df.columns:
        df["Pemilik_Data_Email"] = "dosen@sia.ac.id"
    df["Approver"] = df["Approver"].fillna("")
    return df


def simpan_transaksi_persisten(df):
    df.to_csv(FILE_TRANSAKSI, index=False)
    sinkron_ke_drive_permanen(FILE_TRANSAKSI)


def catat_audit_trail(nama_user, aktivitas, detail, status, email_user="-"):
    """Mencatat jejak audit kronologis untuk grafik histori user login & aktivitas unggah."""
    pulihkan_dari_drive_jika_perlu(FILE_AUDIT_LOG)
    baris_baru = pd.DataFrame([{
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Nama_User": nama_user,
        "Email_User": email_user,
        "Aktivitas": aktivitas,
        "Detail": detail,
        "Status": status
    }])
    if os.path.exists(FILE_AUDIT_LOG):
        df_lama = pd.read_csv(FILE_AUDIT_LOG)
        df_gabung = pd.concat([df_lama, baris_baru], ignore_index=True)
    else:
        df_gabung = baris_baru
    df_gabung.to_csv(FILE_AUDIT_LOG, index=False)
    sinkron_ke_drive_permanen(FILE_AUDIT_LOG)


def validasi_kepatuhan_hukum_monetisasi(teks_judul, teks_url):
    """Penyaring kepatuhan hukum nasional (UUD 1945, UU ITE, UU PDP, UU Perlindungan Konsumen, PP PMSE)."""
    gabungan = f"{teks_judul} {teks_url}".lower()
    kata_terlarang = [
        "judi", "slot", "gacor", "togel", "casino", "betting", "pinjol",
        "ponzi", "money game", "investasi bodong", "porn", "dewasa", "hoaks"
    ]
    for kata in kata_terlarang:
        if kata in gabungan:
            return False, f"Ditolak Hukum Nasional (UU ITE / Perlindungan Konsumen): Mengandung unsur terlarang '{kata}'."
    if teks_url and not str(teks_url).strip().startswith("https://"):
        return False, "Ditolak Standar Keamanan SSL: Tautan wajib menggunakan protokol HTTPS (https://)."
    return True, "Lolos Verifikasi Kepatuhan Hukum & SSL HTTPS"


def muat_konfig_monetisasi():
    pulihkan_dari_drive_jika_perlu(FILE_MONETISASI)
    default_cfg = {
        "ads_aktif": True,
        "publisher_id": "pub-9876543210987654",
        "slot_id": "1122334455",
        "tarif_cpm_rp": 15000.0,
        "tarif_cpc_rp": 1200.0,
        "judul_sponsor": "Literatur & Standar Akuntansi Keuangan (SAK) Resmi",
        "deskripsi_sponsor": "Referensi akademik tata kelola pembukuan, audit internal COSO, dan kepatuhan perpajakan digital.",
        "target_url_sponsor": "https://iaiglobal.or.id",
        "afiliasi_aktif": True,
        "produk_afiliasi": [
            {"judul": "Modul Audit Pengendalian Internal COSO & Akuntansi", "kategori": "Buku & Referensi", "komisi_rp": 25000.0, "url": "https://www.gramedia.com/?ref=sia_analyzer"},
            {"judul": "Panduan Kepatuhan Pajak Digital & Pembukuan UMKM", "kategori": "E-Book Perpajakan", "komisi_rp": 30000.0, "url": "https://www.pajak.go.id/?ref=sia_analyzer"}
        ]
    }
    if not os.path.exists(FILE_MONETISASI):
        simpan_json_aman(FILE_MONETISASI, default_cfg)
        return default_cfg
    try:
        with open(FILE_MONETISASI, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default_cfg


def catat_interaksi_monetisasi(jenis_event, label_item, nilai_rp):
    baris = pd.DataFrame([{
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Jenis_Event": jenis_event,
        "Item": label_item,
        "Estimasi_Pendapatan_Rp": float(nilai_rp)
    }])
    if os.path.exists(FILE_MONETISASI_LOG):
        df_m = pd.concat([pd.read_csv(FILE_MONETISASI_LOG), baris], ignore_index=True)
    else:
        df_m = baris
    df_m.to_csv(FILE_MONETISASI_LOG, index=False)
    sinkron_ke_drive_permanen(FILE_MONETISASI_LOG)


def render_slot_iklan_dan_afiliasi(cfg):
    """Merender slot iklan display (AdSense CPM/CPC) & afiliasi dengan safe-zone margin."""
    if not cfg.get("ads_aktif", True) and not cfg.get("afiliasi_aktif", True):
        return
    st.markdown('<div class="ad-safe-zone">', unsafe_allow_html=True)
    c_ad, c_af = st.columns([1.15, 1])

    if cfg.get("ads_aktif", True):
        with c_ad:
            st.caption("📢 **IKLAN BERSPONSOR (Google AdSense Display • Patuh UU Perlindungan Konsumen & PP PMSE)**")
            st.markdown(f"**{cfg.get('judul_sponsor')}**  \n{cfg.get('deskripsi_sponsor')}")
            if "tayangan_tercatat" not in st.session_state:
                catat_interaksi_monetisasi("IMPRESSION_CPM", cfg.get("slot_id", "default"), cfg.get("tarif_cpm_rp", 15000.0) / 1000.0)
                st.session_state["tayangan_tercatat"] = True

            b_cpc1, b_cpc2 = st.columns([1, 1])
            with b_cpc1:
                if st.button("🔗 Kunjungi Sponsor Iklan (Simulasi Klik CPC)", key="btn_klik_cpc", use_container_width=True):
                    if st.session_state.get("klik_cpc_sesi", False):
                        st.info("Perlindungan Anti-Invalid Click aktif: Klik sponsor pada sesi ini sudah tercatat.")
                    else:
                        catat_interaksi_monetisasi("CLICK_CPC", cfg.get("slot_id", "default"), cfg.get("tarif_cpc_rp", 1200.0))
                        st.session_state["klik_cpc_sesi"] = True
                        st.success(f"Interaksi sponsor tercatat (+{format_rp(cfg.get('tarif_cpc_rp', 1200.0))} CPC).")
            with b_cpc2:
                st.link_button("🌐 Buka Tautan Resmi (HTTPS)", cfg.get("target_url_sponsor", "https://iaiglobal.or.id"), use_container_width=True)

    if cfg.get("afiliasi_aktif", True):
        with c_af:
            st.caption("🤝 **TAUTAN AFILIASI RESMI (Affiliate Marketing • Transparan & Terverifikasi SSL)**")
            for idx_p, prod in enumerate(cfg.get("produk_afiliasi", [])):
                ac1, ac2 = st.columns([2.2, 1])
                ac1.markdown(f"**{prod['judul']}**  \n*Kategori: {prod['kategori']}*")
                with ac2:
                    if st.button("Catat Rujukan", key=f"btn_af_{idx_p}", use_container_width=True):
                        catat_interaksi_monetisasi("AFFILIATE_CLICK", prod["judul"], prod.get("komisi_rp", 25000.0))
                        st.toast(f"Rujukan afiliasi '{prod['judul']}' tercatat!")
                    st.link_button("Kunjungi ↗", prod["url"], use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_footer_legal():
    """Menampilkan halaman legal wajib (About Us, Contact, Privacy Policy, Disclaimer, ads.txt)."""
    st.markdown('<div class="legal-footer">', unsafe_allow_html=True)
    st.markdown("**SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi (100% Bebas Biaya / Gratis Rp 0)** • Perlindungan SSL (HTTPS) • Patuh UUD NRI 1945, UU ITE, UU PDP & PP PMSE")
    with st.expander("📄 Informasi Legal Wajib: About Us • Contact • Privacy Policy • Disclaimer • ads.txt"):
        t_ab, t_ct, t_pr, t_ds, t_ad = st.tabs(["About Us", "Contact", "Privacy Policy", "Disclaimer", "ads.txt"])
        with t_ab:
            st.write("**Tentang Kami (About Us):** SIA-Analyzer Pro adalah platform riset akademik dan alat bantu sistem akuntansi individual yang dirancang untuk meningkatkan transparansi pembukuan double-entry serta pengendalian internal COSO secara gratis (Rp 0).")
        with t_ct:
            st.write("**Kontak Resmi (Contact):** Tim Pengembang & Peneliti Sistem Akuntansi — Email: `admin@sia.ac.id` | Laboratorium Sistem Informasi Akuntansi.")
        with t_pr:
            st.write("**Kebijakan Privasi (Privacy Policy - UU PDP No. 27/2022):** Setiap transaksi pengguna diisolasi berdasarkan `Pemilik_Data_Email`. Tayangan iklan dicatat secara anonim tanpa menjual data pribadi pengguna kepada pihak ketiga.")
        with t_ds:
            st.write("**Sanggahan (Disclaimer):** Hasil analisis audit otomatis berfungsi sebagai alat bantu keputusan profesional akuntansi. Tautan bersponsor dan afiliasi ditandai secara eksplisit sesuai Etika Pariwara Indonesia.")
        with t_ad:
            cfg_now = muat_konfig_monetisasi()
            st.code(f"google.com, {cfg_now.get('publisher_id', 'pub-9876543210987654')}, DIRECT, f08c47fec0942fa0", language="text")
    st.markdown('</div>', unsafe_allow_html=True)


def buat_template_excel_bytes():
    df_tpl = pd.DataFrame([
        {"No_Dokumen": "BKK-2026-201", "Tanggal": "2026-02-05 09:30", "Uraian_Kegiatan": "Kegiatan Operasional Lapangan", "Unit_Kerja": "Dit. Pengamanan", "Jenis_Transaksi": "Pengeluaran Operasional", "Nominal": 15000000, "Maker": "Operator Anda", "Approver": "Atasan Anda", "Kanal_Jurnal": "JK-Pengeluaran Kas", "Akun_Debit": "5101", "Akun_Kredit": "1102"},
        {"No_Dokumen": "BKM-2026-202", "Tanggal": "2026-02-06 10:15", "Uraian_Kegiatan": "Penerimaan Dana Layanan", "Unit_Kerja": "Dit. Pengamanan", "Jenis_Transaksi": "Penerimaan Anggaran", "Nominal": 40000000, "Maker": "Operator Anda", "Approver": "Atasan Anda", "Kanal_Jurnal": "JK-Penerimaan Kas", "Akun_Debit": "1102", "Akun_Kredit": "4101"}
    ])
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_tpl.to_excel(writer, sheet_name="Template_Transaksi", index=False)
    return buf.getvalue()


def buat_excel_semua_bytes(df_tx):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_tx.to_excel(writer, sheet_name="Register_Transaksi", index=False)
        rekap_wf = df_tx.groupby("Status_Workflow")["Nominal"].agg(["count", "sum"]).reset_index()
        rekap_wf.columns = ["Status_Workflow", "Jumlah_Transaksi", "Total_Nominal"]
        rekap_wf.to_excel(writer, sheet_name="Rekap_Workflow", index=False)
    return buf.getvalue()


def buat_bytes_pdf_semua(df_tx, identitas_pemilik):
    """Membangkitkan dokumen PDF seluruh transaksi dengan reset margin kiri eksplisit (anti-FPDFException)."""
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    lebar_efektif = pdf.w - pdf.l_margin - pdf.r_margin

    pdf.set_font("Helvetica", style="B", size=12)
    pdf.set_x(pdf.l_margin)
    pdf.cell(lebar_efektif, 7, "LAPORAN REGISTER & AUDIT TRANSAKSI SISTEM AKUNTANSI", ln=True)
    pdf.set_font("Helvetica", size=9)
    pdf.set_x(pdf.l_margin)
    pdf.cell(lebar_efektif, 5.5, f"Ruang Kerja: {identitas_pemilik} | Dicetak: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Total: {len(df_tx)} Transaksi", ln=True)
    pdf.ln(3)

    pdf.set_font("Helvetica", style="B", size=8)
    pdf.set_x(pdf.l_margin)
    header_txt = "No. Jurnal | No. Dokumen | Tanggal | Kanal Jurnal | Nominal | Status Workflow | Catatan Audit"
    pdf.multi_cell(lebar_efektif, 5, header_txt)
    pdf.set_x(pdf.l_margin)
    pdf.cell(lebar_efektif, 2, "-" * 115, ln=True)

    pdf.set_font("Helvetica", size=7.8)
    for _, r in df_tx.iterrows():
        pdf.set_x(pdf.l_margin)
        baris = f"{r['No_Jurnal']} | {r['No_Dokumen']} | {r['Tanggal']} | {r['Kanal_Jurnal']} | {format_rp(r['Nominal'])} | {r['Status_Workflow']} | {r['Catatan_Audit']}"
        baris_aman = baris.encode("latin-1", "replace").decode("latin-1")
        pdf.multi_cell(lebar_efektif, 4.8, baris_aman)

    return bytes(pdf.output())


# ==============================================================================
# INISIALISASI SESSION STATE
# ==============================================================================
if "user_aktif" not in st.session_state:
    st.session_state["user_aktif"] = None
if "ceklis_all_tx" not in st.session_state:
    st.session_state["ceklis_all_tx"] = False
if "ceklis_all_adm" not in st.session_state:
    st.session_state["ceklis_all_adm"] = False
if "ceklis_all_usr" not in st.session_state:
    st.session_state["ceklis_all_usr"] = False

df_transaksi_all = muat_transaksi_persisten()
cfg_monetisasi = muat_konfig_monetisasi()

# ==============================================================================
# GERBANG 1: HALAMAN UTAMA SEBELUM LOGIN (HANYA REGISTER TRANSAKSI + LOGIN/DAFTAR)
# ==============================================================================
if st.session_state["user_aktif"] is None:
    st.markdown("""
    <div class="hero-banner">
        <h2>🛡️ SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi (100% Bebas Biaya)</h2>
        <p>Pratinjau Publik Manajemen & Audit Register Transaksi Interaktif • Registrasi Akun & Seluruh Aktivitas Analisis Akuntansi Gratis (Rp 0)</p>
    </div>
    """, unsafe_allow_html=True)

    col_main, col_auth = st.columns([1.85, 1.0], gap="large")

    # Kiri: Hanya menampilkan Manajemen & Audit Register Transaksi Interaktif
    with col_main:
        st.subheader("📋 Manajemen & Audit Register Transaksi Interaktif")
        p_cari, p_wf, p_kanal = st.columns([1.15, 1.05, 1.05])
        with p_cari:
            q_pub = st.text_input("🔍 Pencarian Transaksi", placeholder="Cari No. Jurnal, Dokumen, Uraian...", key="q_pub")
            st.caption("Ketik kata kunci dokumen, uraian kegiatan, atau nomor jurnal untuk menyaring seketika.")
        with p_wf:
            with st.expander("✅ Filter Status Workflow (Ceklist)", expanded=True):
                opsi_wf_pub = sorted(df_transaksi_all["Status_Workflow"].dropna().unique().tolist())
                pilih_wf_pub = [
                    st_item for st_item in opsi_wf_pub
                    if st.checkbox(st_item, value=True, key=f"chk_wf_pub_{st_item}")
                ]
        with p_kanal:
            with st.expander("🗂️ Filter Kanal Jurnal (Ceklist)", expanded=True):
                opsi_kn_pub = sorted(df_transaksi_all["Kanal_Jurnal"].dropna().unique().tolist())
                pilih_kn_pub = [
                    kn_item for kn_item in opsi_kn_pub
                    if st.checkbox(kn_item, value=True, key=f"chk_kn_pub_{kn_item}")
                ]

        df_pub_view = df_transaksi_all[
            df_transaksi_all["Status_Workflow"].isin(pilih_wf_pub) &
            df_transaksi_all["Kanal_Jurnal"].isin(pilih_kn_pub)
        ].copy()
        if q_pub.strip():
            mask_q = df_pub_view.apply(lambda r: q_pub.lower() in " ".join(r.astype(str)).lower(), axis=1)
            df_pub_view = df_pub_view[mask_q]

        cb_pub1, cb_pub2 = st.columns([1, 3])
        with cb_pub1:
            if st.button("☑️ Ceklis All / Batal", key="btn_ca_pub", use_container_width=True):
                st.session_state["ceklis_all_tx"] = not st.session_state["ceklis_all_tx"]
        with cb_pub2:
            st.info(f"Menampilkan **{len(df_pub_view)}** dari **{len(df_transaksi_all)}** transaksi teraudit | Total Nominal: **{format_rp(df_pub_view['Nominal'].sum())}**")

        df_pub_ed = df_pub_view[["No_Jurnal", "No_Dokumen", "Tanggal", "Uraian_Kegiatan", "Kanal_Jurnal", "Nominal", "Status_Workflow"]].copy()
        df_pub_ed.insert(0, "Ceklis", st.session_state["ceklis_all_tx"])
        st.data_editor(df_pub_ed, use_container_width=True, hide_index=True, disabled=[c for c in df_pub_ed.columns if c != "Ceklis"], key="grid_pub")

    # Kanan: Portal Login & Registrasi User Baru (Nama & Email — 100% Bebas Biaya & Tersimpan Permanen)
    with col_auth:
        st.subheader("🔐 Gerbang Akses Pengguna")
        tab_login, tab_reg = st.tabs(["Masuk (Login)", "Registrasi User (Gratis)"])

        with tab_login:
            daftar_u = muat_users_persisten()
            with st.form("form_login_sia"):
                email_in = st.text_input("Email Terdaftar", placeholder="contoh: dosen@sia.ac.id")
                st.caption("Akun Demo Uji Coba (Bebas Biaya):  \n• Admin: `admin@sia.ac.id`  \n• Operator: `operator@sia.ac.id`  \n• User: `dosen@sia.ac.id`")
                submitted_login = st.form_submit_button("Masuk ke Ruang Kerja Akuntansi", use_container_width=True)
                if submitted_login:
                    em_clean = email_in.strip().lower()
                    cocok = next((u for u in daftar_u if u["email"].lower() == em_clean and u.get("aktif", True)), None)
                    if cocok:
                        st.session_state["user_aktif"] = cocok
                        catat_audit_trail(cocok["nama"], "Login Sistem", f"Masuk sebagai {cocok['role']}", "BERHASIL", email_user=cocok["email"])
                        st.rerun()
                    else:
                        st.error("Email tidak ditemukan atau akun nonaktif. Silakan daftar gratis pada tab Registrasi User.")

        with tab_reg:
            st.info("✨ **Layanan 100% Bebas Biaya (Gratis / Rp 0):** Pendaftaran akun baru maupun seluruh aktivitas pencatatan, unggah Excel, audit otomatis, dan ekspor PDF/Excel tidak dipungut biaya apa pun.")
            with st.form("form_registrasi_user", clear_on_submit=True):
                reg_nama = st.text_input("Nama Lengkap", placeholder="Masukkan nama lengkap Anda...")
                reg_email = st.text_input("Alamat Email", placeholder="nama@domain.ac.id")
                submitted_reg = st.form_submit_button("Daftar Gratis & Simpan Akun Permanen (Rp 0)", use_container_width=True)
                if submitted_reg:
                    if not reg_nama.strip() or "@" not in reg_email:
                        st.warning("Harap isi Nama Lengkap dan alamat Email yang valid.")
                    else:
                        em_baru = reg_email.strip().lower()
                        daftar_terkini = muat_users_persisten()
                        if any(u["email"].lower() == em_baru for u in daftar_terkini):
                            st.error("Alamat email sudah terdaftar. Silakan langsung masuk pada tab Login.")
                        else:
                            user_baru = {
                                "nama": reg_nama.strip(),
                                "email": em_baru,
                                "role": "USER",
                                "aktif": True,
                                "biaya_layanan": "Gratis (Rp 0)",
                                "sumber_daftar": "Registrasi Mandiri",
                                "waktu_daftar": datetime.now().strftime("%Y-%m-%d %H:%M")
                            }
                            daftar_terkini.append(user_baru)
                            simpan_users_persisten(daftar_terkini)
                            catat_audit_trail(user_baru["nama"], "Registrasi User Baru (Gratis)", user_baru["email"], "TERSIMPAN PERMANEN", email_user=user_baru["email"])
                            st.success(f"Data registrasi atas nama **{user_baru['nama']}** (`{user_baru['email']}`) berhasil tersimpan permanen tanpa biaya (Rp 0)! Silakan masuk pada tab Login.")

    render_slot_iklan_dan_afiliasi(cfg_monetisasi)
    render_footer_legal()
    st.stop()

# ==============================================================================
# GERBANG 2: RUANG KERJA TERISOLASI PER INDIVIDU USER (SETELAH LOGIN)
# ==============================================================================
user_login = st.session_state["user_aktif"]
peran_aktif = user_login.get("role", "USER")

with st.sidebar:
    st.markdown("### 👤 Profil Pengguna Aktif")
    st.success(f"**{user_login['nama']}**  \nEmail: `{user_login['email']}`  \nPeran: **{peran_aktif}** | Biaya: **Gratis (Rp 0)**")
    mode_admin_global = False
    if peran_aktif == "ADMIN":
        mode_admin_global = st.checkbox("🌐 Mode Pantau Seluruh User (Admin)", value=False)
    if st.button("🚪 Keluar (Logout)", use_container_width=True):
        catat_audit_trail(user_login["nama"], "Logout Sistem", "Keluar dari sesi kerja", "SELESAI", email_user=user_login["email"])
        st.session_state["user_aktif"] = None
        st.rerun()
    st.divider()
    st.caption("🔒 **Isolasi Data Individual:** Setiap transaksi diikat pada `Pemilik_Data_Email` sehingga berfungsi sebagai alat bantu sistem akuntansi pribadi yang aman & bebas biaya.")

# Menyaring data transaksi khusus milik individu user yang sedang login (kecuali Admin memilih pantau global)
if peran_aktif == "ADMIN" and mode_admin_global:
    df_kerja_user = df_transaksi_all.copy()
    label_isolasi = "Mode Administrator (Memantau Lintas Individu User)"
else:
    df_kerja_user = df_transaksi_all[df_transaksi_all["Pemilik_Data_Email"].str.lower() == user_login["email"].lower()].copy()
    label_isolasi = f"Ruang Kerja Terisolasi Milik: {user_login['email']}"

st.markdown(f"""
<div class="hero-banner">
    <h2>🛡️ SIA-Analyzer Pro — Ruang Kerja Sistem Akuntansi Individual (Bebas Biaya)</h2>
    <p>{label_isolasi} • Peran: {peran_aktif} • Seluruh Aktivitas Analisis & Ekspor Gratis (Rp 0)</p>
</div>
""", unsafe_allow_html=True)

# Kartu Metrik Ringkas
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Transaksi Saya", f"{len(df_kerja_user)} Entri")
m2.metric("Terposting (POSTED)", f"{int((df_kerja_user['Status_Workflow'] == 'DISETUJUI / POSTED').sum())} Entri")
m3.metric("Total Nominal Transaksi", format_rp(df_kerja_user["Nominal"].sum()))
m4.metric("Biaya Layanan Akun", "Gratis (Rp 0)")

# Susunan Tab Navigasi Lengkap
daftar_tab_judul = [
    "📋 1. Register Transaksi & Impor Excel",
    "📚 2. Buku Besar (General Ledger)",
    "📊 3. Analisis Statistik & Visualisasi",
    "🛡️ 4. Jejak Audit & Grafik Histori User"
]
if peran_aktif == "ADMIN":
    daftar_tab_judul.extend([
        "👥 5. Manajemen Admin & Operator",
        "💰 6. Monetisasi (AdSense & Afiliasi)"
    ])

tabs_utama = st.tabs(daftar_tab_judul)

# ------------------------------------------------------------------------------
# TAB 1: MANAJEMEN TRANSAKSI, TEMPLATE EXCEL, GABUNG EXCEL, EDIT, HAPUS, PDF/XLS
# ------------------------------------------------------------------------------
with tabs_utama[0]:
    st.subheader("📥 Unduh Template, Gabung Data Excel & Ekspor Laporan")
    b1, b2, b3 = st.columns(3)
    with b1:
        st.download_button(
            label="📥 Download Template Gabung Data Excel (.xlsx)",
            data=buat_template_excel_bytes(),
            file_name="Template_Gabung_Data_Transaksi.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    with b2:
        st.download_button(
            label="📥 Download Excel Semua Transaksi (.xlsx)",
            data=buat_excel_semua_bytes(df_kerja_user),
            file_name=f"SIA_Data_Transaksi_{user_login['email'].split('@')[0]}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    with b3:
        st.download_button(
            label="🖨️ Cetak PDF Semua Transaksi (.pdf)",
            data=buat_bytes_pdf_semua(df_kerja_user, user_login["email"]),
            file_name=f"SIA_Laporan_PDF_{user_login['email'].split('@')[0]}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    with st.expander("➕ Unggah & Gabung Data Excel Transaksi (.xlsx) ke Ruang Kerja Pribadi (Gratis Rp 0)"):
        file_up = st.file_uploader("Pilih file Excel (.xlsx) sesuai format Template", type=["xlsx"], key="up_xlsx_user")
        if file_up is not None and st.button("🚀 Proses, Audit & Gabungkan Data Sekarang", key="btn_gabung_xlsx"):
            try:
                df_baru_up = pd.read_excel(file_up)
                baris_hasil_up = []
                nomor_urut_mulai = len(df_transaksi_all) + 1
                for i_up, r_up in df_baru_up.iterrows():
                    nom_v = float(r_up.get("Nominal", 0))
                    if nom_v <= 0:
                        continue
                    mk = str(r_up.get("Maker", user_login["nama"])).strip()
                    ap = str(r_up.get("Approver", "")).strip() if pd.notna(r_up.get("Approver", "")) else ""
                    if not ap:
                        st_wf, cat_a = "TERVALIDASI", "Menunggu Otorisasi Approver"
                    elif mk.lower() == ap.lower():
                        st_wf, cat_a = "TERTANDA ANOMALI / DITOLAK", "Pelanggaran SoD (Maker = Approver)"
                    else:
                        st_wf, cat_a = "DISETUJUI / POSTED", "Valid & Patuh Kontrol COSO"

                    baris_hasil_up.append({
                        "No_Jurnal": f"JRN-2026-{nomor_urut_mulai + i_up:04d}",
                        "No_Dokumen": str(r_up.get("No_Dokumen", f"IMP-{i_up+1:03d}")),
                        "Tanggal": str(r_up.get("Tanggal", datetime.now().strftime("%Y-%m-%d %H:%M"))),
                        "Uraian_Kegiatan": str(r_up.get("Uraian_Kegiatan", "Transaksi Impor Excel")),
                        "Unit_Kerja": str(r_up.get("Unit_Kerja", "Unit Operasional")),
                        "Jenis_Transaksi": str(r_up.get("Jenis_Transaksi", "Pengeluaran Operasional")),
                        "Nominal": nom_v,
                        "Maker": mk,
                        "Approver": ap,
                        "Kanal_Jurnal": str(r_up.get("Kanal_Jurnal", "JK-Pengeluaran Kas")),
                        "Akun_Debit": str(r_up.get("Akun_Debit", "5101")),
                        "Akun_Kredit": str(r_up.get("Akun_Kredit", "1102")),
                        "Status_Workflow": st_wf,
                        "Catatan_Audit": cat_a,
                        "Pemilik_Data_Email": user_login["email"]
                    })
                if baris_hasil_up:
                    df_gabung_final = pd.concat([df_transaksi_all, pd.DataFrame(baris_hasil_up)], ignore_index=True)
                    simpan_transaksi_persisten(df_gabung_final)
                    catat_audit_trail(user_login["nama"], "Unggah & Gabung Data Excel", f"Menggabungkan {len(baris_hasil_up)} transaksi ({file_up.name})", "BERHASIL", email_user=user_login["email"])
                    st.success(f"Berhasil menggabungkan **{len(baris_hasil_up)}** transaksi ke ruang kerja `{user_login['email']}`!")
                    st.rerun()
            except Exception as ex_up:
                st.error(f"Gagal memproses berkas Excel: {ex_up}")

    st.divider()
    st.subheader("🔍 Filter, Pencarian, Ceklis, Edit & Hapus Register Transaksi")
    f1, f2, f3 = st.columns([1.15, 1.05, 1.05])
    with f1:
        q_tx = st.text_input("🔍 Cari Transaksi", placeholder="No. Jurnal, Dokumen, Uraian...", key="q_tx_login")
        st.caption("Pencarian instan lintas kolom nomor jurnal, bukti dokumen, unit kerja, dan catatan audit.")
    with f2:
        with st.expander("✅ Filter Status Workflow (Ceklist)", expanded=True):
            wf_list = sorted(df_kerja_user["Status_Workflow"].dropna().unique().tolist()) if len(df_kerja_user) else []
            pilih_wf = [
                wf_item for wf_item in wf_list
                if st.checkbox(wf_item, value=True, key=f"chk_wf_in_{wf_item}")
            ]
    with f3:
        with st.expander("🗂️ Filter Kanal Jurnal (Ceklist)", expanded=True):
            kn_list = sorted(df_kerja_user["Kanal_Jurnal"].dropna().unique().tolist()) if len(df_kerja_user) else []
            pilih_kn = [
                kn_item for kn_item in kn_list
                if st.checkbox(kn_item, value=True, key=f"chk_kn_in_{kn_item}")
            ]

    df_tampil = df_kerja_user[
        df_kerja_user["Status_Workflow"].isin(pilih_wf) &
        df_kerja_user["Kanal_Jurnal"].isin(pilih_kn)
    ].copy()
    if q_tx.strip():
        df_tampil = df_tampil[df_tampil.apply(lambda r: q_tx.lower() in " ".join(r.astype(str)).lower(), axis=1)]

    act1, act2, act3 = st.columns([1, 1, 1])
    with act1:
        if st.button("☑️ Ceklis All / Batal Ceklis All", key="btn_ca_tx", use_container_width=True):
            st.session_state["ceklis_all_tx"] = not st.session_state["ceklis_all_tx"]
    with act2:
        btn_simpan_edit_tx = st.button("💾 Simpan Perubahan Edit", key="btn_save_tx", use_container_width=True)
    with act3:
        btn_hapus_ceklis_tx = st.button("🗑️ Hapus Baris Terceklis", key="btn_del_tx", use_container_width=True)

    df_tx_editor = df_tampil.copy()
    df_tx_editor.insert(0, "Pilih", st.session_state["ceklis_all_tx"])
    hasil_edit_tx = st.data_editor(
        df_tx_editor,
        use_container_width=True,
        hide_index=True,
        disabled=["No_Jurnal", "Pemilik_Data_Email"],
        key="grid_tx_login"
    )

    if btn_simpan_edit_tx:
        for _, r_ed in hasil_edit_tx.iterrows():
            idx_asli = df_transaksi_all[df_transaksi_all["No_Jurnal"] == r_ed["No_Jurnal"]].index
            for kol_u in ["No_Dokumen", "Tanggal", "Uraian_Kegiatan", "Unit_Kerja", "Nominal", "Maker", "Approver", "Kanal_Jurnal", "Status_Workflow", "Catatan_Audit"]:
                df_transaksi_all.loc[idx_asli, kol_u] = r_ed[kol_u]
        simpan_transaksi_persisten(df_transaksi_all)
        catat_audit_trail(user_login["nama"], "Edit Transaksi", "Menyimpan pembaruan register transaksi", "BERHASIL", email_user=user_login["email"])
        st.success("Perubahan data transaksi berhasil disimpan permanen!")
        st.rerun()

    if btn_hapus_ceklis_tx:
        jurnal_terpilih = hasil_edit_tx[hasil_edit_tx["Pilih"] == True]["No_Jurnal"].tolist()
        if not jurnal_terpilih:
            st.warning("Centang minimal satu baris pada kolom 'Pilih' terlebih dahulu.")
        else:
            df_sisa = df_transaksi_all[~df_transaksi_all["No_Jurnal"].isin(jurnal_terpilih)].copy()
            simpan_transaksi_persisten(df_sisa)
            catat_audit_trail(user_login["nama"], "Hapus Transaksi Terceklis", f"Menghapus {len(jurnal_terpilih)} jurnal", "BERHASIL", email_user=user_login["email"])
            st.session_state["ceklis_all_tx"] = False
            st.success(f"Berhasil menghapus **{len(jurnal_terpilih)}** transaksi terceklis!")
            st.rerun()

# ------------------------------------------------------------------------------
# TAB 2: BUKU BESAR (GENERAL LEDGER) INDIVIDUAL
# ------------------------------------------------------------------------------
with tabs_utama[1]:
    st.subheader("📚 Buku Besar (General Ledger) — Akumulasi Jurnal POSTED")
    df_posted_u = df_kerja_user[df_kerja_user["Status_Workflow"] == "DISETUJUI / POSTED"].copy()
    akun_ref = [
        ("1101", "Kas Tunai Bendahara"),
        ("1102", "Bank Operasional"),
        ("1201", "Peralatan & Sarana"),
        ("2101", "Utang & Akrual"),
        ("4101", "Pendapatan Operasional"),
        ("5101", "Beban Operasional")
    ]
    rows_gl = []
    for kd, nm in akun_ref:
        d_sum = float(df_posted_u[df_posted_u["Akun_Debit"].astype(str) == kd]["Nominal"].sum())
        k_sum = float(df_posted_u[df_posted_u["Akun_Kredit"].astype(str) == kd]["Nominal"].sum())
        rows_gl.append({"Kode_Akun": kd, "Nama_Akun": nm, "Mutasi_Debit": d_sum, "Mutasi_Kredit": k_sum, "Saldo_Net": d_sum - k_sum})
    df_gl_u = pd.DataFrame(rows_gl)
    st.dataframe(df_gl_u, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 3: ANALISIS STATISTIK & VISUALISASI DATA ELEGAN
# ------------------------------------------------------------------------------
with tabs_utama[2]:
    st.subheader("📊 Analisis Statistik Deskriptif & Visualisasi Akuntansi")
    if len(df_kerja_user) == 0:
        st.info("Belum ada transaksi pada ruang kerja Anda. Silakan unggah data Excel pada Tab 1.")
    else:
        arr_u = df_kerja_user["Nominal"].to_numpy(dtype=float)
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Rata-Rata (Mean)", format_rp(np.mean(arr_u)))
        s2.metric("Median (Q2)", format_rp(np.median(arr_u)))
        s3.metric("Simpangan Baku", format_rp(np.std(arr_u, ddof=1) if len(arr_u) > 1 else 0))
        s4.metric("Rentang (Min - Max)", f"{format_rp(np.min(arr_u))} s/d {format_rp(np.max(arr_u))}")

        g1, g2 = st.columns(2)
        with g1:
            fig_u1, ax_u1 = plt.subplots(figsize=(5.5, 3.2), dpi=180)
            grp_k = df_kerja_user.groupby("Kanal_Jurnal")["Nominal"].sum() / 1e6
            ax_u1.bar(grp_k.index, grp_k.values, color="#1d4ed8", width=0.45)
            ax_u1.set_title("Total Nominal per Kanal Jurnal (Juta Rp)", fontsize=9.5, fontweight="bold")
            ax_u1.tick_params(axis="x", labelsize=7.5)
            plt.tight_layout()
            st.pyplot(fig_u1)
            plt.close(fig_u1)
        with g2:
            fig_u2, ax_u2 = plt.subplots(figsize=(5.5, 3.2), dpi=180)
            grp_w = df_kerja_user["Status_Workflow"].value_counts()
            ax_u2.bar(grp_w.index, grp_w.values, color="#059669", width=0.45)
            ax_u2.set_title("Distribusi Status Workflow Transaksi", fontsize=9.5, fontweight="bold")
            ax_u2.tick_params(axis="x", labelsize=7.5)
            plt.tight_layout()
            st.pyplot(fig_u2)
            plt.close(fig_u2)

# ------------------------------------------------------------------------------
# TAB 4: JEJAK AUDIT & GRAFIK HISTORI USER LOGIN SERTA AKTIVITAS UNGGAH USER
# ------------------------------------------------------------------------------
with tabs_utama[3]:
    st.subheader("🛡️ Grafik Histori User Login & Aktivitas Unggah Data Pengguna")
    if os.path.exists(FILE_AUDIT_LOG):
        df_log_all = pd.read_csv(FILE_AUDIT_LOG)
        if peran_aktif != "ADMIN" or not mode_admin_global:
            df_log_view = df_log_all[df_log_all["Email_User"].astype(str).str.lower() == user_login["email"].lower()].copy()
        else:
            df_log_view = df_log_all.copy()

        gh1, gh2 = st.columns(2)
        with gh1:
            df_login_hist = df_log_view[df_log_view["Aktivitas"].str.contains("Login", case=False, na=False)]
            fig_l1, ax_l1 = plt.subplots(figsize=(5.5, 3.2), dpi=180)
            if len(df_login_hist) > 0:
                cnt_l = df_login_hist["Nama_User"].value_counts()
                ax_l1.barh(cnt_l.index[::-1], cnt_l.values[::-1], color="#1e3a8a", height=0.45)
            ax_l1.set_title("Grafik Histori User Login (Frekuensi Masuk)", fontsize=9.5, fontweight="bold")
            ax_l1.set_xlabel("Jumlah Login", fontsize=8.5)
            plt.tight_layout()
            st.pyplot(fig_l1)
            plt.close(fig_l1)

        with gh2:
            df_up_hist = df_log_view[df_log_view["Aktivitas"].str.contains("Unggah|Edit|Hapus|Registrasi", case=False, na=False)]
            fig_l2, ax_l2 = plt.subplots(figsize=(5.5, 3.2), dpi=180)
            if len(df_up_hist) > 0:
                cnt_u = df_up_hist["Nama_User"].value_counts()
                ax_l2.barh(cnt_u.index[::-1], cnt_u.values[::-1], color="#0d9488", height=0.45)
            ax_l2.set_title("Grafik Histori Aktivitas User (Unggah & Olah Data)", fontsize=9.5, fontweight="bold")
            ax_l2.set_xlabel("Jumlah Aktivitas", fontsize=8.5)
            plt.tight_layout()
            st.pyplot(fig_l2)
            plt.close(fig_l2)

        st.dataframe(df_log_view.iloc[::-1], use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada riwayat aktivitas tercatat.")

# ------------------------------------------------------------------------------
# TAB 5 & TAB 6 (KHUSUS ADMINISTRATOR)
# ------------------------------------------------------------------------------
if peran_aktif == "ADMIN":
    with tabs_utama[4]:
        st.subheader("👥 Manajemen Pengguna: Tambah Admin & Operator (Data Tersimpan Permanen • Bebas Biaya)")
        with st.form("form_tambah_admin_operator", clear_on_submit=True):
            c_n, c_e, c_r = st.columns([1.2, 1.2, 0.8])
            nama_baru_adm = c_n.text_input("Nama Lengkap Admin / Operator")
            email_baru_adm = c_e.text_input("Email Institusi / Pengguna")
            role_baru_adm = c_r.selectbox("Peran Akses", ["ADMIN", "OPERATOR"])
            simpan_adm_btn = st.form_submit_button("💾 Simpan Akun Admin / Operator Permanen (Gratis Rp 0)")
            if simpan_adm_btn:
                if not nama_baru_adm.strip() or "@" not in email_baru_adm:
                    st.warning("Isi Nama Lengkap dan Email yang valid.")
                else:
                    semua_u = muat_users_persisten()
                    em_target = email_baru_adm.strip().lower()
                    if any(u["email"].lower() == em_target for u in semua_u):
                        st.error("Email sudah terdaftar di sistem.")
                    else:
                        semua_u.append({
                            "nama": nama_baru_adm.strip(),
                            "email": em_target,
                            "role": role_baru_adm,
                            "aktif": True,
                            "biaya_layanan": "Gratis (Rp 0)",
                            "sumber_daftar": "Panel Admin",
                            "waktu_daftar": datetime.now().strftime("%Y-%m-%d %H:%M")
                        })
                        simpan_users_persisten(semua_u)
                        catat_audit_trail(user_login["nama"], f"Tambah Akun {role_baru_adm}", em_target, "TERSIMPAN PERMANEN", email_user=user_login["email"])
                        st.success(f"Akun **{nama_baru_adm}** ({role_baru_adm}) berhasil disimpan permanen!")
                        st.rerun()

        df_users_all = pd.DataFrame(muat_users_persisten())
        for kol_w, val_w in [("biaya_layanan", "Gratis (Rp 0)"), ("sumber_daftar", "Sistem Utama"), ("waktu_daftar", "2026-01-01 08:00")]:
            if kol_w not in df_users_all.columns:
                df_users_all[kol_w] = val_w

        st.divider()
        st.markdown("### 🛡️ Tabel Kelola Akun Admin & Operator (Pencarian, Filter, Ceklis, Edit & Hapus)")
        df_adm_only = df_users_all[df_users_all["role"].isin(["ADMIN", "OPERATOR"])].copy()
        fa1, fa2, fa3 = st.columns([1.2, 1, 1])
        q_adm = fa1.text_input("🔍 Cari Admin/Operator", key="q_adm")
        with fa2:
            with st.expander("✅ Filter Peran (Ceklist)", expanded=True):
                f_role_adm = [r_it for r_it in ["ADMIN", "OPERATOR"] if st.checkbox(r_it, value=True, key=f"chk_role_adm_{r_it}")]
        with fa3:
            with st.expander("✅ Filter Status Aktif (Ceklist)", expanded=True):
                f_stat_adm = []
                if st.checkbox("Aktif (True)", value=True, key="chk_stat_adm_t"):
                    f_stat_adm.append(True)
                if st.checkbox("Nonaktif (False)", value=True, key="chk_stat_adm_f"):
                    f_stat_adm.append(False)

        df_adm_filt = df_adm_only[df_adm_only["role"].isin(f_role_adm) & df_adm_only["aktif"].isin(f_stat_adm)].copy()
        if q_adm.strip():
            df_adm_filt = df_adm_filt[df_adm_filt.apply(lambda r: q_adm.lower() in " ".join(r.astype(str)).lower(), axis=1)]

        ba1, ba2, ba3 = st.columns(3)
        if ba1.button("☑️ Ceklis All Admin/Op", key="ca_adm_btn", use_container_width=True):
            st.session_state["ceklis_all_adm"] = not st.session_state["ceklis_all_adm"]
        save_adm_ed = ba2.button("💾 Simpan Edit Admin/Op", key="sv_adm_btn", use_container_width=True)
        del_adm_ed = ba3.button("🗑️ Hapus Terceklis Admin/Op", key="dl_adm_btn", use_container_width=True)

        df_adm_ed = df_adm_filt.copy()
        df_adm_ed.insert(0, "Pilih", st.session_state["ceklis_all_adm"])
        res_adm = st.data_editor(df_adm_ed, use_container_width=True, hide_index=True, disabled=["email", "biaya_layanan", "sumber_daftar", "waktu_daftar"], key="grid_adm_op")

        if save_adm_ed:
            semua_u = muat_users_persisten()
            peta_ed = {r["email"].lower(): r for _, r in res_adm.iterrows()}
            for u in semua_u:
                if u["email"].lower() in peta_ed:
                    u["nama"] = peta_ed[u["email"].lower()]["nama"]
                    u["role"] = peta_ed[u["email"].lower()]["role"]
                    u["aktif"] = bool(peta_ed[u["email"].lower()]["aktif"])
            simpan_users_persisten(semua_u)
            st.success("Perubahan data Admin & Operator tersimpan permanen!")
            st.rerun()

        if del_adm_ed:
            hapus_em = [r["email"].lower() for _, r in res_adm.iterrows() if r["Pilih"] and r["email"].lower() != user_login["email"].lower()]
            if not hapus_em:
                st.warning("Pilih minimal satu akun selain akun Admin yang sedang Anda gunakan.")
            else:
                semua_u = [u for u in muat_users_persisten() if u["email"].lower() not in hapus_em]
                simpan_users_persisten(semua_u)
                st.session_state["ceklis_all_adm"] = False
                st.success(f"Berhasil menghapus {len(hapus_em)} akun Admin/Operator.")
                st.rerun()

        st.divider()
        st.markdown("### 👤 Tabel Kelola User Registrasi Mandiri (Pencarian, Filter, Ceklis, Edit & Hapus)")
        df_usr_only = df_users_all[df_users_all["role"] == "USER"].copy()
        fu1, fu2 = st.columns([1.5, 1])
        q_usr = fu1.text_input("🔍 Cari User Registrasi", key="q_usr")
        with fu2:
            with st.expander("✅ Filter Status Aktif User (Ceklist)", expanded=True):
                f_stat_usr = []
                if st.checkbox("User Aktif", value=True, key="chk_stat_usr_t"):
                    f_stat_usr.append(True)
                if st.checkbox("User Nonaktif", value=True, key="chk_stat_usr_f"):
                    f_stat_usr.append(False)

        df_usr_filt = df_usr_only[df_usr_only["aktif"].isin(f_stat_usr)].copy()
        if q_usr.strip():
            df_usr_filt = df_usr_filt[df_usr_filt.apply(lambda r: q_usr.lower() in " ".join(r.astype(str)).lower(), axis=1)]

        bu1, bu2, bu3 = st.columns(3)
        if bu1.button("☑️ Ceklis All User", key="ca_usr_btn", use_container_width=True):
            st.session_state["ceklis_all_usr"] = not st.session_state["ceklis_all_usr"]
        save_usr_ed = bu2.button("💾 Simpan Edit User", key="sv_usr_btn", use_container_width=True)
        del_usr_ed = bu3.button("🗑️ Hapus Terceklis User", key="dl_usr_btn", use_container_width=True)

        df_usr_ed = df_usr_filt.copy()
        df_usr_ed.insert(0, "Pilih", st.session_state["ceklis_all_usr"])
        res_usr = st.data_editor(df_usr_ed, use_container_width=True, hide_index=True, disabled=["email", "biaya_layanan", "sumber_daftar", "waktu_daftar"], key="grid_usr_reg")

        if save_usr_ed:
            semua_u = muat_users_persisten()
            peta_u = {r["email"].lower(): r for _, r in res_usr.iterrows()}
            for u in semua_u:
                if u["email"].lower() in peta_u:
                    u["nama"] = peta_u[u["email"].lower()]["nama"]
                    u["role"] = peta_u[u["email"].lower()]["role"]
                    u["aktif"] = bool(peta_u[u["email"].lower()]["aktif"])
            simpan_users_persisten(semua_u)
            st.success("Perubahan data User Registrasi tersimpan permanen!")
            st.rerun()

        if del_usr_ed:
            hapus_u_em = [r["email"].lower() for _, r in res_usr.iterrows() if r["Pilih"]]
            if not hapus_u_em:
                st.warning("Centang minimal satu baris user yang akan dihapus.")
            else:
                semua_u = [u for u in muat_users_persisten() if u["email"].lower() not in hapus_u_em]
                simpan_users_persisten(semua_u)
                st.session_state["ceklis_all_usr"] = False
                st.success(f"Berhasil menghapus {len(hapus_u_em)} akun User Registrasi.")
                st.rerun()

    with tabs_utama[5]:
        st.subheader("💰 Pengaturan Monetisasi Web (Google AdSense CPM/CPC & Afiliasi Taat Hukum)")
        st.caption("Mendukung keberlanjutan platform gratis (Rp 0) bagi pengguna dengan tetap mematuhi UUD 1945, UU ITE, UU PDP, UU Perlindungan Konsumen, PP PMSE, dan Perpajakan Nasional.")
        with st.form("form_konfig_monetisasi"):
            mc1, mc2 = st.columns(2)
            ads_on = mc1.checkbox("Aktifkan Slot Iklan Google AdSense", value=cfg_monetisasi.get("ads_aktif", True))
            af_on = mc2.checkbox("Aktifkan Widget Afiliasi Pemasaran", value=cfg_monetisasi.get("afiliasi_aktif", True))
            pub_id = mc1.text_input("Google AdSense Publisher ID", value=cfg_monetisasi.get("publisher_id", "pub-9876543210987654"))
            slot_id = mc2.text_input("Ad Slot ID", value=cfg_monetisasi.get("slot_id", "1122334455"))
            cpm_v = mc1.number_input("Estimasi Tarif CPM (Rp per 1.000 Tayangan)", value=float(cfg_monetisasi.get("tarif_cpm_rp", 15000.0)), step=1000.0)
            cpc_v = mc2.number_input("Estimasi Tarif CPC (Rp per Klik Iklan)", value=float(cfg_monetisasi.get("tarif_cpc_rp", 1200.0)), step=100.0)
            j_sp = st.text_input("Judul Konten Sponsor", value=cfg_monetisasi.get("judul_sponsor", ""))
            d_sp = st.text_input("Deskripsi Konten Sponsor", value=cfg_monetisasi.get("deskripsi_sponsor", ""))
            u_sp = st.text_input("URL Destinasi Sponsor (Wajib HTTPS)", value=cfg_monetisasi.get("target_url_sponsor", "https://iaiglobal.or.id"))

            if st.form_submit_button("💾 Validasi Hukum & Simpan Pengaturan Monetisasi"):
                lolos_hukum, pesan_hukum = validasi_kepatuhan_hukum_monetisasi(f"{j_sp} {d_sp}", u_sp)
                if not lolos_hukum:
                    st.error(pesan_hukum)
                else:
                    cfg_monetisasi.update({
                        "ads_aktif": ads_on,
                        "afiliasi_aktif": af_on,
                        "publisher_id": pub_id.strip(),
                        "slot_id": slot_id.strip(),
                        "tarif_cpm_rp": cpm_v,
                        "tarif_cpc_rp": cpc_v,
                        "judul_sponsor": j_sp.strip(),
                        "deskripsi_sponsor": d_sp.strip(),
                        "target_url_sponsor": u_sp.strip()
                    })
                    simpan_json_aman(FILE_MONETISASI, cfg_monetisasi)
                    st.success(f"{pesan_hukum} — Pengaturan monetisasi berhasil disimpan!")

        if os.path.exists(FILE_MONETISASI_LOG):
            df_mlog = pd.read_csv(FILE_MONETISASI_LOG)
            bruto_rp = float(df_mlog["Estimasi_Pendapatan_Rp"].sum())
            pph_final = bruto_rp * 0.005  # Simulasi PPh Final 0,5% (PP No. 55/2022)
            k1, k2, k3 = st.columns(3)
            k1.metric("Total Interaksi Monetisasi", f"{len(df_mlog)} Event")
            k2.metric("Estimasi Pendapatan Bruto", format_rp(bruto_rp))
            k3.metric("Cadangan PPh Final (0,5%)", format_rp(pph_final))
            st.dataframe(df_mlog.iloc[::-1], use_container_width=True, hide_index=True)

render_slot_iklan_dan_afiliasi(cfg_monetisasi)
render_footer_legal()
