import streamlit as st
import pandas as pd
import json
from PIL import Image
from google import genai

# Konfigurasi Halaman Web
st.set_page_config(page_title="TikTok Product Hunter", layout="wide")
st.title("🎯 TikTok Product Hunter & AI Script Generator")
st.write("Unggah screenshot halaman Marketplace Produk dari aplikasi TikTok HP Anda, lalu biarkan AI menyaring produk baru dengan pesaing terendah dan membuatkan naskah videonya.")

# Panel Pengaturan di Samping (Sidebar)
with st.sidebar:
    st.header("🔑 Pengaturan Kunci AI")
    gemini_key = st.text_input("Google AI Studio API Key", type="password", help="Tempel kunci ...yPjQ dari Google AI Studio Anda di sini")
    
    st.divider()
    st.subheader("🎛️ Kriteria Penyaringan")
    max_terjual = st.number_input("Maksimal Jumlah Terjual / Afiliator", min_value=0, max_value=100000, value=10, help="Isi 0 jika hanya ingin mencari produk yang benar-benar baru (0 terjual)")
    min_komisi = st.number_input("Minimal Komisi (%)", min_value=1, max_value=90, value=10)

# Area Unggah Gambar Screenshot dari HP
st.info("💡 **Tips Riset di HP:** Di halaman **Temukan** aplikasi TikTok Anda, tekan ikon **Filter (garis dua)** di sebelah kiri *Sampel gratis* -> urutkan berdasarkan **Terbaru** -> ambil screenshot -> unggah ke sini!")
gambar_upload = st.file_uploader("Pilih 1 atau beberapa gambar screenshot katalog dari HP (.jpg, .png):", type=["jpg", "jpeg", "png"], accept_multiple_files=True)
tombol_proses_gambar = st.button("🔍 Baca Gambar & Saring Produk Sekarang", type="primary")

if tombol_proses_gambar:
    if not gemini_key:
        st.error("⚠️ Masukkan Google AI Studio API Key Anda di panel sebelah kiri terlebih dahulu.")
    elif not gambar_upload:
        st.warning("⚠️ Silakan unggah minimal 1 gambar screenshot katalog terlebih dahulu.")
    else:
        with st.spinner("AI sedang membaca semua produk di dalam gambar dan menghitung komisinya..."):
            try:
                client = genai.Client(api_key=gemini_key)
                daftar_gambar = [Image.open(img) for img in gambar_upload]
                prompt = """
                Ekstrak semua daftar produk yang terlihat lengkap pada gambar screenshot halaman TikTok Shop Affiliate (Temukan) ini menjadi format JSON array murni (tanpa teks tambahan, tanpa markdown ```json).
                Perhatikan aturan ekstraksi berikut untuk setiap produk:
                - "Nama Produk": string nama lengkap produk yang terlihat.
                - "Harga": string harga jual utama (contoh: "Rp7.399" atau "Rp78.400").
                - "Komisi (Rp)": string nominal pada tulisan "Peroleh Rp..." (contoh: "Rp2.610").
                - "Komisi (%)": angka float persentase komisi yang dihitung dari (nominal Peroleh dibagi Harga dikali 100), bulatkan 1 angka di belakang koma (contoh: 35.3).
                - "Jumlah Terjual": angka integer penuh dari tulisan "... terjual" (contoh: jika tertulis "8.4K terjual" tulis 8400; jika tertulis "4.9K terjual" tulis 4900; jika tertulis "15 terjual" tulis 15; jika tidak ada tulisan terjual tulis 0).
                - "Info Sampel": string status sampel jika ada (contoh: "Sampel gratis", "Sampel yang bisa dikembalikan", atau "-").
                """
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[prompt, *daftar_gambar],
                )
                hasil_bersih = response.text.strip().removeprefix("```json").removesuffix("```").strip()
                data_json = json.loads(hasil_bersih)
                df = pd.DataFrame(data_json)
                
                df_tersaring = df[(df["Jumlah Terjual"] <= max_terjual) & (df["Komisi (%)"] >= min_komisi)]
                st.session_state["hasil_produk"] = df_tersaring
                st.session_state["semua_produk"] = df
            except Exception as e:
                st.error(f"Gagal memproses gambar katalog: {e}")

# Menampilkan Hasil Penyaringan & Fitur Script Video AI
if "hasil_produk" in st.session_state:
    hasil = st.session_state["hasil_produk"]
    st.divider()
    st.subheader(f"🏆 Ditemukan {len(hasil)} Produk Potensial Sesuai Filter Anda")
    
    if hasil.empty:
        st.warning("Tidak ada produk pada gambar ini yang memenuhi batas filter Anda. Coba naikkan angka 'Maksimal Jumlah Terjual' di menu sebelah kiri, atau urutkan katalog HP berdasarkan 'Terbaru'.")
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
                        response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt_script)
                        st.success("Naskah Video Siap Digunakan!")
                        st.write(response.text)
                except Exception as e:
                    st.error(f"Gagal memanggil AI: {e}")

    if "semua_produk" in st.session_state:
        with st.expander("Lihat semua produk yang berhasil terbaca dari screenshot sebelum difilter"):
            st.dataframe(st.session_state["semua_produk"], use_container_width=True)
