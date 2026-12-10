# ==============================================================================
# APLIKASI WEB STREAMLIT: ANALISIS SISTEM AKUNTANSI (SIA-ANALYZER PRO)
# Siap diunggah ke GitHub dan dibagikan melalui Streamlit Cloud (share.streamlit.io)
# ==============================================================================
import os  # Mengimpor modul os untuk pengelolaan jalur file dan direktori
import io  # Mengimpor modul io untuk menampung buffer biner Excel dan PDF di memori
import pandas as pd  # Mengimpor Pandas untuk manipulasi tabel akuntansi & audit
import matplotlib.pyplot as plt  # Mengimpor Matplotlib untuk membangkitkan grafik ke PDF
from matplotlib.backends.backend_pdf import PdfPages  # Mengimpor PdfPages untuk ekspor PDF multi-halaman
import streamlit as st  # Mengimpor Streamlit untuk membangun antarmuka aplikasi web interaktif
from datetime import datetime  # Mengimpor datetime untuk penanda waktu laporan dan audit trail
from audit_engine import proses_audit_dan_buku_besar, ENGINE_VERSION  # Mengimpor mesin audit modular

# Mengonfigurasi tata letak halaman web Streamlit agar tampil lebar (wide mode) dan profesional
st.set_page_config(page_title="SIA-Analyzer Pro | Aplikasi Analisis Sistem Akuntansi", page_icon="📊", layout="wide")

DATA_DIR = "data_storage"  # Menetapkan direktori penyimpanan data aktif yang terisolasi
os.makedirs(DATA_DIR, exist_ok=True)  # Membuat folder data_storage jika belum tersedia
DB_FILE = os.path.join(DATA_DIR, "database_transaksi_aktif.xlsx")  # Jalur file database transaksi utama
AUDIT_LOG_FILE = os.path.join(DATA_DIR, "audit_trail_aktivitas.csv")  # Jalur file log jejak audit aktivitas

def catat_audit_trail(aktor, aktivitas, objek, hasil):
    """Mencatat setiap aksi pengguna dan perubahan aturan ke log jejak audit persisten."""
    baris_log = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  # Waktu presisi kejadian
        "Aktor_Pengguna": aktor,  # Identitas pengguna atau sistem yang melakukan aksi
        "Aktivitas": aktivitas,  # Jenis operasi yang dilakukan (Edit/Hapus/Impor/Ekspor)
        "Objek_Target": objek,  # Objek data atau nomor jurnal yang terdampak
        "Hasil_Status": hasil  # Ringkasan status keberhasilan operasi
    }])
    if os.path.exists(AUDIT_LOG_FILE):  # Memeriksa apakah file log audit sudah ada sebelumnya
        df_log_lama = pd.read_csv(AUDIT_LOG_FILE)  # Membaca log historis yang tersimpan
        pd.concat([baris_log, df_log_lama], ignore_index=True).to_csv(AUDIT_LOG_FILE, index=False)  # Menambahkan log baru di baris teratas
    else:
        baris_log.to_csv(AUDIT_LOG_FILE, index=False)  # Membuat file log baru jika belum ada

def bangun_semua_excel_bytes(df_mentah, df_audit_full, df_gl_rekap, df_sop_skor, df_stat_ringkas):
    """Menggabungkan seluruh tabel data, audit, buku besar, SOP & statistik ke 1 file Excel multi-sheet."""
    buffer_excel = io.BytesIO()  # Membuat objek aliran memori biner untuk berkas Excel
    with pd.ExcelWriter(buffer_excel, engine='openpyxl') as writer:  # Membuka penulis Excel multi-sheet
        df_mentah.to_excel(writer, sheet_name='01_Data_Transaksi_Asli', index=False)  # Sheet 1: Data mentah tersimpan
        df_audit_full.to_excel(writer, sheet_name='02_Hasil_Validasi_Audit', index=False)  # Sheet 2: Hasil pengujian 8 kontrol
        df_gl_rekap.to_excel(writer, sheet_name='03_Buku_Besar_Posted', index=False)  # Sheet 3: Mutasi Buku Besar terposting
        df_sop_skor.to_excel(writer, sheet_name='04_Evaluasi_7_Aspek_SOP', index=False)  # Sheet 4: Penilaian 7 aspek SOP
        df_stat_ringkas.to_excel(writer, sheet_name='05_Statistik_Deskriptif', index=False)  # Sheet 5: Ringkasan statistik kuantitatif
        if os.path.exists(AUDIT_LOG_FILE):  # Memeriksa keberadaan log jejak audit
            pd.read_csv(AUDIT_LOG_FILE).to_excel(writer, sheet_name='06_Audit_Trail_Log', index=False)  # Sheet 6: Jejak audit
    return buffer_excel.getvalue()  # Mengembalikan isi file Excel dalam bentuk bytes siap unduh

def bangun_semua_pdf_bytes(df_audit_full, df_gl_rekap, df_sop_skor, total_skor_sop):
    """Menyusun laporan PDF multi-halaman lengkap berisi ringkasan eksekutif, SOP, Buku Besar & grafik."""
    buffer_pdf = io.BytesIO()  # Membuat objek aliran memori biner untuk berkas PDF
    df_posted = df_audit_full[df_audit_full['Status_Workflow'].str.contains('POSTED')]  # Memfilter transaksi valid
    df_ditolak = df_audit_full[df_audit_full['Status_Workflow'].str.contains('DITOLAK')]  # Memfilter transaksi ditolak
    with PdfPages(buffer_pdf) as pdf:  # Membuka dokumen PDF multi-halaman
        # Halaman 1: Ringkasan Eksekutif Audit & Evaluasi SOP
        fig_p1, ax_p1 = plt.subplots(figsize=(11, 8.5))  # Membuat kanvas ukuran Letter Landscape
        ax_p1.axis('off')  # Menyembunyikan sumbu koordinat grafik untuk halaman teks laporan
        teks_hal1 = (
            f"LAPORAN LENGKAP APLIKASI ANALISIS SISTEM AKUNTANSI (SIA-ANALYZER PRO)\n"
            f"{'='*82}\n"
            f"Waktu Cetak Laporan     : {datetime.now().strftime('%Y-%m-%d %H:%M:%S WIB')}\n"
            f"Versi Mesin Audit       : v{ENGINE_VERSION}\n\n"
            f"I. IKHTISAR VALIDASI INTEGRITAS & PENGENDALIAN INTERNAL\n"
            f"   - Total Jurnal Diperiksa     : {len(df_audit_full)} Transaksi (Rp {df_audit_full['Nominal_Transaksi'].sum():,.2f})\n"
            f"   - Lolos & Terposting (POSTED): {len(df_posted)} Transaksi (Rp {df_posted['Nominal_Transaksi'].sum():,.2f})\n"
            f"   - Ditolak / Anomali Kritis   : {len(df_ditolak)} Transaksi\n"
            f"   - Rata-Rata Nominal (Mean)   : Rp {df_audit_full['Nominal_Transaksi'].mean():,.2f}\n"
            f"   - Nilai Tengah (Median Q2)   : Rp {df_audit_full['Nominal_Transaksi'].median():,.2f}\n\n"
            f"II. HASIL EVALUASI 7 ASPEK KELAYAKAN SISTEM & SOP\n"
            f"   - Skor Kelayakan Kumulatif   : {total_skor_sop:.2f} / 100.00\n"
            f"   - Predikat Kelayakan         : {'SANGAT BAIK' if total_skor_sop >= 85 else 'CUKUP / PERLU PERBAIKAN'}\n\n"
            f"III. RINGKASAN MUTASI BUKU BESAR TERPOSTING\n"
            f"   - Total Akun Teraktivasi     : {len(df_gl_rekap)} Akun Buku Besar\n"
            f"   - Total Mutasi Debit Posted  : Rp {df_gl_rekap['Total_Mutasi_Debit'].sum():,.2f}\n"
            f"   - Total Mutasi Kredit Posted : Rp {df_gl_rekap['Total_Mutasi_Kredit'].sum():,.2f}\n"
        )
        ax_p1.text(0.04, 0.94, teks_hal1, transform=ax_p1.transAxes, fontsize=10, va='top', family='monospace')
        pdf.savefig(fig_p1, bbox_inches='tight')  # Menyimpan halaman pertama ke dokumen PDF
        plt.close(fig_p1)  # Menutup figure halaman 1 untuk menghemat memori

        # Halaman 2: Visualisasi Grafik Statistik & Capaian SOP
        fig_p2, (ax_g1, ax_g2) = plt.subplots(1, 2, figsize=(11, 5.0))  # Membuat 2 panel grafik berdampingan
        rekap_kanal = df_audit_full.groupby('Kanal_Jurnal')['Nominal_Transaksi'].sum() / 1e6  # Agregasi per kanal jurnal
        ax_g1.bar(rekap_kanal.index, rekap_kanal.values, color='#1d4ed8', width=0.5)  # Menggambar diagram batang kanal
        ax_g1.set_title("Total Nilai Transaksi per Kanal Jurnal (Juta Rp)", fontsize=10, fontweight='bold')
        ax_g1.tick_params(axis='x', rotation=20, labelsize=8)

        ax_g2.barh(df_sop_skor['Aspek_SOP'], df_sop_skor['Nilai_Tertimbang'], color='#0d9488', height=0.55)  # Diagram batang SOP
        ax_g2.invert_yaxis()  # Membalik urutan sumbu Y agar SOP-01 berada di paling atas
        ax_g2.set_title("Kontribusi Nilai Tertimbang 7 Aspek SOP", fontsize=10, fontweight='bold')
        ax_g2.tick_params(axis='y', labelsize=8)
        plt.tight_layout()  # Merapikan tata letak grafik halaman 2
        pdf.savefig(fig_p2, bbox_inches='tight')  # Menyimpan halaman grafik ke dokumen PDF
        plt.close(fig_p2)  # Menutup figure halaman 2
    return buffer_pdf.getvalue()  # Mengembalikan isi dokumen PDF lengkap dalam bentuk bytes

st.title("📊 Aplikasi Analisis Sistem Akuntansi (SIA-Analyzer Pro)")
st.markdown(f"**Versi Mesin Audit:** `v{ENGINE_VERSION}` | **Arsitektur Data:** Penyimpanan Persisten Terisolasi (*Non-Destructive*)")

st.sidebar.header("⚙️ Parameter Kontrol & SOP")
batas_nominal = st.sidebar.number_input("Ambang Batas Nominal Tinggi (Rp)", min_value=1000000, value=50000000, step=5000000)
jam_mulai = st.sidebar.text_input("Jam Kerja Mulai (HH:MM)", value="08:00")
jam_selesai = st.sidebar.text_input("Jam Kerja Selesai (HH:MM)", value="17:00")

# Menyiapkan skor 7 aspek SOP di sidebar agar tersedia secara global untuk seluruh tombol cetak/ekspor
st.sidebar.divider()
st.sidebar.subheader("📋 Penilaian Cepat 7 Aspek SOP")
aspek_sop_global = [
    ("1. Pencatatan (COA & Double-Entry)", 15, st.sidebar.slider("Skor Pencatatan", 1.0, 5.0, 4.5, 0.5)),
    ("2. Otorisasi (Persetujuan Berjenjang)", 15, st.sidebar.slider("Skor Otorisasi", 1.0, 5.0, 4.0, 0.5)),
    ("3. Pemisahan Tugas (SoD)", 20, st.sidebar.slider("Skor Pemisahan Tugas", 1.0, 5.0, 3.5, 0.5)),
    ("4. Bukti Transaksi (Document Matching)", 15, st.sidebar.slider("Skor Bukti Transaksi", 1.0, 5.0, 4.0, 0.5)),
    ("5. Rekonsiliasi (GL vs Pembantu)", 15, st.sidebar.slider("Skor Rekonsiliasi", 1.0, 5.0, 5.0, 0.5)),
    ("6. Pelaporan (Cutoff & Neraca)", 10, st.sidebar.slider("Skor Pelaporan", 1.0, 5.0, 4.5, 0.5)),
    ("7. Keamanan Data (Backup & SHA-256)", 10, st.sidebar.slider("Skor Keamanan Data", 1.0, 5.0, 5.0, 0.5))
]
df_sop_ui = pd.DataFrame([{"Aspek_SOP": a, "Bobot_%": b, "Skor": s, "Nilai_Tertimbang": (s/5.0)*b} for a, b, s in aspek_sop_global])
total_skor_ui = df_sop_ui['Nilai_Tertimbang'].sum()

if os.path.exists(DB_FILE):
    df_db = pd.read_excel(DB_FILE)
else:
    df_db = pd.DataFrame(columns=[
        "No_Urut", "No_Dokumen_Bukti", "Jenis_Dokumen_Sumber", "Kanal_Jurnal", "Tipe_Jurnal",
        "Tanggal_Kegiatan", "Tanggal_Dokumen_Dasar", "Waktu_Input", "Uraian_Kegiatan_Penertiban",
        "Pihak_Ketiga", "Unit_Pelaksana", "Kode_Akun_Debit", "Nama_Akun_Debit", "Nominal_Debit",
        "Kode_Akun_Kredit", "Nama_Akun_Kredit", "Nominal_Kredit", "Nominal_Transaksi",
        "Nominal_Dokumen_Dasar", "Status_Lampiran_Bukti", "Pembuat_Dokumen_Maker", "Pejabat_Penyetuju_Approver"
    ])

# ==============================================================================
# BILAH AKSI GLOBAL: TOMBOL CETAK PDF SEMUA & DOWNLOAD DATA FORMAT EXCEL SEMUA
# ==============================================================================
if not df_db.empty:
    df_audit_global = proses_audit_dan_buku_besar(df_db, batas_nominal, jam_mulai, jam_selesai)
    df_posted_global = df_audit_global[df_audit_global['Status_Workflow'].str.contains('POSTED')]
    rec_d_glob = df_posted_global.groupby(['Kode_Akun_Debit', 'Nama_Akun_Debit'])['Nominal_Debit'].sum().reset_index()
    rec_d_glob.columns = ['Kode_Akun', 'Nama_Akun', 'Total_Mutasi_Debit']
    rec_k_glob = df_posted_global.groupby(['Kode_Akun_Kredit', 'Nama_Akun_Kredit'])['Nominal_Kredit'].sum().reset_index()
    rec_k_glob.columns = ['Kode_Akun', 'Nama_Akun', 'Total_Mutasi_Kredit']
    df_gl_global = pd.merge(rec_d_glob, rec_k_glob, on=['Kode_Akun', 'Nama_Akun'], how='outer').fillna(0)
    df_stat_global = pd.DataFrame({
        "Indikator_Statistik": ["Total Record", "Mean Nominal (Rp)", "Median Q2 (Rp)", "Std. Deviasi (Rp)", "Skor Kelayakan SOP"],
        "Nilai": [len(df_audit_global), df_audit_global['Nominal_Transaksi'].mean(), df_audit_global['Nominal_Transaksi'].median(), df_audit_global['Nominal_Transaksi'].std(), total_skor_ui]
    })

    col_top1, col_top2, col_top3 = st.columns([1.6, 1.8, 2.6])
    pdf_semua_bytes = bangun_semua_pdf_bytes(df_audit_global, df_gl_global, df_sop_ui, total_skor_ui)
    excel_semua_bytes = bangun_semua_excel_bytes(df_db, df_audit_global, df_gl_global, df_sop_ui, df_stat_global)

    if col_top1.download_button(
        label="🖨️ Cetak / Unduh PDF Semua Laporan",
        data=pdf_semua_bytes,
        file_name=f"Laporan_Lengkap_Semua_SIA_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
        mime="application/pdf",
        use_container_width=True
    ):
        catat_audit_trail("User Web", "Cetak PDF Semua Laporan", "Laporan_Lengkap_Semua_SIA.pdf", "Berhasil Diunduh")

    if col_top2.download_button(
        label="📥 Download Data Format Excel Semua",
        data=excel_semua_bytes,
        file_name=f"Semua_Data_Analisis_SIA_Lengkap_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    ):
        catat_audit_trail("User Web", "Download Excel Semua Sheet", "Semua_Data_Analisis_SIA_Lengkap.xlsx", "Berhasil Diunduh")

    col_top3.info("💡 Gunakan tombol di samping untuk mencetak **PDF Laporan Lengkap** atau mengunduh **Semua Sheet Excel**.")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Validasi Integritas & Audit",
    "2. Evaluasi 7 Aspek SOP & Action Plan",
    "3. Input / Impor Data (Append)",
    "4. Buku Besar, Rasio & Tren",
    "5. Jejak Audit (Audit Trail) & Ekspor"
])

with tab1:
    if df_db.empty:
        st.info("Database transaksi masih kosong. Silakan tambahkan jurnal baru atau unggah file Excel.")
    else:
        df_audit = proses_audit_dan_buku_besar(df_db, batas_nominal, jam_mulai, jam_selesai)
        df_posted = df_audit[df_audit['Status_Workflow'].str.contains('POSTED')]
        df_ditolak = df_audit[df_audit['Status_Workflow'].str.contains('DITOLAK')]
        df_unbal = df_audit[df_audit['Selisih_Debit_Kredit'].abs() > 0.01]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Jurnal Diperiksa", f"{len(df_audit)} Tx")
        c2.metric("Valid & Lolos Posting", f"{len(df_posted)} Tx", f"Rp {df_posted['Nominal_Transaksi'].sum():,.0f}")
        c3.metric("Ditolak / Anomali Kritis", f"{len(df_ditolak)} Tx", delta_color="inverse")
        c4.metric("Jurnal Tidak Seimbang", f"{len(df_unbal)} Tx", delta_color="inverse")

        # ----------------------------------------------------------------------
        # PANEL KONTROL INTERAKTIF: PENCARIAN, FILTER, CEKLIS, CEKLIS ALL, EDIT & HAPUS
        # ----------------------------------------------------------------------
        st.divider()
        st.subheader("🔍 Manajemen Transaksi Interaktif (Cari, Filter, Ceklis, Edit & Hapus)")

        col_f1, col_f2, col_f3 = st.columns([2, 1.5, 1.5])
        kata_kunci = col_f1.text_input("🔎 Pencarian Cepat (No. Bukti / Uraian / Pihak Ketiga / Maker):", placeholder="Ketik kata kunci pencarian...")
        filter_status = col_f2.multiselect("Filter Status Workflow:", options=sorted(df_audit['Status_Workflow'].unique().tolist()), default=[])
        filter_kanal = col_f3.multiselect("Filter Kanal Jurnal:", options=sorted(df_audit['Kanal_Jurnal'].unique().tolist()), default=[])

        df_tampil = df_audit.copy()
        if kata_kunci.strip():
            kw = kata_kunci.strip().lower()
            mask_cari = (
                df_tampil['No_Dokumen_Bukti'].astype(str).str.lower().str.contains(kw) |
                df_tampil['Uraian_Kegiatan_Penertiban'].astype(str).str.lower().str.contains(kw) |
                df_tampil['Pihak_Ketiga'].astype(str).str.lower().str.contains(kw) |
                df_tampil['Pembuat_Dokumen_Maker'].astype(str).str.lower().str.contains(kw)
            )
            df_tampil = df_tampil[mask_cari]
        if filter_status:
            df_tampil = df_tampil[df_tampil['Status_Workflow'].isin(filter_status)]
        if filter_kanal:
            df_tampil = df_tampil[df_tampil['Kanal_Jurnal'].isin(filter_kanal)]

        # Tombol Ceklis All & Reset Ceklis
        if 'ceklis_semua_state' not in st.session_state:
            st.session_state['ceklis_semua_state'] = False

        col_b1, col_b2, col_b3 = st.columns([1.2, 1.4, 3.4])
        if col_b1.button("☑️ Ceklis All (Tampil)"):
            st.session_state['ceklis_semua_state'] = True
        if col_b2.button("⬜ Batal Ceklis All"):
            st.session_state['ceklis_semua_state'] = False
        col_b3.caption(f"Menampilkan **{len(df_tampil)}** dari total **{len(df_audit)}** record transaksi.")

        # Menyisipkan kolom Checkbox 'Pilih' di posisi paling kiri untuk seleksi baris
        df_editor_view = df_tampil.copy()
        df_editor_view.insert(0, "Pilih", st.session_state['ceklis_semua_state'])

        edited_grid = st.data_editor(
            df_editor_view,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", help="Centang baris untuk aksi Edit atau Hapus", default=False),
                "Nominal_Debit": st.column_config.NumberColumn("Nominal Debit (Rp)", format="Rp %d"),
                "Nominal_Kredit": st.column_config.NumberColumn("Nominal Kredit (Rp)", format="Rp %d")
            },
            key="tabel_interaktif_sia"
        )

        baris_terceklis = edited_grid[edited_grid['Pilih'] == True]
        id_terpilih = baris_terceklis['No_Urut'].tolist() if not baris_terceklis.empty else []

        # Panel Aksi Hapus & Edit untuk Baris yang Diceklis
        col_act1, col_act2 = st.columns([1.5, 3.5])
        if col_act1.button(f"🗑️ Hapus Terpilih ({len(id_terpilih)})", disabled=(len(id_terpilih) == 0), type="primary"):
            df_sisa = df_db[~df_db['No_Urut'].isin(id_terpilih)].copy()
            df_sisa.to_excel(DB_FILE, index=False)
            catat_audit_trail("User Web", "Hapus Transaksi Terceklis", f"No_Urut: {id_terpilih}", f"Dihapus {len(id_terpilih)} baris")
            st.session_state['ceklis_semua_state'] = False
            st.success(f"Berhasil menghapus {len(id_terpilih)} record terpilih secara permanen.")
            st.rerun()

        if len(id_terpilih) == 1:
            no_urut_edit = id_terpilih[0]
            rec_asli = df_db[df_db['No_Urut'] == no_urut_edit].iloc[0]
            with st.expander(f"✏️ Edit Detail Transaksi Terpilih (No. Urut #{no_urut_edit} — {rec_asli['No_Dokumen_Bukti']})", expanded=True):
                with st.form(key=f"form_edit_tx_{no_urut_edit}"):
                    ec1, ec2, ec3 = st.columns(3)
                    ed_no_bukti = ec1.text_input("No. Dokumen Bukti", value=str(rec_asli['No_Dokumen_Bukti']))
                    ed_tanggal = ec2.text_input("Tanggal Kegiatan (YYYY-MM-DD)", value=str(rec_asli['Tanggal_Kegiatan']))
                    ed_waktu = ec3.text_input("Waktu Input (HH:MM)", value=str(rec_asli['Waktu_Input']))

                    ec4, ec5 = st.columns(2)
                    ed_uraian = ec4.text_input("Uraian Kegiatan", value=str(rec_asli['Uraian_Kegiatan_Penertiban']))
                    ed_pihak = ec5.text_input("Pihak Ketiga", value=str(rec_asli['Pihak_Ketiga']))

                    ec6, ec7, ec8 = st.columns(3)
                    ed_debit = ec6.number_input("Nominal Debit (Rp)", value=float(rec_asli['Nominal_Debit']), step=500000.0)
                    ed_kredit = ec7.number_input("Nominal Kredit (Rp)", value=float(rec_asli['Nominal_Kredit']), step=500000.0)
                    ed_approver = ec8.text_input("Pejabat Penyetuju (Approver)", value="" if pd.isna(rec_asli['Pejabat_Penyetuju_Approver']) else str(rec_asli['Pejabat_Penyetuju_Approver']))

                    if st.form_submit_button("💾 Simpan Perubahan Edit"):
                        idx_target = df_db.index[df_db['No_Urut'] == no_urut_edit][0]
                        df_db.at[idx_target, 'No_Dokumen_Bukti'] = ed_no_bukti.strip()
                        df_db.at[idx_target, 'Tanggal_Kegiatan'] = ed_tanggal.strip()
                        df_db.at[idx_target, 'Tanggal_Dokumen_Dasar'] = ed_tanggal.strip()
                        df_db.at[idx_target, 'Waktu_Input'] = ed_waktu.strip()
                        df_db.at[idx_target, 'Uraian_Kegiatan_Penertiban'] = ed_uraian.strip()
                        df_db.at[idx_target, 'Pihak_Ketiga'] = ed_pihak.strip()
                        df_db.at[idx_target, 'Nominal_Debit'] = ed_debit
                        df_db.at[idx_target, 'Nominal_Kredit'] = ed_kredit
                        df_db.at[idx_target, 'Nominal_Transaksi'] = ed_debit
                        df_db.at[idx_target, 'Nominal_Dokumen_Dasar'] = ed_debit
                        df_db.at[idx_target, 'Pejabat_Penyetuju_Approver'] = ed_approver.strip()
                        df_db.to_excel(DB_FILE, index=False)
                        catat_audit_trail("User Web", "Edit Transaksi", f"No_Urut #{no_urut_edit} ({ed_no_bukti})", "Perubahan Disimpan & Diaudit Ulang")
                        st.session_state['ceklis_semua_state'] = False
                        st.success(f"Perubahan pada transaksi #{no_urut_edit} berhasil disimpan!")
                        st.rerun()
        elif len(id_terpilih) > 1:
            col_act2.info("💡 Centang tepat **1 baris** jika ingin membuka formulir **Edit Detail Transaksi**, atau klik **Hapus Terpilih** untuk menghapus massal.")

        st.subheader("Laporan Status Validasi Impor")
        st.dataframe(df_audit.groupby('Status_Validasi_Impor').size().reset_index(name='Jumlah_Transaksi'), use_container_width=True)

with tab2:
    st.subheader("Instrumen Penilaian Kelayakan Sistem Akuntansi & SOP (7 Aspek)")
    st.metric("Skor Kelayakan SOP Keseluruhan", f"{total_skor_ui:.1f} / 100", "SANGAT BAIK" if total_skor_ui >= 85 else "CUKUP / PERLU PERBAIKAN")
    st.dataframe(df_sop_ui, use_container_width=True)
    st.caption("Catatan: Geser bobot penilaian pada bilah samping (Sidebar) untuk memperbarui skor SOP serta hasil Cetak PDF/Excel secara langsung.")

with tab3:
    st.subheader("Impor & Gabung File Excel (Mode Append Non-Destruktif)")
    file_unggah = st.file_uploader("Unggah file Excel transaksi tambahan (.xlsx)", type=["xlsx"])
    if file_unggah and st.button("Gabungkan Data ke Database Aktif"):
        df_tambahan = pd.read_excel(file_unggah)
        df_gabungan = pd.concat([df_db, df_tambahan], ignore_index=True).drop_duplicates(subset=["No_Dokumen_Bukti", "Tanggal_Kegiatan", "Nominal_Transaksi"])
        df_gabungan.to_excel(DB_FILE, index=False)
        catat_audit_trail("User Web", "Impor Append Excel", file_unggah.name, f"Total {len(df_gabungan)} record")
        st.success(f"Penggabungan selesai! Total record aktif sekarang: {len(df_gabungan)} transaksi.")
        st.rerun()

with tab4:
    if not df_db.empty:
        df_audit = proses_audit_dan_buku_besar(df_db, batas_nominal, jam_mulai, jam_selesai)  # Menjalankan mesin audit pada database aktif
        df_posted = df_audit[df_audit['Status_Workflow'].str.contains('POSTED')]  # Memfilter hanya transaksi valid berstatus POSTED
        rekap_d = df_posted.groupby(['Kode_Akun_Debit', 'Nama_Akun_Debit'])['Nominal_Debit'].sum().reset_index()  # Agregasi mutasi sisi Debit
        rekap_d.columns = ['Kode_Akun', 'Nama_Akun', 'Total_Mutasi_Debit']  # Menyamakan nama kolom kunci
        rekap_k = df_posted.groupby(['Kode_Akun_Kredit', 'Nama_Akun_Kredit'])['Nominal_Kredit'].sum().reset_index()  # Agregasi mutasi sisi Kredit
        rekap_k.columns = ['Kode_Akun', 'Nama_Akun', 'Total_Mutasi_Kredit']  # Menyamakan nama kolom kunci
        df_gl = pd.merge(rekap_d, rekap_k, on=['Kode_Akun', 'Nama_Akun'], how='outer').fillna(0)  # Menggabungkan sisi Debit dan Kredit Buku Besar
        st.subheader("Rekapitulasi Mutasi Buku Besar (Hanya Jurnal POSTED)")
        st.dataframe(df_gl, use_container_width=True)
        st.subheader("Analisis Statistik Deskriptif & Distribusi Nominal Transaksi")
        col_s1, col_s2, col_s3, col_s4 = st.columns(4)
        col_s1.metric("Mean Transaksi", f"Rp {df_audit['Nominal_Transaksi'].mean():,.0f}")
        col_s2.metric("Median (Q2)", f"Rp {df_audit['Nominal_Transaksi'].median():,.0f}")
        col_s3.metric("Std. Deviasi", f"Rp {df_audit['Nominal_Transaksi'].std():,.0f}")
        col_s4.metric("Rentang Interkuartil (IQR)", f"Rp {(df_audit['Nominal_Transaksi'].quantile(0.75) - df_audit['Nominal_Transaksi'].quantile(0.25)):,.0f}")
        st.subheader("Tren Mutasi Transaksi Terposting Harian")
        st.line_chart(df_posted.groupby('Tanggal_Kegiatan')['Nominal_Transaksi'].sum())
        st.subheader("Perbandingan Aktivitas Mutasi per Kanal Jurnal")
        st.bar_chart(df_audit.groupby('Kanal_Jurnal')['Nominal_Transaksi'].sum())

with tab5:
    st.subheader("📜 Jejak Audit Aktivitas & Perubahan Sistem (Audit Trail)")
    if os.path.exists(AUDIT_LOG_FILE):
        st.dataframe(pd.read_csv(AUDIT_LOG_FILE), use_container_width=True)
    else:
        st.info("Belum ada log aktivitas perubahan yang tercatat pada sesi web ini.")

    if not df_db.empty:
        st.divider()
        st.subheader("📦 Pusat Unduhan Laporan Resmi (PDF Lengkap, Excel Multi-Sheet & CSV)")
        col_exp1, col_exp2, col_exp3 = st.columns(3)
        col_exp1.download_button(
            "🖨️ Cetak PDF Semua Laporan & Grafik",
            data=pdf_semua_bytes,
            file_name="Laporan_Lengkap_Semua_SIA.pdf",
            mime="application/pdf",
            use_container_width=True
        )
        col_exp2.download_button(
            "📥 Download Excel Semua Sheet (.xlsx)",
            data=excel_semua_bytes,
            file_name="Semua_Data_Analisis_SIA_Lengkap.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
        col_exp3.download_button(
            "📄 Unduh Register Audit (.csv)",
            data=df_audit_global.to_csv(index=False).encode('utf-8'),
            file_name="Register_Audit_SIA.csv",
            mime="text/csv",
            use_container_width=True
        )
