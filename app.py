# ==============================================================================
# APLIKASI WEB STREAMLIT: ANALISIS SISTEM AKUNTANSI (SIA-ANALYZER PRO)
# Fitur Lengkap: Antarmuka Elegan & Responsif, Pencarian, Filter, Ceklis,
#                Ceklis All, Edit, Hapus, Cetak PDF Semua & Download Excel Semua
# ==============================================================================
import os  # Mengimpor modul os untuk navigasi sistem berkas dan folder
import io  # Mengimpor modul io untuk aliran memori biner Excel & PDF
import numpy as np  # Mengimpor NumPy untuk komputasi statistik & data baseline
import pandas as pd  # Mengimpor Pandas untuk manipulasi tabel akuntansi
import matplotlib  # Mengimpor Matplotlib untuk pembuatan grafik laporan
matplotlib.use("Agg")  # Menggunakan backend non-interaktif Agg agar aman & anti layar hitam di Streamlit Cloud
import matplotlib.pyplot as plt  # Mengimpor pyplot untuk merender grafik statistik
from matplotlib.backends.backend_pdf import PdfPages  # Mengimpor PdfPages untuk ekspor PDF multi-halaman
import streamlit as st  # Mengimpor Streamlit sebagai kerangka kerja antarmuka web
from datetime import datetime  # Mengimpor datetime untuk pencatatan stempel waktu
from audit_engine import proses_audit_dan_buku_besar, ENGINE_VERSION  # Mengimpor modul mesin audit internal

# Konfigurasi halaman utama aplikasi web Streamlit agar responsif di seluruh perangkat
st.set_page_config(
    page_title="SIA-Analyzer Pro | Aplikasi Analisis Sistem Akuntansi",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="auto"  # Otomatis menyesuaikan sidebar pada HP, tablet, maupun laptop
)

# Menyuntikkan CSS tema terang elegan, tipografi modern, kartuKPI bersih & responsif multi-perangkat
st.markdown("""
<style>
    /* Latar belakang utama terang & tipografi presisi */
    .stApp { background-color: #f8fafc; color: #0f172a; font-family: 'Inter', -apple-system, sans-serif; }
    section[data-testid="stSidebar"] { background-color: #f1f5f9; border-right: 1px solid #cbd5e1; }

    /* Hero Banner Header Gradien Profesional */
    .hero-sia {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #0369a1 100%);
        color: #ffffff;
        padding: 1.4rem 1.8rem;
        border-radius: 16px;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .hero-sia h1 { color: #ffffff !important; font-size: 1.55rem; margin: 0 0 0.35rem 0; font-weight: 700; }
    .hero-sia p { color: #e2e8f0; font-size: 0.88rem; margin: 0; }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.15);
        color: #f8fafc;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
        margin-top: 0.6rem;
        margin-right: 0.4rem;
    }

    /* Gaya Kartu Metrik KPI Elegan */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #2563eb;
        padding: 14px 16px;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }

    /* Optimasi responsif layar HP / tablet & koneksi bandwidth rendah */
    @media (max-width: 768px) {
        .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; padding-top: 0.8rem !important; }
        .hero-sia { padding: 1rem 1.1rem; }
        .hero-sia h1 { font-size: 1.22rem !important; }
    }
</style>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Direktori akar tempat app.py berada
DATA_DIR = os.path.join(BASE_DIR, "data_storage")  # Folder penyimpanan data persisten terpisah dari kode
os.makedirs(DATA_DIR, exist_ok=True)  # Membuat folder data_storage secara otomatis jika belum ada
DB_FILE = os.path.join(DATA_DIR, "database_transaksi_aktif.xlsx")  # File database transaksi aktif
AUDIT_LOG_FILE = os.path.join(DATA_DIR, "audit_trail_aktivitas.csv")  # File log jejak audit pengguna

@st.cache_data(ttl=300, show_spinner=False)
def jalankan_audit_tercache(df_json_str, batas_nom, j_mulai, j_selesai):
    """Menyimpan hasil komputasi audit di cache memori agar responsif pada jaringan kurang stabil."""
    df_lokal = pd.read_json(io.StringIO(df_json_str), orient="split")
    return proses_audit_dan_buku_besar(df_lokal, batas_nom, j_mulai, j_selesai)

def bangkitkan_data_baseline_otomatis():
    """Membangkitkan dataset baseline bersih secara otomatis saat pertama dijalankan di cloud."""
    np.random.seed(2026)
    kegiatan_list = [
        ("Penertiban Kawasan Zona Pelabuhan & Dermaga", "JK-Pengeluaran Kas", "BKK", "5101", "Beban Operasional Lapangan", "1102", "Bank Operasional"),
        ("Patroli Pengamanan Aset Vital & Gudang Logistik", "JK-Pengeluaran Kas", "BKK", "5101", "Beban Operasional Lapangan", "1101", "Kas Bendahara Pengeluaran"),
        ("Penerimaan PNBP Denda Administrasi Penertiban", "JK-Penerimaan Kas", "BKM", "1102", "Bank Operasional", "4101", "Pendapatan Penerimaan Negara/PNBP"),
        ("Pengadaan Perlengkapan Taktis & Komunikasi Lapangan", "JK-Pembelian", "INV", "1201", "Peralatan & Perlengkapan", "2101", "Utang Usaha Pihak Ketiga"),
        ("Operasi Penertiban Terpadu Lintas Sektor", "Jurnal Umum", "BERITA_ACARA", "5102", "Beban Penertiban & Hukum", "1102", "Bank Operasional")
    ]
    pihak_list = ["PT Mitra Garda Nusantara", "CV Bhakti Pratama Logistik", "PT Samudera Aman Sentosa", "UD Karya Mandiri Teknik"]
    staf_maker = ["Andi Pratama, S.Ak (Staf)", "Rina Marlina, S.Ak (Staf)"]
    pejabat_approver = ["Drs. Hendra Wijaya, M.Si (Kabag)", "Siti Aminah, M.Ak (PPK)"]
    rows = []
    for i in range(1, 16):
        keg, kanal, jns_dok, ak_d, nm_d, ak_k, nm_k = kegiatan_list[(i - 1) % len(kegiatan_list)]
        maker = staf_maker[(i - 1) % len(staf_maker)]
        approver = pejabat_approver[(i - 1) % len(pejabat_approver)]
        nom_d = float(np.random.choice([12500000, 18000000, 24500000, 32000000]))
        nom_k = nom_dok = nom_d
        tgl_tx = f"2026-01-{(i % 25) + 1:02d}"
        jam_tx = f"{8 + (i % 8):02d}:15"
        no_bukti = f"{jns_dok}-DIRPAM-2026-{i:03d}"
        lampiran = "TERVERIFIKASI (PDF/SCAN)"
        if i == 5:
            approver = maker
            nom_d = nom_k = nom_dok = 68500000.0
            jam_tx = "22:40"
        elif i == 10:
            no_bukti = "BKK-DIRPAM-2026-008"
            approver = ""
        elif i == 12:
            tgl_tx = "2025-12-29"
        elif i == 14:
            nom_k = nom_d - 1500000.0
        rows.append({
            "No_Urut": i, "No_Dokumen_Bukti": no_bukti, "Jenis_Dokumen_Sumber": jns_dok,
            "Kanal_Jurnal": kanal, "Tipe_Jurnal": "NORMAL", "Tanggal_Kegiatan": tgl_tx,
            "Tanggal_Dokumen_Dasar": tgl_tx, "Waktu_Input": jam_tx,
            "Uraian_Kegiatan_Penertiban": f"{keg} - Tahap {i}",
            "Pihak_Ketiga": pihak_list[(i - 1) % len(pihak_list)], "Unit_Pelaksana": "Direktorat Pengamanan",
            "Kode_Akun_Debit": ak_d, "Nama_Akun_Debit": nm_d, "Nominal_Debit": nom_d,
            "Kode_Akun_Kredit": ak_k, "Nama_Akun_Kredit": nm_k, "Nominal_Kredit": nom_k,
            "Nominal_Transaksi": nom_d, "Nominal_Dokumen_Dasar": nom_dok,
            "Status_Lampiran_Bukti": lampiran, "Pembuat_Dokumen_Maker": maker,
            "Pejabat_Penyetuju_Approver": approver
        })
    df_init = pd.DataFrame(rows)
    df_init.to_excel(DB_FILE, index=False)
    return df_init

def catat_audit_trail(aktor, aktivitas, objek, hasil):
    """Mencatat jejak audit setiap perubahan data secara persisten ke CSV."""
    baris_log = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Aktor_Pengguna": aktor, "Aktivitas": aktivitas,
        "Objek_Target": objek, "Hasil_Status": hasil
    }])
    if os.path.exists(AUDIT_LOG_FILE):
        df_log_lama = pd.read_csv(AUDIT_LOG_FILE)
        pd.concat([baris_log, df_log_lama], ignore_index=True).to_csv(AUDIT_LOG_FILE, index=False)
    else:
        baris_log.to_csv(AUDIT_LOG_FILE, index=False)

def bangun_template_gabung_excel_bytes():
    """Membangun file template Excel (.xlsx) baku dengan panduan kolom & kode COA yang sah."""
    buffer_tpl = io.BytesIO()
    df_contoh_tpl = pd.DataFrame([{
        "No_Dokumen_Bukti": "BKK-DIRPAM-2026-101",
        "Jenis_Dokumen_Sumber": "BKK",
        "Kanal_Jurnal": "JK-Pengeluaran Kas",
        "Tipe_Jurnal": "NORMAL",
        "Tanggal_Kegiatan": "2026-01-28",
        "Tanggal_Dokumen_Dasar": "2026-01-28",
        "Waktu_Input": "10:30",
        "Uraian_Kegiatan_Penertiban": "Contoh: Patroli Pengamanan Zona Pelabuhan",
        "Pihak_Ketiga": "PT Mitra Garda Nusantara",
        "Unit_Pelaksana": "Direktorat Pengamanan",
        "Kode_Akun_Debit": "5101",
        "Nama_Akun_Debit": "Beban Operasional Lapangan",
        "Nominal_Debit": 15000000.0,
        "Kode_Akun_Kredit": "1102",
        "Nama_Akun_Kredit": "Bank Operasional",
        "Nominal_Kredit": 15000000.0,
        "Nominal_Transaksi": 15000000.0,
        "Nominal_Dokumen_Dasar": 15000000.0,
        "Status_Lampiran_Bukti": "TERVERIFIKASI (PDF/SCAN)",
        "Pembuat_Dokumen_Maker": "Andi Pratama, S.Ak (Staf)",
        "Pejabat_Penyetuju_Approver": "Drs. Hendra Wijaya, M.Si (Kabag)"
    }])
    df_petunjuk_tpl = pd.DataFrame([
        {"Kolom": "No_Dokumen_Bukti", "Aturan_Pengisian": "Wajib unik (tidak boleh duplikat), misal: BKK-DIRPAM-2026-101"},
        {"Kolom": "Jenis_Dokumen_Sumber", "Aturan_Pengisian": "Pilih salah satu: BKK, BKM, INV, KWITANSI, NOTA, BERITA_ACARA"},
        {"Kolom": "Kanal_Jurnal", "Aturan_Pengisian": "JK-Pengeluaran Kas, JK-Penerimaan Kas, JK-Pembelian, atau Jurnal Umum"},
        {"Kolom": "Tanggal_Kegiatan", "Aturan_Pengisian": "Format ISO YYYY-MM-DD (harus >= 2026-01-01 agar tidak ditolak cut-off)"},
        {"Kolom": "Waktu_Input", "Aturan_Pengisian": "Format HH:MM dalam jam kerja normal (08:00 s/d 17:00)"},
        {"Kolom": "Kode_Akun_Debit / Kredit", "Aturan_Pengisian": "1101 (Kas), 1102 (Bank), 1103 (Piutang), 1201 (Peralatan), 2101 (Utang), 3101 (Ekuitas), 4101 (Pendapatan), 5101 (Beban Ops), 5102 (Beban Penertiban)"},
        {"Kolom": "Nominal_Debit & Kredit", "Aturan_Pengisian": "Wajib seimbang (Nominal_Debit == Nominal_Kredit == Nominal_Transaksi)"},
        {"Kolom": "Maker & Approver", "Aturan_Pengisian": "Pejabat_Penyetuju_Approver wajib terisi dan tidak boleh sama dengan Maker"}
    ])
    with pd.ExcelWriter(buffer_tpl, engine="openpyxl") as writer:
        df_contoh_tpl.to_excel(writer, sheet_name="Template_Input_Transaksi", index=False)
        df_petunjuk_tpl.to_excel(writer, sheet_name="Petunjuk_Pengisian_Kolom", index=False)
    return buffer_tpl.getvalue()

def bangun_semua_excel_bytes(df_mentah, df_audit_full, df_gl_rekap, df_sop_skor, df_stat_ringkas):
    """Membangun berkas Excel multi-sheet lengkap untuk seluruh hasil analisis."""
    buffer_excel = io.BytesIO()
    with pd.ExcelWriter(buffer_excel, engine="openpyxl") as writer:
        df_mentah.to_excel(writer, sheet_name="01_Data_Transaksi_Asli", index=False)
        df_audit_full.to_excel(writer, sheet_name="02_Hasil_Validasi_Audit", index=False)
        df_gl_rekap.to_excel(writer, sheet_name="03_Buku_Besar_Posted", index=False)
        df_sop_skor.to_excel(writer, sheet_name="04_Evaluasi_7_Aspek_SOP", index=False)
        df_stat_ringkas.to_excel(writer, sheet_name="05_Statistik_Deskriptif", index=False)
        if os.path.exists(AUDIT_LOG_FILE):
            pd.read_csv(AUDIT_LOG_FILE).to_excel(writer, sheet_name="06_Audit_Trail_Log", index=False)
    return buffer_excel.getvalue()

def bangun_semua_pdf_bytes(df_audit_full, df_gl_rekap, df_sop_skor, total_skor_sop):
    """Membangun dokumen PDF resmi multi-halaman berisi ikhtisar audit, SOP, Buku Besar & grafik."""
    buffer_pdf = io.BytesIO()
    df_posted = df_audit_full[df_audit_full["Status_Workflow"].str.contains("POSTED")]
    df_ditolak = df_audit_full[df_audit_full["Status_Workflow"].str.contains("DITOLAK")]
    with PdfPages(buffer_pdf) as pdf:
        fig_p1, ax_p1 = plt.subplots(figsize=(11, 8.5))
        ax_p1.axis("off")
        teks_hal1 = "\n".join([
            "LAPORAN LENGKAP APLIKASI ANALISIS SISTEM AKUNTANSI (SIA-ANALYZER PRO)",
            "=" * 82,
            f"Waktu Cetak Laporan     : {datetime.now().strftime('%Y-%m-%d %H:%M:%S WIB')}",
            f"Versi Mesin Audit       : v{ENGINE_VERSION}",
            "",
            "I. IKHTISAR VALIDASI INTEGRITAS & PENGENDALIAN INTERNAL",
            f"   - Total Jurnal Diperiksa     : {len(df_audit_full)} Transaksi (Rp {df_audit_full['Nominal_Transaksi'].sum():,.2f})",
            f"   - Lolos & Terposting (POSTED): {len(df_posted)} Transaksi (Rp {df_posted['Nominal_Transaksi'].sum():,.2f})",
            f"   - Ditolak / Anomali Kritis   : {len(df_ditolak)} Transaksi",
            f"   - Rata-Rata Nominal (Mean)   : Rp {df_audit_full['Nominal_Transaksi'].mean():,.2f}",
            f"   - Nilai Tengah (Median Q2)   : Rp {df_audit_full['Nominal_Transaksi'].median():,.2f}",
            "",
            "II. HASIL EVALUASI 7 ASPEK KELAYAKAN SISTEM & SOP",
            f"   - Skor Kelayakan Kumulatif   : {total_skor_sop:.2f} / 100.00",
            f"   - Predikat Kelayakan         : {'SANGAT BAIK' if total_skor_sop >= 85 else 'CUKUP / PERLU PERBAIKAN'}",
            "",
            "III. RINGKASAN MUTASI BUKU BESAR TERPOSTING",
            f"   - Total Akun Teraktivasi     : {len(df_gl_rekap)} Akun Buku Besar",
            f"   - Total Mutasi Debit Posted  : Rp {df_gl_rekap['Total_Mutasi_Debit'].sum():,.2f}",
            f"   - Total Mutasi Kredit Posted : Rp {df_gl_rekap['Total_Mutasi_Kredit'].sum():,.2f}",
        ])
        ax_p1.text(0.04, 0.94, teks_hal1, transform=ax_p1.transAxes, fontsize=10, va="top", family="monospace")
        pdf.savefig(fig_p1, bbox_inches="tight")
        plt.close(fig_p1)

        fig_p2, (ax_g1, ax_g2) = plt.subplots(1, 2, figsize=(11, 5.0))
        rekap_kanal = df_audit_full.groupby("Kanal_Jurnal")["Nominal_Transaksi"].sum() / 1e6
        ax_g1.bar(rekap_kanal.index, rekap_kanal.values, color="#1d4ed8", width=0.5)
        ax_g1.set_title("Total Nilai Transaksi per Kanal Jurnal (Juta Rp)", fontsize=10, fontweight="bold")
        ax_g1.tick_params(axis="x", rotation=20, labelsize=8)

        ax_g2.barh(df_sop_skor["Aspek_SOP"], df_sop_skor["Nilai_Tertimbang"], color="#0d9488", height=0.55)
        ax_g2.invert_yaxis()
        ax_g2.set_title("Kontribusi Nilai Tertimbang 7 Aspek SOP", fontsize=10, fontweight="bold")
        ax_g2.tick_params(axis="y", labelsize=8)
        plt.tight_layout()
        pdf.savefig(fig_p2, bbox_inches="tight")
        plt.close(fig_p2)
    return buffer_pdf.getvalue()

# Render Hero Banner Header Profesional
st.markdown(f"""
<div class="hero-sia">
    <h1>📊 SIA-Analyzer Pro — Aplikasi Analisis Sistem Akuntansi</h1>
    <p>Platform Audit Pengendalian Internal, Validasi Double-Entry, Pembukuan Buku Besar & Evaluasi 7 Aspek SOP</p>
    <div>
        <span class="hero-badge">Mesin Audit v{ENGINE_VERSION}</span>
        <span class="hero-badge">Responsif Multi-Perangkat</span>
        <span class="hero-badge">Mode Tahan Jaringan Tidak Stabil (Cached)</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar Parameter Kontrol Internal & Penilaian 7 Aspek SOP
st.sidebar.header("⚙️ Parameter Kontrol & SOP")
batas_nominal = st.sidebar.number_input("Ambang Batas Nominal Tinggi (Rp)", min_value=1000000, value=50000000, step=5000000)
jam_mulai = st.sidebar.text_input("Jam Kerja Mulai (HH:MM)", value="08:00")
jam_selesai = st.sidebar.text_input("Jam Kerja Selesai (HH:MM)", value="17:00")

st.sidebar.divider()
st.sidebar.subheader("📋 Penilaian 7 Aspek Kelayakan SOP")
aspek_sop_global = [
    ("1. Pencatatan (COA & Double-Entry)", 15, st.sidebar.slider("Skor Pencatatan", 1.0, 5.0, 4.5, 0.5)),
    ("2. Otorisasi (Persetujuan Berjenjang)", 15, st.sidebar.slider("Skor Otorisasi", 1.0, 5.0, 4.0, 0.5)),
    ("3. Pemisahan Tugas (SoD)", 20, st.sidebar.slider("Skor Pemisahan Tugas", 1.0, 5.0, 3.5, 0.5)),
    ("4. Bukti Transaksi (Document Matching)", 15, st.sidebar.slider("Skor Bukti Transaksi", 1.0, 5.0, 4.0, 0.5)),
    ("5. Rekonsiliasi (BB vs Pembantu)", 15, st.sidebar.slider("Skor Rekonsiliasi", 1.0, 5.0, 4.5, 0.5)),
    ("6. Pelaporan (Period Cutoff & Neraca)", 10, st.sidebar.slider("Skor Pelaporan", 1.0, 5.0, 4.5, 0.5)),
    ("7. Keamanan Data (Backup & SHA-256)", 10, st.sidebar.slider("Skor Keamanan Data", 1.0, 5.0, 5.0, 0.5))
]

# Menyusun tabel skor 7 aspek SOP secara dinamis dari input slider pengguna
df_sop_ui = pd.DataFrame([
    {"Aspek_SOP": nama, "Bobot_%": bbt, "Skor_1_5": skr, "Nilai_Tertimbang": round((skr / 5.0) * bbt, 2)}
    for nama, bbt, skr in aspek_sop_global
])
total_skor_ui = float(df_sop_ui["Nilai_Tertimbang"].sum())  # Menghitung total skor kelayakan SOP (0-100)
st.sidebar.metric("Total Skor Kelayakan SOP", f"{total_skor_ui:.2f} / 100")

# Memuat database transaksi aktif atau membangkitkan data baseline bersih otomatis jika belum tersedia
if os.path.exists(DB_FILE):
    df_db = pd.read_excel(DB_FILE)
else:
    df_db = bangkitkan_data_baseline_otomatis()

# Menyimpan salinan penyangga di session_state agar tahan gangguan jaringan sesaat
st.session_state["buffer_data_lokal"] = df_db.copy()

# Menjalankan mesin audit internal dengan cache memori agar cepat dan responsif
df_hasil_audit, df_gl = jalankan_audit_tercache(
    df_db.to_json(orient="split"), float(batas_nominal), jam_mulai, jam_selesai
)

# Menyusun ringkasan statistik deskriptif untuk tampilan Tab 3 & ekspor Excel/PDF
seri_nom_ui = pd.to_numeric(df_hasil_audit["Nominal_Transaksi"], errors="coerce").dropna()
q1_ui = float(np.percentile(seri_nom_ui, 25)) if len(seri_nom_ui) > 0 else 0.0
med_ui = float(np.percentile(seri_nom_ui, 50)) if len(seri_nom_ui) > 0 else 0.0
q3_ui = float(np.percentile(seri_nom_ui, 75)) if len(seri_nom_ui) > 0 else 0.0
iqr_ui = q3_ui - q1_ui
df_stat_ui = pd.DataFrame([
    {"Parameter_Statistik": "Total Populasi Transaksi (N)", "Nilai": f"{len(seri_nom_ui)} Transaksi"},
    {"Parameter_Statistik": "Total Nilai Agregat (Sum)", "Nilai": f"Rp {seri_nom_ui.sum():,.2f}"},
    {"Parameter_Statistik": "Rata-Rata Aritmatika (Mean)", "Nilai": f"Rp {seri_nom_ui.mean():,.2f}"},
    {"Parameter_Statistik": "Simpangan Baku (Std. Dev)", "Nilai": f"Rp {seri_nom_ui.std():,.2f}"},
    {"Parameter_Statistik": "Kuartil 1 (Q1 - 25%)", "Nilai": f"Rp {q1_ui:,.2f}"},
    {"Parameter_Statistik": "Nilai Tengah (Median / Q2)", "Nilai": f"Rp {med_ui:,.2f}"},
    {"Parameter_Statistik": "Kuartil 3 (Q3 - 75%)", "Nilai": f"Rp {q3_ui:,.2f}"},
    {"Parameter_Statistik": "Batas Outlier Tukey (Q3 + 1.5 IQR)", "Nilai": f"Rp {(q3_ui + 1.5 * iqr_ui):,.2f}"}
])

# Bilah Unggah Data, Unduh Template & Tombol Ekspor Global
col_top1, col_top2, col_top3, col_top4 = st.columns([2.2, 1.1, 1.1, 1.1])
with col_top1:
    file_upload = st.file_uploader("📤 Unggah / Gabung Data Excel Transaksi (.xlsx)", type=["xlsx"])
    if file_upload is not None:
        df_baru = pd.read_excel(file_upload)
        kolom_wajib_tpl = ["No_Dokumen_Bukti", "Tanggal_Kegiatan", "Nominal_Debit", "Nominal_Kredit"]
        kolom_kurang = [k for k in kolom_wajib_tpl if k not in df_baru.columns]
        if kolom_kurang:
            st.error(f"Format file tidak sesuai template! Kolom wajib berikut tidak ditemukan: {', '.join(kolom_kurang)}")
        else:
            if "Nominal_Transaksi" not in df_baru.columns:
                df_baru["Nominal_Transaksi"] = pd.to_numeric(df_baru["Nominal_Debit"], errors="coerce").fillna(0.0)
            if "Nominal_Dokumen_Dasar" not in df_baru.columns:
                df_baru["Nominal_Dokumen_Dasar"] = df_baru["Nominal_Transaksi"]
            df_gabung = pd.concat([df_db, df_baru], ignore_index=True)
            df_gabung["No_Urut"] = range(1, len(df_gabung) + 1)
            df_gabung.to_excel(DB_FILE, index=False)
            catat_audit_trail("User_Web", "Impor & Gabung Data Excel", file_upload.name, f"+{len(df_baru)} Baris")
            st.success(f"Berhasil menggabungkan {len(df_baru)} transaksi baru ke database aktif!")
            st.rerun()
    with st.expander("ℹ️ Lihat Struktur Kolom Wajib Template Gabung Data (.xlsx)", expanded=False):
        st.caption("Kolom utama: `No_Dokumen_Bukti`, `Jenis_Dokumen_Sumber`, `Kanal_Jurnal`, `Tanggal_Kegiatan`, `Waktu_Input`, `Uraian_Kegiatan_Penertiban`, `Pihak_Ketiga`, `Kode_Akun_Debit`, `Nominal_Debit`, `Kode_Akun_Kredit`, `Nominal_Kredit`, `Pembuat_Dokumen_Maker`, `Pejabat_Penyetuju_Approver`.")

with col_top2:
    st.download_button(
        label="📥 Download Template Gabung Data Excel (.xlsx)",
        data=bangun_template_gabung_excel_bytes(),
        file_name="Template_Gabung_Data_Transaksi_SIA.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        help="Unduh format baku Excel (.xlsx) beserta petunjuk pengisian kolom sebelum melakukan penggabungan data transaksi.",
        use_container_width=True
    )

with col_top3:
    st.download_button(
        label="🖨️ Cetak PDF Semua",
        data=bangun_semua_pdf_bytes(df_hasil_audit, df_gl, df_sop_ui, total_skor_ui),
        file_name=f"Laporan_Lengkap_Semua_SIA_{datetime.now().strftime('%Y%m%d')}.pdf",
        mime="application/pdf",
        use_container_width=True
    )

with col_top4:
    st.download_button(
        label="📥 Download Excel Semua",
        data=bangun_semua_excel_bytes(df_db, df_hasil_audit, df_gl, df_sop_ui, df_stat_ui),
        file_name=f"Semua_Data_Analisis_SIA_{datetime.now().strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

# Kartu Metrik Utama (KPI Dashboard)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Jurnal Diuji", f"{len(df_hasil_audit)} Transaksi")
m2.metric("Lolos & Terposting (POSTED)", f"{(df_hasil_audit['Status_Workflow'] == 'DISETUJUI / POSTED').sum()} Jurnal")
m3.metric("Tertanda Anomali / Ditolak", f"{(df_hasil_audit['Status_Workflow'] == 'TERTANDA ANOMALI / DITOLAK').sum()} Jurnal")
m4.metric("Skor Kelayakan 7 Aspek SOP", f"{total_skor_ui:.2f} / 100")

# Navigasi Tab Utama Aplikasi
tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 1. Manajemen Data (Cari, Filter, Ceklis, Edit, Hapus)",
    "📒 2. Buku Besar (General Ledger Posted)",
    "📈 3. Statistik & Visualisasi Data",
    "🛡️ 4. Jejak Audit (Audit Trail)"
])

with tab1:
    st.subheader("Manajemen & Audit Register Transaksi Interaktif")
    c_cari, c_filter_wf, c_filter_kanal = st.columns([2, 1.5, 1.5])
    kata_kunci = c_cari.text_input("🔎 Pencarian Cepat (No. Bukti, Uraian, Mitra, Maker)", placeholder="Ketik kata kunci pencarian...")
    opsi_wf = df_hasil_audit["Status_Workflow"].unique().tolist()
    pilih_wf = c_filter_wf.multiselect("Filter Status Workflow", opsi_wf, default=opsi_wf)
    opsi_kanal = df_hasil_audit["Kanal_Jurnal"].unique().tolist()
    pilih_kanal = c_filter_kanal.multiselect("Filter Kanal Jurnal", opsi_kanal, default=opsi_kanal)

    mask = df_hasil_audit["Status_Workflow"].isin(pilih_wf) & df_hasil_audit["Kanal_Jurnal"].isin(pilih_kanal)
    if kata_kunci.strip():
        q = kata_kunci.strip().lower()
        mask = mask & (
            df_hasil_audit["No_Dokumen_Bukti"].astype(str).str.lower().str.contains(q) |
            df_hasil_audit["Uraian_Kegiatan_Penertiban"].astype(str).str.lower().str.contains(q) |
            df_hasil_audit["Pihak_Ketiga"].astype(str).str.lower().str.contains(q) |
            df_hasil_audit["Pembuat_Dokumen_Maker"].astype(str).str.lower().str.contains(q)
        )
    df_tampil = df_hasil_audit[mask].copy()

    if "ceklis_semua_flag" not in st.session_state:
        st.session_state.ceklis_semua_flag = False

    b_all, b_unall, b_del, _ = st.columns([1.2, 1.4, 1.6, 3])
    if b_all.button("☑️ Ceklis All"):
        st.session_state.ceklis_semua_flag = True
    if b_unall.button("⬜ Batal Ceklis All"):
        st.session_state.ceklis_semua_flag = False

    df_tampil.insert(0, "Pilih", st.session_state.ceklis_semua_flag)
    df_editor = st.data_editor(
        df_tampil,
        use_container_width=True,
        hide_index=True,
        column_config={"Pilih": st.column_config.CheckboxColumn("Pilih", default=False)},
        disabled=[c for c in df_tampil.columns if c != "Pilih"]
    )

    baris_terpilih = df_editor[df_editor["Pilih"] == True]
    st.caption(f"Menampilkan **{len(df_tampil)}** transaksi | Terceklis: **{len(baris_terpilih)}** baris")

    if len(baris_terpilih) > 0:
        if b_del.button(f"🗑️ Hapus Terpilih ({len(baris_terpilih)})", type="primary"):
            no_urut_hapus = baris_terpilih["No_Urut"].tolist()
            df_sisa = df_db[~df_db["No_Urut"].isin(no_urut_hapus)].reset_index(drop=True)
            df_sisa.to_excel(DB_FILE, index=False)
            catat_audit_trail("User_Web", "Hapus Transaksi Terceklis", f"No_Urut: {no_urut_hapus}", f"Dihapus {len(no_urut_hapus)} baris")
            st.session_state.ceklis_semua_flag = False
            st.rerun()

    if len(baris_terpilih) == 1:
        row_edit = baris_terpilih.iloc[0]
        with st.expander(f"✏️ Edit Detail Transaksi Terpilih: {row_edit['No_Dokumen_Bukti']}", expanded=True):
            with st.form("form_edit_transaksi"):
                e1, e2, e3 = st.columns(3)
                new_bukti = e1.text_input("No. Dokumen Bukti", value=str(row_edit["No_Dokumen_Bukti"]))
                new_tgl = e2.text_input("Tanggal Kegiatan (YYYY-MM-DD)", value=str(row_edit["Tanggal_Kegiatan"]))
                new_jam = e3.text_input("Waktu Input (HH:MM)", value=str(row_edit["Waktu_Input"]))
                e4, e5, e6 = st.columns(3)
                new_nom_d = e4.number_input("Nominal Debit (Rp)", value=float(row_edit["Nominal_Debit"]), step=500000.0)
                new_nom_k = e5.number_input("Nominal Kredit (Rp)", value=float(row_edit["Nominal_Kredit"]), step=500000.0)
                new_app = e6.text_input("Pejabat Penyetuju (Approver)", value="" if pd.isna(row_edit["Pejabat_Penyetuju_Approver"]) else str(row_edit["Pejabat_Penyetuju_Approver"]))
                new_uraian = st.text_input("Uraian Kegiatan", value=str(row_edit["Uraian_Kegiatan_Penertiban"]))

                if st.form_submit_button("💾 Simpan Perubahan & Uji Ulang Audit"):
                    idx_target = df_db.index[df_db["No_Urut"] == row_edit["No_Urut"]].tolist()
                    if idx_target:
                        i_t = idx_target[0]
                        df_db.at[i_t, "No_Dokumen_Bukti"] = new_bukti
                        df_db.at[i_t, "Tanggal_Kegiatan"] = new_tgl
                        df_db.at[i_t, "Waktu_Input"] = new_jam
                        df_db.at[i_t, "Nominal_Debit"] = new_nom_d
                        df_db.at[i_t, "Nominal_Kredit"] = new_nom_k
                        df_db.at[i_t, "Nominal_Transaksi"] = new_nom_d
                        df_db.at[i_t, "Nominal_Dokumen_Dasar"] = new_nom_d
                        df_db.at[i_t, "Pejabat_Penyetuju_Approver"] = new_app
                        df_db.at[i_t, "Uraian_Kegiatan_Penertiban"] = new_uraian
                        df_db.to_excel(DB_FILE, index=False)
                        catat_audit_trail("User_Web", "Edit Transaksi", new_bukti, "Diperbarui & Diaudit Ulang")
                        st.rerun()

with tab2:
    st.subheader("Buku Besar (General Ledger — Akumulasi Jurnal POSTED)")
    st.dataframe(df_gl, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Analisis Statistik Deskriptif, Distribusi & Visualisasi Profesional")
    st.dataframe(df_stat_ui, use_container_width=True, hide_index=True)

    fig_st, (ax_st1, ax_st2) = plt.subplots(1, 2, figsize=(12, 4.3))
    rekap_k = df_hasil_audit.groupby("Kanal_Jurnal")["Nominal_Transaksi"].sum() / 1e6
    bars_st = ax_st1.bar(rekap_k.index, rekap_k.values, color=["#1d4ed8", "#0d9488", "#0284c7", "#6366f1"][:len(rekap_k)], width=0.52)
    ax_st1.set_title("Total Nilai Transaksi per Kanal Jurnal (Juta Rp)", fontsize=10, fontweight="bold")
    ax_st1.set_ylabel("Juta Rupiah", fontsize=8.5)
    ax_st1.tick_params(axis="x", rotation=18, labelsize=8)
    for b in bars_st:
        ax_st1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"Rp {b.get_height():.1f} Jt", ha="center", fontsize=8)

    rekap_wf = df_hasil_audit["Status_Workflow"].value_counts()
    ax_st2.pie(rekap_wf.values, labels=rekap_wf.index, autopct="%1.1f%%", startangle=140,
               colors=["#059669", "#e11d48", "#2563eb"][:len(rekap_wf)],
               wedgeprops=dict(width=0.45, edgecolor="white"), textprops={"fontsize": 8.5})
    ax_st2.set_title("Proporsi Status Workflow Hasil Audit", fontsize=10, fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig_st)
    plt.close(fig_st)

    st.markdown("#### Konsentrasi Transaksi per Pihak Ketiga (Vendor / Mitra)")
    df_mitra_ui = df_hasil_audit.groupby("Pihak_Ketiga", as_index=False).agg(
        Jumlah_Transaksi=("No_Urut", "count"),
        Total_Nilai_Rp=("Nominal_Transaksi", "sum"),
        Rata_Rata_Rp=("Nominal_Transaksi", "mean")
    ).sort_values(by="Total_Nilai_Rp", ascending=False)
    st.dataframe(df_mitra_ui, use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Jejak Audit Aktivitas & Perubahan Sistem (Audit Trail)")
    if os.path.exists(AUDIT_LOG_FILE):
        st.dataframe(pd.read_csv(AUDIT_LOG_FILE), use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada riwayat perubahan manual pada sesi ini. Setiap impor, edit, atau penghapusan akan tercatat otomatis di sini.")
