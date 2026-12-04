import streamlit as st
import pandas as pd
import requests
from google import genai

# Konfigurasi Halaman Web
st.set_page_config(page_title="TikTok Product Hunter", layout="wide")
st.title("🎯 TikTok Product Hunter & AI Script Generator")
st.write("Temukan produk terbaru dengan sedikit pesaing afiliator dan buat ide kontennya otomatis.")

# Panel Pengaturan di Samping (Sidebar)
with st.sidebar:
    st.header("🔑 Pengaturan Kunci Akses")
    gemini_key = st.text_input("Google AI Studio API Key", type="password", help="Tempel kunci dari Google AI Studio Anda di sini")
    
    st.divider()
    st.subheader("Koneksi TikTok Shop (Opsional)")
    mode_data = st.radio("Sumber Data:", ["Mode Uji Coba (Simulasi)", "TikTok Shop API Resmi"])
    tiktok_app_key = st.text_input("TikTok App Key", type="password", disabled=(mode_data == "Mode Uji Coba (Simulasi)"))
    tiktok_token = st.text_input("TikTok Access Token", type="password", disabled=(mode_data == "Mode Uji Coba (Simulasi)"))

# Bagian Pencarian & Filter Utama
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    kata_kunci = st.text_input("Kata Kunci / Kategori Produk", placeholder="Contoh: parfum, skincare, gadget...")
with col2:
    max_afiliator = st.number_input("Maksimal Jumlah Afiliator", min_value=0, max_value=50, value=2, help="0 berarti belum ada yang mempromosikan")
with col3:
    min_komisi = st.number_input("Minimal Komisi (%)", min_value=1, max_value=80, value=10)

tombol_cari = st.button("🔍 Cari Produk Baru Sekarang", type="primary")

# Data Contoh untuk Uji Coba Tampilan
def ambil_data_simulasi(keyword):
    data_contoh = [
        {"Nama Produk": f"Parfum Extrait De Parfum Varian Baru ({keyword})", "Waktu Rilis": "2 jam lalu", "Jumlah Afiliator": 0, "Terjual": 0, "Harga": "Rp 85.000", "Komisi (%)": 20, "Link": "https://tiktok.com"},
        {"Nama Produk": f"Botol Minum Termos Minimalis ({keyword})", "Waktu Rilis": "5 jam lalu", "Jumlah Afiliator": 1, "Terjual": 2, "Harga": "Rp 65.000", "Komisi (%)": 15, "Link": "https://tiktok.com"},
        {"Nama Produk": f"Serum Wajah Niacinamide 10% ({keyword})", "Waktu Rilis": "1 hari lalu", "Jumlah Afiliator": 12, "Terjual": 150, "Harga": "Rp 45.000", "Komisi (%)": 12, "Link": "https://tiktok.com"},
        {"Nama Produk": f"Lampu Tidur Proyektor Galaxy ({keyword})", "Waktu Rilis": "3 jam lalu", "Jumlah Afiliator": 0, "Terjual": 0, "Harga": "Rp 110.000", "Komisi (%)": 25, "Link": "https://tiktok.com"},
    ]
    return pd.DataFrame(data_contoh)

# Proses Pencarian Saat Tombol Ditekan
if tombol_cari:
    if not kata_kunci:
        st.warning("Silakan masukkan kata kunci produk terlebih dahulu.")
    else:
        with st.spinner("Sedang mencari dan menyaring produk..."):
            if mode_data == "Mode Uji Coba (Simulasi)":
                df = ambil_data_simulasi(kata_kunci)
            else:
                st.info("Pastikan TikTok App Key dan Access Token sudah terisi untuk menarik data langsung.")
                df = pd.DataFrame()

            # Menyaring sesuai kriteria user
            if not df.empty:
                hasil = df[(df["Jumlah Afiliator"] <= max_afiliator) & (df["Komisi (%)"] >= min_komisi)]
                st.session_state["hasil_pencarian"] = hasil

# Menampilkan Hasil & Fitur AI Script
if "hasil_pencarian" in st.session_state:
    hasil = st.session_state["hasil_pencarian"]
    st.subheader(f"📋 Ditemukan {len(hasil)} Produk Potensial")
    
    if hasil.empty:
        st.info("Tidak ada produk yang cocok dengan filter Anda. Coba naikkan batas maksimal afiliator.")
    else:
        st.dataframe(hasil, use_container_width=True)
        
        st.divider()
        st.subheader("✨ Buat Naskah Promosi TikTok dengan AI")
        produk_pilihan = st.selectbox("Pilih produk dari daftar di atas:", hasil["Nama Produk"].tolist())
        
        if st.button("🎬 Buatkan Ide Konten & Script Video"):
            if not gemini_key:
                st.error("Masukkan Google AI Studio API Key Anda di menu sebelah kiri terlebih dahulu.")
            else:
                try:
                    client = genai.Client(api_key=gemini_key)
                    prompt = f"Buatkan 1 konsep video TikTok pendek (30 detik) yang menarik dan persuasif untuk mempromosikan produk afiliasi baru bernama '{produk_pilihan}'. Sertakan kalimat pembuka (hook) yang bikin penasaran, poin keunggulan produk, dan ajakan klik keranjang kuning."
                    with st.spinner("AI sedang merancang naskah video..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt,
                        )
                        st.success("Naskah Video Siap Digunakan!")
                        st.write(response.text)
                except Exception as e:
                    st.error(f"Gagal memanggil AI: {e}")
