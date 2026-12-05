import streamlit as st
import pandas as pd
import io
import json
from google import genai

# Konfigurasi Halaman Web
st.set_page_config(page_title="TikTok Product Hunter", layout="wide")
st.title("🎯 TikTok Product Hunter & AI Script Generator")
st.write("Tempel data produk dari TikTok Affiliate Center untuk menyaring produk baru dengan sedikit pesaing dan membuat naskah promosinya otomatis.")

# Panel Pengaturan di Samping (Sidebar)
with st.sidebar:
    st.header("🔑 Pengaturan Kunci AI")
    gemini_key = st.text_input("Google AI Studio API Key", type="password", help="Tempel kunci ...yPjQ dari Google AI Studio Anda di sini")
    
    st.divider()
    st.subheader("🎛️ Kriteria Penyaringan")
    max_afiliator = st.number_input("Maksimal Jumlah Afiliator / Video", min_value=0, max_value=100, value=2, help="0 berarti belum ada kreator yang mempromosikan")
    min_komisi = st.number_input("Minimal Komisi (%)", min_value=1, max_value=80, value=10)

# Tab Input Data Nyata
tab1, tab2 = st.tabs(["📋 Tempel Data dari Halaman Affiliate Center (Paling Cepat)", "📁 Unggah File CSV / Excel"])

with tab1:
    st.info("💡 **Cara Pakai:** Buka **TikTok Affiliate Center** di browser Anda -> blok daftar produk di layar (tekan `Ctrl + A` lalu `Ctrl + C`) -> tempel di kotak bawah ini (`Ctrl + V`). AI akan otomatis merapikan dan menyaringnya!")
    teks_mentah = st.text_area("Tempel seluruh teks katalog dari halaman TikTok Affiliate Center di sini:", height=200, placeholder="Tempel (Ctrl+V) hasil salinan dari halaman Affiliate Center di sini...")
    tombol_proses_teks = st.button("🔍 Ekstrak & Saring Produk Sekarang", type="primary")

    if tombol_proses_teks:
        if not gemini_key:
            st.error("⚠️ Masukkan Google AI Studio API Key Anda di panel sebelah kiri terlebih dahulu.")
        elif not teks_mentah.strip():
            st.warning("⚠️ Kotak teks masih kosong. Silakan salin dan tempel daftar produk dari TikTok Affiliate Center terlebih dahulu.")
        else:
            with st.spinner("AI sedang membaca katalog dan menyaring produk dengan pesaing terendah..."):
                try:
                    client = genai.Client(api_key=gemini_key)
                    prompt = f"""
                    Ekstrak semua daftar produk dari teks mentah halaman TikTok Affiliate Center berikut menjadi format JSON array murni (tanpa teks tambahan, tanpa markdown ```json).
                    Setiap objek dalam JSON harus memiliki kunci persis seperti ini:
                    - "Nama Produk" (string)
                    - "Harga" (string, contoh: "Rp 50.000")
                    - "Komisi (%)" (angka integer/float saja tanpa tanda persen, contoh: 15)
                    - "Jumlah Afiliator" (angka integer jumlah kreator/video/terjual yang tertera, jika tertulis 0 atau tidak ada tulis 0)
                    - "Estimasi Komisi (Rp)" (string, contoh: "Rp 7.500")

                    Teks mentah:
                    {teks_mentah[:15000]}
                    """
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt,
                    )
                    hasil_bersih = response.text.strip().removeprefix("```json").removesuffix("```").strip()
                    data_json = json.loads(hasil_bersih)
                    df = pd.DataFrame(data_json)
                    
                    # Menyaring berdasarkan batas afiliator dan minimal komisi
                    df_tersaring = df[(df["Jumlah Afiliator"] <= max_afiliator) & (df["Komisi (%)"] >= min_komisi)]
                    st.session_state["hasil_produk"] = df_tersaring
                    st.session_state["semua_produk"] = df
                except Exception as e:
                    st.error(f"Gagal memproses data katalog: {e}")

with tab2:
    file_upload = st.file_uploader("Unggah file daftar produk (.csv atau .xlsx)", type=["csv", "xlsx"])
    if file_upload is not None:
        try:
            df_file = pd.read_csv(file_upload) if file_upload.name.endswith(".csv") else pd.read_excel(file_upload)
            st.session_state["hasil_produk"] = df_file
        except Exception as e:
            st.error(f"Gagal membaca file: {e}")

# Menampilkan Hasil Penyaringan & Fitur Script Video AI
if "hasil_produk" in st.session_state:
    hasil = st.session_state["hasil_produk"]
    st.divider()
    st.subheader(f"🏆 Ditemukan {len(hasil)} Produk Potensial Sesuai Filter Anda")
    
    if hasil.empty:
        st.warning("Tidak ada produk yang memenuhi kriteria filter Anda. Coba naikkan batas Maksimal Jumlah Afiliator di menu sebelah kiri.")
        if "semua_produk" in st.session_state:
            with st.expander("Lihat semua produk yang berhasil terbaca sebelum difilter"):
                st.dataframe(st.session_state["semua_produk"], use_container_width=True)
    else:
        st.dataframe(hasil, use_container_width=True)
        
        st.divider()
        st.subheader("✨ Buat Naskah Promosi TikTok Otomatis")
        produk_pilihan = st.selectbox("Pilih produk untuk dibuatkan konsep konten:", hasil["Nama Produk"].tolist())
        
        if st.button("🎬 Buatkan Ide Konten & Script Video"):
            if not gemini_key:
                st.error("⚠️ Masukkan Google AI Studio API Key Anda di menu sebelah kiri terlebih dahulu.")
            else:
                try:
                    client = genai.Client(api_key=gemini_key)
                    prompt_script = f"Buatkan 1 konsep video TikTok pendek (30 detik) yang sangat menarik dan persuasif untuk mempromosikan produk afiliasi bernama '{produk_pilihan}'. Sertakan: 1) Kalimat pembuka (Hook 3 detik pertama) yang bikin penonton berhenti scrolling, 2) Poin keunggulan produk, 3) Ajakan klik keranjang kuning (Call to Action)."
                    with st.spinner("AI sedang merancang naskah video..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt_script,
                        )
                        st.success("Naskah Video Siap Digunakan!")
                        st.write(response.text)
                except Exception as e:
                    st.error(f"Gagal memanggil AI: {e}")
