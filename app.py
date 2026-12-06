import os
import base64
import streamlit as st
import sympy as sp
from math_engine import (
    parse_fungsi,
    hitung_komposisi,
    hitung_invers,
    hitung_transformasi_tunggal,
    hitung_kombinasi_transformasi,
    evaluasi_hasil_pada_x
)
from graph_engine import buat_grafik_fungsi
from ai_tutor import minta_penjelasan_ai, jawab_pertanyaan_lanjut

st.set_page_config(
    page_title="Kalkulator Penyelesaian Fungsi dan Transformasi — Pendidikan Matematika UIN SGD",
    page_icon="🎓",
    layout="wide"
)

def ambil_sumber_logo() -> str:
    """Mengambil logo dari file lokal jika ada, atau langsung dari Wikimedia UIN SGD."""
    for nama_file in ["logo_uin.png", "logo_uin.jpg", "logo_uin.jpeg"]:
        if os.path.exists(nama_file):
            ext = "png" if nama_file.endswith(".png") else "jpeg"
            with open(nama_file, "rb") as f:
                encoded = base64.b64encode(f.read()).decode()
            return f"data:image/{ext};base64,{encoded}"
    return "https://id.wikipedia.org/wiki/Special:FilePath/Logo_UIN_SGD.jpg"

def terapkan_tema_uin_sgd():
    """Menerapkan tema warna Hijau-Biru-Putih khas UIN SGD & tipografi responsif Laptop/HP."""
    st.markdown(
        """
        <style>
        :root {
            --uin-hijau: #006837;
            --uin-hijau-tua: #004D29;
            --uin-hijau-muda: #E8F5EE;
            --uin-biru: #0B4F8A;
            --uin-biru-tua: #073763;
            --uin-biru-muda: #EBF4FC;
            --uin-putih: #FFFFFF;
            --teks-utama: #1E293B;
        }

        /* Latar belakang utama putih bersih */
        .stApp {
            background-color: var(--uin-putih);
            color: var(--teks-utama);
        }

        /* Sidebar bernuansa putih-hijau lembut dengan aksen garis biru */
        section[data-testid="stSidebar"] {
            background-color: #F4FAF7;
            border-right: 2px solid #CDE5D7;
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: var(--uin-hijau-tua) !important;
            font-size: 1.12rem !important;
        }

        /* Kop Surat Resmi */
        .kop-surat-container {
            background: linear-gradient(180deg, #FFFFFF 0%, #F7FBF9 100%);
            border: 1.5px solid #D1E7DD;
            border-top: 5px solid var(--uin-hijau);
            border-radius: 10px;
            padding: 18px 22px 14px 22px;
            margin-bottom: 14px;
            box-shadow: 0 2px 8px rgba(0, 104, 55, 0.06);
        }

        .kop-surat-flex {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 20px;
        }

        .kop-logo {
            width: 88px;
            height: auto;
            flex-shrink: 0;
            object-fit: contain;
        }

        .kop-teks {
            text-align: center;
            line-height: 1.35;
        }

        .kop-prodi {
            font-size: clamp(1.02rem, 2.1vw, 1.32rem);
            font-weight: 800;
            color: var(--uin-biru);
            letter-spacing: 0.4px;
            margin: 0;
        }

        .kop-jurusan, .kop-fakultas {
            font-size: clamp(0.92rem, 1.8vw, 1.12rem);
            font-weight: 700;
            color: var(--uin-hijau);
            letter-spacing: 0.3px;
            margin: 2px 0;
        }

        .kop-univ {
            font-size: clamp(1.08rem, 2.3vw, 1.42rem);
            font-weight: 900;
            color: var(--uin-hijau-tua);
            letter-spacing: 0.6px;
            margin: 4px 0 0 0;
        }

        .kop-visi {
            font-size: clamp(0.78rem, 1.35vw, 0.92rem);
            font-weight: 500;
            color: #334155;
            margin: 6px auto 0 auto;
            max-width: 740px;
            line-height: 1.4;
        }

        .kop-visi em {
            font-style: italic;
            color: var(--uin-biru-tua);
            font-weight: 600;
        }

        .kop-garis-ganda {
            margin-top: 12px;
            border-top: 3px solid var(--uin-hijau);
            border-bottom: 1.5px solid var(--uin-biru);
            height: 3px;
        }

        /* Judul Utama Aplikasi */
        .judul-aplikasi-box {
            background: linear-gradient(90deg, var(--uin-hijau) 0%, var(--uin-biru) 100%);
            color: #FFFFFF;
            padding: 16px 22px;
            border-radius: 10px;
            margin-bottom: 18px;
            box-shadow: 0 3px 10px rgba(11, 79, 138, 0.14);
        }

        .judul-aplikasi-box h1 {
            color: #FFFFFF !important;
            font-size: clamp(1.25rem, 2.6vw, 1.75rem) !important;
            font-weight: 800 !important;
            margin: 0 0 4px 0 !important;
            line-height: 1.3 !important;
        }

        .judul-aplikasi-box p {
            color: #E6F4EA !important;
            font-size: clamp(0.88rem, 1.5vw, 1.02rem) !important;
            margin: 0 !important;
        }

        /* Kotak Kata Bijak Integrasi di Sidebar */
        .kotak-integrasi-sidebar {
            background: linear-gradient(180deg, #FFFFFF 0%, #EBF4FC 100%);
            border-left: 4px solid var(--uin-hijau);
            border-top: 1px solid #CDE5D7;
            border-right: 1px solid #CDE5D7;
            border-bottom: 1px solid #CDE5D7;
            border-radius: 8px;
            padding: 12px 14px;
            margin-top: 10px;
            font-size: 0.86rem;
            line-height: 1.55;
            color: #1E293B;
            box-shadow: 0 1px 4px rgba(0, 104, 55, 0.05);
        }

        .kotak-integrasi-sidebar em {
            color: var(--uin-biru-tua);
            font-weight: 600;
        }

        /* Keterbacaan teks & heading di Laptop maupun HP */
        .stMarkdown p, .stMarkdown li {
            font-size: clamp(0.96rem, 1.2vw, 1.04rem);
            line-height: 1.65;
            color: var(--teks-utama);
        }

        h2, h3 {
            color: var(--uin-biru) !important;
            font-weight: 700 !important;
        }

        /* Rumus matematika LaTeX agar jelas & tidak terpotong di layar HP */
        .katex-display {
            overflow-x: auto;
            overflow-y: hidden;
            padding: 6px 2px;
        }

        .katex {
            font-size: 1.14em !important;
        }

        /* Tombol Utama (Hijau UIN) & Tombol Sekunder (Putih-Biru UIN) */
        div.stButton > button[kind="primary"] {
            background-color: var(--uin-hijau) !important;
            border: 1.5px solid var(--uin-hijau-tua) !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 1rem !important;
            min-height: 44px;
            border-radius: 8px;
        }

        div.stButton > button[kind="primary"]:hover {
            background-color: var(--uin-hijau-tua) !important;
        }

        div.stButton > button[kind="secondary"] {
            background-color: #FFFFFF !important;
            border: 1.5px solid var(--uin-biru) !important;
            color: var(--uin-biru) !important;
            font-weight: 600 !important;
            min-height: 38px;
            border-radius: 7px;
        }

        div.stButton > button[kind="secondary"]:hover {
            background-color: var(--uin-biru-muda) !important;
            border-color: var(--uin-biru-tua) !important;
        }

        /* Kotak Notifikasi Hasil */
        div[data-testid="stAlert"] {
            border-radius: 8px;
            font-size: 0.98rem;
        }

        /* Penyesuaian khusus layar HP (maksimal 640px) */
        @media (max-width: 640px) {
            .kop-surat-flex {
                flex-direction: column;
                gap: 10px;
            }
            .kop-logo {
                width: 68px;
            }
            .kop-surat-container {
                padding: 14px 12px 12px 12px;
            }
            .kop-visi {
                font-size: 0.76rem;
            }
            .judul-aplikasi-box {
                padding: 14px 16px;
                text-align: center;
            }
            .katex {
                font-size: 1.05em !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def render_kop_dan_header():
    """Menampilkan kop surat resmi Program Studi Pendidikan Matematika UIN SGD Bandung beserta visi prodi."""
    logo_url = ambil_sumber_logo()
    st.markdown(
        f"""
        <div class="kop-surat-container">
            <div class="kop-surat-flex">
                <img src="{logo_url}" alt="Logo UIN Sunan Gunung Djati Bandung" class="kop-logo" />
                <div class="kop-teks">
                    <div class="kop-prodi">PROGRAM STUDI PENDIDIKAN MATEMATIKA</div>
                    <div class="kop-jurusan">JURUSAN PENDIDIKAN MIPA</div>
                    <div class="kop-fakultas">FAKULTAS TARBIYAH DAN KEGURUAN</div>
                    <div class="kop-univ">UIN SUNAN GUNUNG DJATI BANDUNG</div>
                    <div class="kop-visi">
                        &ldquo;Mewujudkan Pendidikan Matematika yang Unggul, Kompetitif, dan Inovatif melalui
                        <em>Transformative Learning</em> Berbasis <em>Rahmatan Lil 'Alamin</em>&rdquo;
                    </div>
                </div>
            </div>
            <div class="kop-garis-ganda"></div>
        </div>

        <div class="judul-aplikasi-box">
            <h1>Kalkulator Penyelesaian Fungsi dan Transformasi</h1>
            <p>Media Pembelajaran Interaktif Matematika Wajib Fase F Kelas XI — Berbasis SymPy, Plotly &amp; Gemini AI</p>
        </div>
        """,
        unsafe_allow_html=True
    )

# Terapkan tema warna UIN SGD
terapkan_tema_uin_sgd()

# Inisialisasi state sesi
if "input_f" not in st.session_state:
    st.session_state.input_f = "x² - 2x"
if "input_g" not in st.session_state:
    st.session_state.input_g = "2x + 1"
if "input_h" not in st.session_state:
    st.session_state.input_h = "x - 3"
if "daftar_transformasi" not in st.session_state:
    st.session_state.daftar_transformasi = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "konteks_aktif" not in st.session_state:
    st.session_state.konteks_aktif = ""

def sisipkan_simbol(key_target: str, teks: str):
    """Menyisipkan simbol matematika ke akhir teks input fungsi."""
    st.session_state[key_target] = st.session_state.get(key_target, "") + teks

def atur_contoh_fungsi(contoh_f: str):
    """Mengisi kotak f(x) dengan contoh bentuk fungsi."""
    st.session_state.input_f = contoh_f

def render_toolbar_simbol(key_target: str, prefix_btn: str):
    """Menampilkan tombol cepat simbol matematika ala Equation Editor."""
    st.caption("Tombol cepat simbol matematika:")
    r1 = st.columns(3)
    r1[0].button("x²", key=f"{prefix_btn}_sq", use_container_width=True, on_click=sisipkan_simbol, args=(key_target, "x²"))
    r1[1].button("x³", key=f"{prefix_btn}_cb", use_container_width=True, on_click=sisipkan_simbol, args=(key_target, "x³"))
    r1[2].button("^( )", key=f"{prefix_btn}_pow", use_container_width=True, on_click=sisipkan_simbol, args=(key_target, "^()"))

    r2 = st.columns(3)
    r2[0].button("√( )", key=f"{prefix_btn}_sqrt", use_container_width=True, on_click=sisipkan_simbol, args=(key_target, "√()"))
    r2[1].button("( )/( )", key=f"{prefix_btn}_frac", use_container_width=True, on_click=sisipkan_simbol, args=(key_target, "()/()"))
    r2[2].button("| |", key=f"{prefix_btn}_abs", use_container_width=True, on_click=sisipkan_simbol, args=(key_target, "||"))

def render_pratinjau_rumus(teks_fungsi: str, nama_fungsi: str):
    """Menampilkan pratinjau rumus LaTeX secara langsung saat siswa mengetik."""
    try:
        expr_preview = parse_fungsi(teks_fungsi)
        st.caption(f"Pratinjau rumus **{nama_fungsi}** yang terbaca:")
        st.latex(f"{nama_fungsi} = {sp.latex(expr_preview)}")
    except Exception as err:
        st.warning(f"⚠️ {err}")

def form_parameter_transformasi(key_prefix: str):
    """Komponen input parameter untuk satu jenis transformasi."""
    jenis = st.selectbox(
        "Jenis Transformasi:",
        ["Translasi", "Refleksi", "Dilatasi", "Rotasi"],
        key=f"{key_prefix}_jenis"
    )
    params = {}
    deskripsi = ""

    if jenis == "Translasi":
        c1, c2 = st.columns(2)
        h = c1.number_input("Pergeseran horizontal (h):", value=2.0, step=1.0, key=f"{key_prefix}_h")
        k = c2.number_input("Pergeseran vertikal (k):", value=-3.0, step=1.0, key=f"{key_prefix}_k")
        params = {"h": h, "k": k}
        deskripsi = f"Translasi oleh vektor ({h:g}, {k:g})"

    elif jenis == "Refleksi":
        sumbu = st.selectbox(
            "Cermin / Sumbu Refleksi:",
            [
                "Sumbu-x (y = 0)",
                "Sumbu-y (x = 0)",
                "Garis y = x",
                "Garis y = -x",
                "Garis x = h",
                "Garis y = k"
            ],
            key=f"{key_prefix}_sumbu"
        )
        nilai_garis = 0.0
        if sumbu in ["Garis x = h", "Garis y = k"]:
            nilai_garis = st.number_input("Nilai konstanta garis (h atau k):", value=2.0, step=1.0, key=f"{key_prefix}_c")
            deskripsi = f"Refleksi terhadap {sumbu.split()[0]} {sumbu.split()[1]} = {nilai_garis:g}"
        else:
            deskripsi = f"Refleksi terhadap {sumbu}"
        params = {"sumbu": sumbu, "nilai_garis": nilai_garis}

    elif jenis == "Dilatasi":
        c1, c2 = st.columns(2)
        kx = c1.number_input("Faktor skala horizontal (kx):", value=2.0, step=0.5, key=f"{key_prefix}_kx")
        ky = c2.number_input("Faktor skala vertikal (ky):", value=2.0, step=0.5, key=f"{key_prefix}_ky")
        p1, p2 = st.columns(2)
        px = p1.number_input("Pusat dilatasi (a):", value=0.0, step=1.0, key=f"{key_prefix}_dpx")
        py = p2.number_input("Pusat dilatasi (b):", value=0.0, step=1.0, key=f"{key_prefix}_dpy")
        params = {"kx": kx, "ky": ky, "pusat_x": px, "pusat_y": py}
        deskripsi = f"Dilatasi skala ({kx:g}, {ky:g}) dengan pusat ({px:g}, {py:g})"

    elif jenis == "Rotasi":
        sudut = st.number_input("Sudut rotasi θ (derajat, + berlawanan jarum jam):", value=90.0, step=15.0, key=f"{key_prefix}_sudut")
        p1, p2 = st.columns(2)
        px = p1.number_input("Pusat rotasi (a):", value=0.0, step=1.0, key=f"{key_prefix}_rpx")
        py = p2.number_input("Pusat rotasi (b):", value=0.0, step=1.0, key=f"{key_prefix}_rpy")
        params = {"sudut": sudut, "pusat_x": px, "pusat_y": py}
        deskripsi = f"Rotasi sebesar {sudut:g}° terhadap pusat ({px:g}, {py:g})"

    return jenis, params, deskripsi

def tampilkan_persamaan_hasil(data_persamaan: dict, label_prefix: str = "Hasil Bayangan"):
    """Menampilkan persamaan bayangan dalam bentuk eksplisit maupun implisit."""
    st.success(f"**{label_prefix}:**")
    if len(data_persamaan["eksplisit_latex"]) == 1:
        st.latex(f"y = {data_persamaan['eksplisit_latex'][0]}")
    elif len(data_persamaan["eksplisit_latex"]) > 1:
        st.info("Persamaan bayangan memiliki lebih dari satu cabang fungsi (kurva implisit):")
        st.latex(data_persamaan["implisit_latex"])
        for idx, cabang in enumerate(data_persamaan["eksplisit_latex"], start=1):
            st.latex(f"y_{{{idx}}} = {cabang}")
    else:
        st.info("Persamaan bayangan berbentuk kurva implisit:")
        st.latex(data_persamaan["implisit_latex"])

def tampilkan_blok_evaluasi_x(notasi_eval: str, hasil_eval: dict, rentang: int) -> list:
    """Menampilkan kotak hasil substitusi x = a dan mengembalikan titik koordinat untuk grafik."""
    st.info(f"**Hasil Evaluasi pada $x = {hasil_eval['x_latex']}$:**")
    daftar = hasil_eval["daftar_nilai"]

    if not daftar:
        st.warning(f"Tidak ditemukan nilai $y$ real pada $x = {hasil_eval['x_latex']}$.")
        return []

    if len(daftar) == 1:
        st.latex(f"{notasi_eval} = {daftar[0]['y_latex']}")
    else:
        for idx, item in enumerate(daftar, start=1):
            st.latex(f"{notasi_eval}_{{\\text{{cabang }} {idx}}} = {item['y_latex']}")

    titik_plot = []
    ada_di_luar_rentang = False
    if hasil_eval["x_float"] is not None:
        xf = hasil_eval["x_float"]
        for item in daftar:
            if item["status"] == "real" and item["y_float"] is not None:
                yf = item["y_float"]
                titik_plot.append((xf, yf, f"({xf:g}, {yf:g})"))
                if abs(xf) > rentang or abs(yf) > rentang:
                    ada_di_luar_rentang = True

    if ada_di_luar_rentang:
        st.caption("💡 *Titik koordinat hasil evaluasi berada di luar rentang sumbu grafik saat ini. Geser pengatur **Rentang Sumbu Grafik (±)** di panel kiri atau zoom-out grafik untuk melihat titiknya.*")

    return titik_plot

# ==============================================================================
# TAMPILAN KOP SURAT, HEADER & SIDEBAR
# ==============================================================================
render_kop_dan_header()

with st.sidebar:
    st.markdown(
        """
        <div style="background: linear-gradient(90deg, #006837, #0B4F8A); color: white; padding: 10px 12px; border-radius: 8px; text-align: center; margin-bottom: 12px; font-weight: 700; font-size: 0.92rem;">
            PANEL INPUT &amp; OPERASI FUNGSI
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("1. Input Fungsi Awal")
    fungsi_f = st.text_input(
        "Masukkan ekspresi f(x):",
        key="input_f",
        placeholder="Contoh: x² - 2x atau (2x + 1)/(x - 3)"
    )
    render_toolbar_simbol("input_f", "btn_f")
    render_pratinjau_rumus(fungsi_f, "f(x)")

    with st.expander("📖 Panduan & Contoh Bentuk Fungsi"):
        st.markdown(
            """
            **Aturan Singkat Penulisan:**
            - **Kuadrat / Pangkat:** tulis `x²`, `x³`, atau `x^(2)`
            - **Pecahan:** wajib beri kurung `(pembilang)/(penyebut)`, misal `(2x + 1)/(x - 3)`
            - **Akar:** tulis `√(x + 4)` atau `√x`
            - **Nilai Mutlak:** tulis `|x - 2|`
            - **Trigonometri:** tulis `sin(x)`, `cos(x)`, `tan(x)`
            """
        )
        st.caption("Klik contoh di bawah untuk langsung mencoba:")
        c_ex1, c_ex2 = st.columns(2)
        c_ex1.button("Linear", use_container_width=True, on_click=atur_contoh_fungsi, args=("2x + 3",))
        c_ex2.button("Kuadrat", use_container_width=True, on_click=atur_contoh_fungsi, args=("x² - 4x + 3",))
        c_ex3, c_ex4 = st.columns(2)
        c_ex3.button("Pecahan", use_container_width=True, on_click=atur_contoh_fungsi, args=("(2x + 1)/(x - 3)",))
        c_ex4.button("Akar", use_container_width=True, on_click=atur_contoh_fungsi, args=("√(x + 4)",))

    st.header("2. Pilih Operasi")
    menu = st.selectbox(
        "Pilih materi yang ingin dicari:",
        [
            "Fungsi Komposisi",
            "Fungsi Invers",
            "Transformasi Tunggal (Translasi, Refleksi, Dilatasi, Rotasi)",
            "Kombinasi Transformasi Fungsi"
        ]
    )

    fungsi_h = None
    jumlah_komposisi = "2 Fungsi (f dan g)"

    if menu == "Fungsi Komposisi":
        jumlah_komposisi = st.radio(
            "Jumlah fungsi yang dikomposisikan:",
            ["2 Fungsi (f dan g)", "3 Fungsi (f, g, dan h)"],
            horizontal=True
        )

        fungsi_g = st.text_input(
            "Masukkan ekspresi g(x):",
            key="input_g",
            placeholder="Contoh: 2x + 1"
        )
        render_toolbar_simbol("input_g", "btn_g")
        render_pratinjau_rumus(fungsi_g, "g(x)")

        if jumlah_komposisi == "3 Fungsi (f, g, dan h)":
            fungsi_h = st.text_input(
                "Masukkan ekspresi h(x):",
                key="input_h",
                placeholder="Contoh: x - 3"
            )
            render_toolbar_simbol("input_h", "btn_h")
            render_pratinjau_rumus(fungsi_h, "h(x)")

            jenis_komposisi = st.selectbox(
                "Pilih bentuk komposisi 3 fungsi:",
                [
                    "(f ∘ g ∘ h)(x)",
                    "(f ∘ h ∘ g)(x)",
                    "(g ∘ f ∘ h)(x)",
                    "(g ∘ h ∘ f)(x)",
                    "(h ∘ f ∘ g)(x)",
                    "(h ∘ g ∘ f)(x)"
                ]
            )
        else:
            jenis_komposisi = st.radio(
                "Pilih bentuk komposisi 2 fungsi:",
                ["(f ∘ g)(x)", "(g ∘ f)(x)", "(f ∘ f)(x)", "(g ∘ g)(x)"]
            )

    elif menu == "Transformasi Tunggal (Translasi, Refleksi, Dilatasi, Rotasi)":
        st.subheader("3. Parameter Transformasi")
        jenis_t, params_t, deskripsi_t = form_parameter_transformasi("tunggal")

    elif menu == "Kombinasi Transformasi Fungsi":
        st.subheader("3. Susun Urutan Transformasi")
        jenis_k, params_k, deskripsi_k = form_parameter_transformasi("kombinasi")
        col_btn1, col_btn2 = st.columns(2)
        if col_btn1.button("➕ Tambah Tahap", use_container_width=True):
            st.session_state.daftar_transformasi.append({
                "jenis": jenis_k,
                "params": params_k,
                "deskripsi": deskripsi_k
            })
        if col_btn2.button("🗑️ Reset Urutan", use_container_width=True):
            st.session_state.daftar_transformasi = []

    st.divider()
    st.subheader("🎯 Evaluasi Nilai x (Opsional)")
    aktifkan_eval_x = st.checkbox(
        "Tentukan nilai hasil akhir untuk x tertentu",
        value=False,
        help="Aktifkan untuk menghitung soal seperti (f ∘ g ∘ h)(3), f⁻¹(4), atau bayangan pada x = -5"
    )
    nilai_x_str = "3"
    if aktifkan_eval_x:
        nilai_x_str = st.text_input(
            "Masukkan nilai x:",
            value="3",
            placeholder="Contoh: 3, -5, 1/2, atau 0,5"
        )

    st.divider()
    rentang_grafik = st.slider("Rentang Sumbu Grafik (±):", min_value=5, max_value=30, value=10)

    st.divider()
    st.markdown("### 🎓 Informasi Proyek")
    st.markdown(
        """
        **Pengembang:**  
        Muhamad Rakha Priyo Utomo  
        NIM. 1232050003  

        **Mata Kuliah:**  
        AI for Education (Kelas PMTK-7-D)  

        **Dosen Pengampu:**  
        - Rikrik Nurdiansyah, M.Pd.  
        - Afifah Hayati, S.Si., M.Sc.
        """
    )

    st.markdown(
        """
        <div class="kotak-integrasi-sidebar">
            &ldquo;Melalui konsep Refleksi terintegrasi Al-Qur'an Surah Al-Baqarah Ayat 112,
            kita sebagai manusia hendaknya memiliki sifat <em>hablum minallah</em> dan
            <em>hablum minannas</em>, bahwa setiap muslimin harus memiliki ikatan kepada Allah
            (Refleksi Vertikal) dan ikatan kepada manusia (Refleksi Horizontal).
            <em>Wallahu 'alam bissawwab</em>.&rdquo;
        </div>
        """,
        unsafe_allow_html=True
    )

# ==============================================================================
# AREA UTAMA: PERHITUNGAN, GRAFIK & AI TUTOR INTERAKTIF
# ==============================================================================
st.subheader(f"📌 Materi Aktif: {menu}")

ada_hasil = False
ringkasan_awal = ""
ringkasan_operasi = ""
ringkasan_hasil = ""

try:
    f_expr = parse_fungsi(fungsi_f)

    if menu == "Fungsi Komposisi":
        g_expr = parse_fungsi(fungsi_g)
        h_expr = parse_fungsi(fungsi_h) if fungsi_h is not None else None
        data = hitung_komposisi(fungsi_f, fungsi_g, jenis_komposisi, h_str=fungsi_h)

        if h_expr is not None:
            col1, col2, col3 = st.columns(3)
            col1.latex(f"f(x) = {data['f_latex']}")
            col2.latex(f"g(x) = {data['g_latex']}")
            col3.latex(f"h(x) = {data['h_latex']}")
            st.markdown("**Tahap Perantara (Komposisi Bagian Dalam):**")
            st.latex(data["tahap_antara_latex"])
        else:
            col1, col2 = st.columns(2)
            col1.latex(f"f(x) = {data['f_latex']}")
            col2.latex(f"g(x) = {data['g_latex']}")

        st.markdown("**Bentuk Substitusi:**")
        st.latex(data["notasi_latex"])
        st.success("**Hasil Akhir Fungsi Komposisi:**")
        st.latex(f"{jenis_komposisi} = {data['hasil_latex']}")

        titik_eval_plot = []
        if aktifkan_eval_x:
            hasil_eval = evaluasi_hasil_pada_x([data["hasil_expr"]], nilai_x_str=nilai_x_str)
            notasi_target = jenis_komposisi.replace("(x)", f"({hasil_eval['x_latex']})")
            titik_eval_plot = tampilkan_blok_evaluasi_x(notasi_target, hasil_eval, rentang_grafik)

        fig = buat_grafik_fungsi(
            f_expr,
            hasil_eksplisit=[data["hasil_expr"]],
            g_expr=g_expr,
            h_expr=h_expr,
            label_awal="f(x)",
            label_hasil=jenis_komposisi,
            titik_evaluasi=titik_eval_plot,
            rentang=rentang_grafik
        )
        st.plotly_chart(fig, use_container_width=True)

        ada_hasil = True
        if h_expr is not None:
            ringkasan_awal = f"f(x) = {data['f_latex']}, g(x) = {data['g_latex']}, h(x) = {data['h_latex']}"
        else:
            ringkasan_awal = f"f(x) = {data['f_latex']}, g(x) = {data['g_latex']}"

        if aktifkan_eval_x:
            ringkasan_operasi = f"Mencari fungsi komposisi {jenis_komposisi} dan menentukan nilai {notasi_target}"
            ringkasan_hasil = f"{jenis_komposisi} = {data['hasil_latex']}, sehingga {notasi_target} = {hasil_eval['ringkasan_teks']}"
        else:
            ringkasan_operasi = f"Mencari fungsi komposisi {jenis_komposisi}"
            ringkasan_hasil = f"{jenis_komposisi} = {data['hasil_latex']}"

    elif menu == "Fungsi Invers":
        data = hitung_invers(fungsi_f)
        st.latex(f"f(x) = {data['f_latex']}")
        st.success("**Hasil Fungsi Invers:**")
        if data["multi_cabang"]:
            st.warning("Fungsi tidak bijektif pada seluruh bilangan real, sehingga menghasilkan lebih dari satu cabang invers:")
            for idx, inv_tex in enumerate(data["invers_latex"], start=1):
                st.latex(f"f^{{-1}}_{{{idx}}}(x) = {inv_tex}")
        else:
            st.latex(f"f^{{-1}}(x) = {data['invers_latex'][0]}")

        titik_eval_plot = []
        if aktifkan_eval_x:
            hasil_eval = evaluasi_hasil_pada_x(data["invers_expr"], nilai_x_str=nilai_x_str)
            notasi_target = f"f^{{-1}}({hasil_eval['x_latex']})"
            titik_eval_plot = tampilkan_blok_evaluasi_x(notasi_target, hasil_eval, rentang_grafik)

        fig = buat_grafik_fungsi(
            f_expr,
            hasil_eksplisit=data["invers_expr"],
            label_awal="f(x)",
            label_hasil="f⁻¹(x)",
            garis_referensi={"tipe": "y=x", "nama": "Garis Cermin y = x"},
            titik_evaluasi=titik_eval_plot,
            rentang=rentang_grafik
        )
        st.plotly_chart(fig, use_container_width=True)

        ada_hasil = True
        ringkasan_awal = f"f(x) = {data['f_latex']}"
        teks_invers = " atau ".join([f"f⁻¹(x) = {inv}" for inv in data["invers_latex"]])
        if aktifkan_eval_x:
            ringkasan_operasi = f"Menentukan fungsi invers f⁻¹(x) dan mengevaluasi f⁻¹({hasil_eval['x_latex']})"
            ringkasan_hasil = f"{teks_invers}, sehingga f⁻¹({hasil_eval['x_latex']}) = {hasil_eval['ringkasan_teks']}"
        else:
            ringkasan_operasi = "Menentukan fungsi invers f⁻¹(x)"
            ringkasan_hasil = teks_invers

    elif menu == "Transformasi Tunggal (Translasi, Refleksi, Dilatasi, Rotasi)":
        data = hitung_transformasi_tunggal(fungsi_f, jenis_t, params_t)
        st.latex(f"f(x) = {data['f_latex']}")
        st.info(f"**Operasi:** {deskripsi_t}")
        tampilkan_persamaan_hasil(data)

        titik_eval_plot = []
        if aktifkan_eval_x:
            hasil_eval = evaluasi_hasil_pada_x(
                data["eksplisit_expr"], implisit_expr=data["implisit_expr"], nilai_x_str=nilai_x_str
            )
            notasi_target = f"g({hasil_eval['x_latex']})"
            if jenis_t == "Refleksi" and params_t["sumbu"] == "Sumbu-x (y = 0)":
                notasi_target = f"g({hasil_eval['x_latex']}) = -f({hasil_eval['x_latex']})"
            titik_eval_plot = tampilkan_blok_evaluasi_x(notasi_target, hasil_eval, rentang_grafik)

        garis_ref = None
        titik_pusat = None
        if jenis_t == "Refleksi":
            sumbu = params_t["sumbu"]
            c = params_t["nilai_garis"]
            if sumbu == "Garis y = x":
                garis_ref = {"tipe": "y=x", "nama": "Cermin y = x"}
            elif sumbu == "Garis y = -x":
                garis_ref = {"tipe": "y=-x", "nama": "Cermin y = -x"}
            elif sumbu == "Garis x = h":
                garis_ref = {"tipe": "x=c", "nilai": c, "nama": f"Cermin x = {c:g}"}
            elif sumbu == "Garis y = k":
                garis_ref = {"tipe": "y=c", "nilai": c, "nama": f"Cermin y = {c:g}"}
        elif jenis_t in ["Dilatasi", "Rotasi"]:
            titik_pusat = (params_t["pusat_x"], params_t["pusat_y"])

        fig = buat_grafik_fungsi(
            f_expr,
            hasil_eksplisit=data["eksplisit_expr"],
            hasil_implisit=data["implisit_expr"],
            label_awal="Fungsi Awal f(x)",
            label_hasil="Bayangan g(x)",
            garis_referensi=garis_ref,
            titik_pusat=titik_pusat,
            titik_evaluasi=titik_eval_plot,
            rentang=rentang_grafik
        )
        st.plotly_chart(fig, use_container_width=True)

        ada_hasil = True
        ringkasan_awal = f"y = f(x) = {data['f_latex']}"
        pers_bayangan = f"g(x) = {data['eksplisit_latex'][0]}" if len(data["eksplisit_latex"]) == 1 else data["implisit_latex"]
        if aktifkan_eval_x:
            ringkasan_operasi = f"{deskripsi_t} dan menentukan nilai bayangan pada x = {hasil_eval['x_latex']}"
            ringkasan_hasil = f"{pers_bayangan}, dan pada x = {hasil_eval['x_latex']} diperoleh nilai = {hasil_eval['ringkasan_teks']}"
        else:
            ringkasan_operasi = deskripsi_t
            ringkasan_hasil = pers_bayangan

    elif menu == "Kombinasi Transformasi Fungsi":
        if not st.session_state.daftar_transformasi:
            st.info("Pilih parameter transformasi di panel kiri, lalu klik **➕ Tambah Tahap** untuk menyusun kombinasi transformasi berurutan.")
        else:
            data = hitung_kombinasi_transformasi(fungsi_f, st.session_state.daftar_transformasi)
            st.latex(f"f(x) = {data['f_latex']}")

            for tahap in data["tahapan"]:
                with st.expander(f"Tahap {tahap['urutan']}: {tahap['deskripsi']}", expanded=True):
                    if len(tahap["eksplisit_latex"]) == 1:
                        st.latex(f"y = {tahap['eksplisit_latex'][0]}")
                    else:
                        st.latex(tahap["implisit_latex"])

            akhir = data["akhir"]
            tampilkan_persamaan_hasil(akhir, label_prefix="Hasil Akhir Kombinasi Transformasi")

            titik_eval_plot = []
            if aktifkan_eval_x:
                hasil_eval = evaluasi_hasil_pada_x(
                    akhir["eksplisit_expr"], implisit_expr=akhir["implisit_expr"], nilai_x_str=nilai_x_str
                )
                notasi_target = f"g({hasil_eval['x_latex']})"
                titik_eval_plot = tampilkan_blok_evaluasi_x(notasi_target, hasil_eval, rentang_grafik)

            fig = buat_grafik_fungsi(
                f_expr,
                hasil_eksplisit=akhir["eksplisit_expr"],
                hasil_implisit=akhir["implisit_expr"],
                label_awal="Fungsi Awal f(x)",
                label_hasil="Bayangan Akhir",
                titik_evaluasi=titik_eval_plot,
                rentang=rentang_grafik
            )
            st.plotly_chart(fig, use_container_width=True)

            ada_hasil = True
            ringkasan_awal = f"y = f(x) = {data['f_latex']}"
            operasi_gabung = " dilanjutkan dengan ".join([t["deskripsi"] for t in data["tahapan"]])
            pers_akhir = f"g(x) = {akhir['eksplisit_latex'][0]}" if len(akhir["eksplisit_latex"]) == 1 else akhir["implisit_latex"]
            if aktifkan_eval_x:
                ringkasan_operasi = f"{operasi_gabung}, kemudian menentukan nilai bayangan akhir pada x = {hasil_eval['x_latex']}"
                ringkasan_hasil = f"{pers_akhir}, dan pada x = {hasil_eval['x_latex']} diperoleh nilai = {hasil_eval['ringkasan_teks']}"
            else:
                ringkasan_operasi = operasi_gabung
                ringkasan_hasil = pers_akhir

    # ==========================================================================
    # BAGIAN AI TUTOR & DISKUSI LANJUTAN
    # ==========================================================================
    if ada_hasil:
        konteks_sekarang = f"{menu}|{ringkasan_awal}|{ringkasan_operasi}|{ringkasan_hasil}|{aktifkan_eval_x}|{nilai_x_str}"
        if st.session_state.konteks_aktif != konteks_sekarang:
            st.session_state.konteks_aktif = konteks_sekarang
            st.session_state.chat_history = []

        st.divider()
        st.subheader("🤖 AI Tutor — Penjelasan Polya & Diskusi Interaktif")

        col_ai1, col_ai2 = st.columns([3, 1])
        with col_ai1:
            if st.button("✨ Jelaskan Langkah Penyelesaian (4 Tahap Polya)", type="primary"):
                with st.spinner("Tutor Rakha sedang menyusun langkah penyelesaian..."):
                    penjelasan = minta_penjelasan_ai(
                        materi=menu,
                        fungsi_awal=ringkasan_awal,
                        detail_operasi=ringkasan_operasi,
                        hasil_sympy=ringkasan_hasil
                    )
                    st.session_state.chat_history = [{"role": "assistant", "content": penjelasan}]
                    st.rerun()

        with col_ai2:
            if st.session_state.chat_history:
                if st.button("🧹 Bersihkan Obrolan", use_container_width=True):
                    st.session_state.chat_history = []
                    st.rerun()

        for pesan in st.session_state.chat_history:
            ikon = "🧑‍🎓" if pesan["role"] == "user" else "👨‍🏫"
            with st.chat_message(pesan["role"], avatar=ikon):
                st.markdown(pesan["content"])

        pertanyaan_baru = st.chat_input(
            "Ada bagian yang masih bingung? Tanyakan ke Tutor Rakha di sini..."
        )
        if pertanyaan_baru:
            st.session_state.chat_history.append({"role": "user", "content": pertanyaan_baru})
            with st.spinner("Tutor Rakha sedang mengetik jawaban..."):
                jawaban_lanjut = jawab_pertanyaan_lanjut(
                    materi=menu,
                    fungsi_awal=ringkasan_awal,
                    detail_operasi=ringkasan_operasi,
                    hasil_sympy=ringkasan_hasil,
                    riwayat_chat=st.session_state.chat_history[:-1],
                    pertanyaan_siswa=pertanyaan_baru
                )
            st.session_state.chat_history.append({"role": "assistant", "content": jawaban_lanjut})
            st.rerun()

    st.divider()
    st.markdown(
        """
        <div style="background-color: #F4FAF7; border-left: 4px solid #006837; border-right: 4px solid #0B4F8A; padding: 12px 16px; border-radius: 6px; font-size: 0.9rem; color: #1E293B;">
            Dikembangkan oleh <strong>Muhamad Rakha Priyo Utomo</strong> (NIM. 1232050003) &bull;
            Mata Kuliah <strong>AI for Education</strong> — Kelas <strong>PMTK-7-D</strong><br/>
            Dosen Pengampu: <strong>Rikrik Nurdiansyah, M.Pd.</strong> &amp; <strong>Afifah Hayati, S.Si., M.Sc.</strong>
        </div>
        """,
        unsafe_allow_html=True
    )

except Exception as e:
    st.error(f"Terjadi kesalahan: {e}")