import streamlit as st
import json
import os
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import hashlib

# Konfigurasi file
FILE_DATA = "data_keuangan.json"
USER_FILE = "users.json"

# =====================
# FUNGSI KEAMANAN
# =====================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# =====================
# FUNGSI DATA USER
# =====================
def load_users():
    """Load data user dari file JSON"""
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, "r") as file:
                return json.load(file)
        except:
            return {"admin": hash_password("123")}
    else:
        # Buat file baru dengan default admin
        default_users = {"admin": hash_password("123")}
        save_users(default_users)
        return default_users

def save_users(users):
    """Simpan data user ke file JSON"""
    with open(USER_FILE, "w") as file:
        json.dump(users, file, indent=4)

# =====================
# FUNGSI DATA TRANSAKSI
# =====================
def load_data(username):
    """Load transaksi user dari file JSON"""
    if os.path.exists(FILE_DATA):
        try:
            with open(FILE_DATA, "r") as file:
                data = json.load(file)
                return data.get(username, [])
        except:
            return []
    return []

def save_data(username, transactions):
    """Simpan transaksi user ke file JSON"""
    if os.path.exists(FILE_DATA):
        try:
            with open(FILE_DATA, "r") as file:
                data = json.load(file)
        except:
            data = {}
    else:
        data = {}
    
    data[username] = transactions
    
    with open(FILE_DATA, "w") as file:
        json.dump(data, file, indent=4)

# =====================
# FUNGSI TRANSAKSI
# =====================
def tambah_transaksi(jenis, nominal, keterangan, kategori):
    if not keterangan or nominal <= 0:
        return False
    
    transaksi_baru = {
        "jenis": jenis,
        "nominal": nominal,
        "keterangan": keterangan,
        "kategori": kategori,
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "tanggal_only": datetime.now().strftime("%Y-%m-%d")
    }
    st.session_state.transaksi.append(transaksi_baru)
    save_data(st.session_state.username, st.session_state.transaksi)
    return True

def edit_transaksi(index, jenis, nominal, keterangan, kategori):
    if 0 <= index < len(st.session_state.transaksi):
        st.session_state.transaksi[index].update({
            "jenis": jenis,
            "nominal": nominal,
            "keterangan": keterangan,
            "kategori": kategori
        })
        save_data(st.session_state.username, st.session_state.transaksi)
        return True
    return False

def hapus_transaksi(index):
    if 0 <= index < len(st.session_state.transaksi):
        del st.session_state.transaksi[index]
        save_data(st.session_state.username, st.session_state.transaksi)
        return True
    return False

def hitung_total():
    pemasukan = sum(item["nominal"] for item in st.session_state.transaksi if item["jenis"] == "Pemasukan")
    pengeluaran = sum(item["nominal"] for item in st.session_state.transaksi if item["jenis"] == "Pengeluaran")
    saldo = pemasukan - pengeluaran
    return pemasukan, pengeluaran, saldo

# =====================
# FUNGSI GRAFIK
# =====================
def tampilkan_grafik_pengeluaran():
    pengeluaran = {}
    for item in st.session_state.transaksi:
        if item["jenis"] == "Pengeluaran":
            kat = item.get("kategori", "Lainnya")
            pengeluaran[kat] = pengeluaran.get(kat, 0) + item["nominal"]
    
    if pengeluaran:
        fig, ax = plt.subplots(figsize=(8, 4))
        categories = list(pengeluaran.keys())
        values = list(pengeluaran.values())
        ax.bar(categories, values, color='coral')
        ax.set_title("Grafik Pengeluaran per Kategori")
        ax.set_ylabel("Nominal (Rp)")
        ax.set_xlabel("Kategori")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return fig
    return None

# =====================
# HALAMAN UTAMA (SETELAH LOGIN)
# =====================
def main_app():
    st.set_page_config(page_title="Aplikasi Keuangan", page_icon="💰", layout="wide")
    
    st.title("💰 Aplikasi Keuangan Harian")
    st.markdown(f"Selamat datang, **{st.session_state.username}**! 👋")
    
    # SIDEBAR
    with st.sidebar:
        st.header("📊 Ringkasan Keuangan")
        pemasukan, pengeluaran, saldo = hitung_total()
        
        st.metric("💚 Pemasukan", f"Rp {pemasukan:,.0f}")
        st.metric("❤️ Pengeluaran", f"Rp {pengeluaran:,.0f}")
        st.metric("⚖️ Saldo", f"Rp {saldo:,.0f}")
        
        st.divider()
        
        # Tips keuangan
        if saldo < 0:
            st.warning("⚠️ Saldo negatif! Segera evaluasi pengeluaran Anda.")
        elif saldo < pemasukan * 0.1 and pemasukan > 0:
            st.info("💪 Usahakan menabung minimal 10% dari pemasukan.")
        elif pemasukan > 0:
            st.success("✨ Bagus! Terus pertahankan kebiasaan menabung.")
        
        st.divider()
        
        if st.button("🚪 Logout", use_container_width=True):
            # Reset session state
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.transaksi = []
            st.rerun()
    
    # MAIN TABS
    tab1, tab2, tab3, tab4 = st.tabs(["➕ Tambah Transaksi", "📋 Riwayat Transaksi", "📈 Grafik", "✏️ Edit/Hapus"])
    
    # TAB 1: TAMBAH TRANSAKSI
    with tab1:
        st.subheader("Tambah Transaksi Baru")
        
        with st.form("tambah_transaksi_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                nominal = st.number_input("Nominal (Rp)", min_value=0, step=1000, value=10000)
                jenis = st.selectbox("Jenis Transaksi", ["Pemasukan", "Pengeluaran"])
            
            with col2:
                if jenis == "Pemasukan":
                    kategori_options = ["Gaji", "Bonus", "Investasi", "Hadiah", "Lainnya"]
                else:
                    kategori_options = ["Makanan", "Transportasi", "Belanja", "Hiburan", "Kesehatan", "Pendidikan", "Tagihan", "Lainnya"]
                kategori = st.selectbox("Kategori", kategori_options)
            
            keterangan = st.text_input("Keterangan", placeholder="Contoh: Gaji bulanan, Makan siang, dll.")
            
            submitted = st.form_submit_button("✅ Simpan Transaksi", use_container_width=True, type="primary")
            
            if submitted:
                if nominal > 0 and keterangan:
                    if tambah_transaksi(jenis, nominal, keterangan, kategori):
                        st.success(f"Transaksi {jenis} Rp {nominal:,.0f} berhasil ditambahkan!")
                        st.balloons()
                        st.rerun()
                else:
                    st.error("Mohon isi nominal dan keterangan dengan benar!")
    
    # TAB 2: RIWAYAT TRANSAKSI
    with tab2:
        st.subheader("Riwayat Transaksi")
        
        if not st.session_state.transaksi:
            st.info("Belum ada transaksi. Silakan tambah transaksi baru di tab 'Tambah Transaksi'.")
        else:
            df = pd.DataFrame(st.session_state.transaksi)
            df['nominal'] = df['nominal'].apply(lambda x: f"Rp {x:,.0f}")
            df = df[['tanggal', 'jenis', 'kategori', 'keterangan', 'nominal']]
            df.columns = ['Tanggal', 'Jenis', 'Kategori', 'Keterangan', 'Nominal']
            
            st.dataframe(df, use_container_width=True, hide_index=True, height=400)
            st.caption(f"Total {len(st.session_state.transaksi)} transaksi")
    
    # TAB 3: GRAFIK
    with tab3:
        st.subheader("Visualisasi Data Keuangan")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Pengeluaran per Kategori")
            fig = tampilkan_grafik_pengeluaran()
            if fig:
                st.pyplot(fig)
            else:
                st.info("Belum ada data pengeluaran untuk ditampilkan")
        
        with col2:
            st.markdown("### 📈 Ringkasan Keuangan")
            pemasukan, pengeluaran, saldo = hitung_total()
            
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            categories = ['Pemasukan', 'Pengeluaran', 'Saldo']
            values = [pemasukan, pengeluaran, abs(saldo)]
            colors = ['green', 'red', 'blue' if saldo >= 0 else 'orange']
            bars = ax2.bar(categories, values, color=colors)
            ax2.set_title("Ringkasan Keuangan")
            ax2.set_ylabel("Nominal (Rp)")
            
            for bar, val in zip(bars, values):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'Rp {val:,.0f}', ha='center', va='bottom')
            
            plt.tight_layout()
            st.pyplot(fig2)
    
    # TAB 4: EDIT/HAPUS
    with tab4:
        st.subheader("Edit atau Hapus Transaksi")
        
        if not st.session_state.transaksi:
            st.info("Belum ada transaksi untuk diedit atau dihapus")
        else:
            transaksi_list = [f"{i+1}. {t['tanggal']} - {t['jenis']} - {t['keterangan']} (Rp {t['nominal']:,.0f})" 
                            for i, t in enumerate(st.session_state.transaksi)]
            
            selected_index = st.selectbox(
                "Pilih transaksi",
                options=range(len(transaksi_list)),
                format_func=lambda x: transaksi_list[x]
            )
            
            selected_trans = st.session_state.transaksi[selected_index]
            
            with st.form("edit_transaksi_form"):
                st.markdown("### Edit Transaksi")
                
                col1, col2 = st.columns(2)
                with col1:
                    edit_jenis = st.selectbox("Jenis", ["Pemasukan", "Pengeluaran"], 
                                             index=0 if selected_trans["jenis"] == "Pemasukan" else 1)
                with col2:
                    edit_nominal = st.number_input("Nominal", min_value=0, value=selected_trans["nominal"], step=1000)
                
                if edit_jenis == "Pemasukan":
                    kategori_edit = ["Gaji", "Bonus", "Investasi", "Hadiah", "Lainnya"]
                else:
                    kategori_edit = ["Makanan", "Transportasi", "Belanja", "Hiburan", "Kesehatan", "Pendidikan", "Tagihan", "Lainnya"]
                
                edit_kategori = st.selectbox("Kategori", kategori_edit,
                                            index=kategori_edit.index(selected_trans.get("kategori", "Lainnya")) 
                                            if selected_trans.get("kategori", "Lainnya") in kategori_edit else 0)
                
                edit_keterangan = st.text_input("Keterangan", value=selected_trans["keterangan"])
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("💾 Simpan Perubahan", use_container_width=True):
                        if edit_nominal > 0 and edit_keterangan:
                            if edit_transaksi(selected_index, edit_jenis, edit_nominal, edit_keterangan, edit_kategori):
                                st.success("Transaksi berhasil diupdate!")
                                st.rerun()
                        else:
                            st.error("Mohon isi data dengan benar!")
                
                with col2:
                    if st.form_submit_button("🗑️ Hapus Transaksi", use_container_width=True):
                        if hapus_transaksi(selected_index):
                            st.success("Transaksi berhasil dihapus!")
                            st.rerun()

# =====================
# HALAMAN LOGIN
# =====================
def login_page():
    st.set_page_config(page_title="Login - Aplikasi Keuangan", page_icon="💰")
    
    st.title("💰 Aplikasi Keuangan Harian")
    st.markdown("<h3 style='text-align: center;'>Kelola Keuangan dengan Lebih Mudah</h3>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Inisialisasi session state untuk login
    if 'login_attempt' not in st.session_state:
        st.session_state.login_attempt = False
    
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    # TAB LOGIN
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Masukkan username Anda")
            password = st.text_input("Password", type="password", placeholder="Masukkan password")
            submit = st.form_submit_button("Login", use_container_width=True, type="primary")
            
            if submit:
                if username and password:
                    users = load_users()
                    hashed_password = hash_password(password)
                    
                    if username in users and users[username] == hashed_password:
                        # Login berhasil
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.transaksi = load_data(username)
                        st.success(f"Selamat datang kembali, {username}!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("❌ Username atau password salah!")
                else:
                    st.error("❌ Mohon isi username dan password!")
    
    # TAB REGISTER
    with tab2:
        with st.form("register_form"):
            new_username = st.text_input("Username Baru", placeholder="Buat username unik")
            new_password = st.text_input("Password Baru", type="password", placeholder="Minimal 3 karakter")
            confirm_password = st.text_input("Konfirmasi Password", type="password", placeholder="Ketik ulang password")
            
            submit_reg = st.form_submit_button("Register", use_container_width=True, type="primary")
            
            if submit_reg:
                if not new_username or not new_password:
                    st.error("❌ Username dan password wajib diisi!")
                elif len(new_password) < 3:
                    st.error("❌ Password minimal 3 karakter!")
                elif new_password != confirm_password:
                    st.error("❌ Password tidak cocok!")
                else:
                    users = load_users()
                    if new_username in users:
                        st.error("❌ Username sudah digunakan! Silakan pilih username lain.")
                    else:
                        users[new_username] = hash_password(new_password)
                        save_users(users)
                        save_data(new_username, [])
                        st.success("✅ Registrasi berhasil! Silakan login dengan akun baru Anda.")
                        st.balloons()

# =====================
# MAIN PROGRAM
# =====================
def main():
    # Inisialisasi semua session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = ""
    if 'transaksi' not in st.session_state:
        st.session_state.transaksi = []
    
    # Tampilkan halaman yang sesuai
    if st.session_state.logged_in:
        main_app()
    else:
        login_page()

if __name__ == "__main__":
    main()