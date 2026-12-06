import streamlit as st
from google import genai

def _buat_klien_ai():
    """Membuat koneksi ke Google Gemini API menggunakan kunci di secrets.toml."""
    api_key = st.secrets.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

def minta_penjelasan_ai(materi: str, fungsi_awal: str, detail_operasi: str, hasil_sympy: str) -> str:
    """Menghasilkan penjelasan awal berbasis 4 langkah pemecahan masalah Polya."""
    client = _buat_klien_ai()
    if client is None:
        return "⚠️ API Key belum ditemukan di dalam file `.streamlit/secrets.toml`."

    nama_materi = materi.replace(
        "Transformasi Tunggal (Translasi, Refleksi, Dilatasi, Rotasi)",
        "Transformasi Fungsi"
    )

    try:
        prompt = f"""
        Anda adalah tutor matematika bernama Rakha dari Program Studi Pendidikan Matematika yang ramah, komunikatif, dan sistematis.
        Susun penjelasan penyelesaian soal matematika SMA Kelas XI (Fase F) berdasarkan data terverifikasi berikut:

        - Materi: {nama_materi}
        - Fungsi Awal: {fungsi_awal}
        - Detail Operasi: {detail_operasi}
        - Hasil Akhir Terverifikasi (CAS SymPy): {hasil_sympy}

        Aturan Struktur & Gaya Penulisan (WAJIB DIIKUTI):
        1. Awali respons dengan paragraf perkenalan berikut:
        "Halo! Saya Rakha dari Program Studi Pendidikan Matematika. Senang sekali bisa belajar matematika bersama Anda hari ini. Pada kesempatan ini, kita akan membahas materi {nama_materi} untuk Kelas XI (Fase F) secara bersama-sama.

        Mari kita selesaikan soal berikut secara runtut dan sistematis!"

        2. Sajikan penyelesaian menggunakan **4 Sintaks Pemecahan Masalah Matematis menurut George Polya**:
           - **Tahap 1: Memahami Masalah (*Understanding the Problem*)**
             Identifikasi seluruh komponen yang diketahui (fungsi awal serta parameter operasi atau nilai $x$ yang disubstitusikan jika ada) dan nyatakan apa yang ditanyakan.
           - **Tahap 2: Merencanakan Penyelesaian (*Devising a Plan*)**
             Tuliskan konsep, definisi, atau rumus dasar yang digunakan beserta urutan strategi penyelesaiannya.
           - **Tahap 3: Melaksanakan Rencana (*Carrying Out the Plan*)**
             Jabarkan proses substitusi fungsi (termasuk tahap perantara jika komposisi 3 fungsi) dan penyederhanaan aljabar langkah demi langkah secara rinci. Jika soal juga meminta evaluasi pada nilai $x$ tertentu, lanjutkan dengan mensubstitusikan nilai $x$ tersebut hingga tepat menghasilkan: {hasil_sympy}.
           - **Tahap 4: Memeriksa Kembali (*Looking Back*)**
             Lakukan verifikasi kebenaran hasil (misalnya memeriksa kesesuaian nilai dengan grafik atau menguji titik koordinat) serta sertakan 1 catatan singkat miskonsepsi yang perlu dihindari.

        3. Gunakan format LaTeX ($...$ untuk baris kalimat dan $$...$$ untuk persamaan terpisah) pada seluruh penulisan simbol dan rumus matematika.
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        return response.text

    except Exception as e:
        return f"⚠️ Gagal menghubungi layanan AI: {e}"

def jawab_pertanyaan_lanjut(
    materi: str,
    fungsi_awal: str,
    detail_operasi: str,
    hasil_sympy: str,
    riwayat_chat: list,
    pertanyaan_siswa: str
) -> str:
    """Menjawab pertanyaan lanjutan siswa berdasarkan konteks fungsi & hasil SymPy aktif."""
    client = _buat_klien_ai()
    if client is None:
        return "⚠️ API Key belum ditemukan di dalam file `.streamlit/secrets.toml`."

    nama_materi = materi.replace(
        "Transformasi Tunggal (Translasi, Refleksi, Dilatasi, Rotasi)",
        "Transformasi Fungsi"
    )

    teks_riwayat = ""
    for pesan in riwayat_chat[-6:]:
        peran = "Siswa" if pesan["role"] == "user" else "Tutor Rakha"
        teks_riwayat += f"{peran}: {pesan['content']}\n\n"

    try:
        prompt = f"""
        Anda adalah Rakha, tutor matematika dari Program Studi Pendidikan Matematika yang sabar, ramah, dan suportif.
        Peserta didik Kelas XI (Fase F) sedang mempelajari soal berikut dan mengajukan pertanyaan lanjutan:

        [KONTEKS SOAL AKTIF]
        - Materi: {nama_materi}
        - Fungsi Awal: {fungsi_awal}
        - Detail Operasi: {detail_operasi}
        - Hasil Akhir Terverifikasi (CAS SymPy): {hasil_sympy}

        [RIWAYAT DISKUSI SEBELUMNYA]
        {teks_riwayat}

        [PERTANYAAN LANJUTAN SISWA]
        {pertanyaan_siswa}

        Aturan Menjawab:
        1. Jawab langsung pertanyaan siswa dengan bahasa Indonesia yang hangat, jelas, dan mudah dicerna siswa SMA (tidak perlu mengulang salam perkenalan panjang dari awal).
        2. Pastikan seluruh penjelasan tetap konsisten dan berpatokan pada hasil terverifikasi SymPy ({hasil_sympy}).
        3. Gunakan format LaTeX ($...$ atau $$...$$) untuk seluruh simbol dan langkah matematis.
        4. Akhiri dengan satu kalimat pemantik singkat untuk memastikan siswa sudah paham atau menawarkan bantuan bagian lain yang masih membingungkan.
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        return response.text

    except Exception as e:
        return f"⚠️ Gagal memproses pertanyaan lanjutan: {e}"