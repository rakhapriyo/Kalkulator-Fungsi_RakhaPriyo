import streamlit as st
import sympy as sp
from math_engine import (
    parse_fungsi,
    hitung_komposisi,
    hitung_invers,
    hitung_transformasi_tunggal,
    hitung_kombinasi_transformasi
)
from graph_engine import buat_grafik_fungsi
from ai_tutor import minta_penjelasan_ai, jawab_pertanyaan_lanjut

st.set_page_config(
    page_title="Kalkulator Transformasi Fungsi AI",
    page_icon="📈",
    layout="wide"
)

# Inisialisasi state sesi
if "input_f" not in st.session_state:
    st.session_state.input_f = "x² - 2x"
if "input_g" not in st.session_state:
    st.session_state.input_g = "x + 1"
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

# ==============================================================================
# TAMPILAN UTAMA & SIDEBAR
# ==============================================================================
st.title("📈 Kalkulator Penyelesaian Fungsi & Transformasi")
st.caption("Matematika Wajib Fase F Kelas XI — Berbasis SymPy, Plotly & Gemini AI")

with st.sidebar:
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

    if menu == "Fungsi Komposisi":
        fungsi_g = st.text_input(
            "Masukkan ekspresi g(x):",
            key="input_g",
            placeholder="Contoh: x + 1 atau √(x)"
        )
        render_toolbar_simbol("input_g", "btn_g")
        render_pratinjau_rumus(fungsi_g, "g(x)")

        jenis_komposisi = st.radio(
            "Bentuk komposisi:",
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
    rentang_grafik = st.slider("Rentang Sumbu Grafik (±):", min_value=5, max_value=25, value=10)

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

# ==============================================================================
# AREA UTAMA: PERHITUNGAN, GRAFIK & AI TUTOR INTERAKTIF
# ==============================================================================
st.subheader(f"Menu Aktif: {menu}")

ada_hasil = False
ringkasan_awal = ""
ringkasan_operasi = ""
ringkasan_hasil = ""

try:
    f_expr = parse_fungsi(fungsi_f)

    if menu == "Fungsi Komposisi":
        g_expr = parse_fungsi(fungsi_g)
        data = hitung_komposisi(fungsi_f, fungsi_g, jenis_komposisi)
        col1, col2 = st.columns(2)
        col1.latex(f"f(x) = {data['f_latex']}")
        col2.latex(f"g(x) = {data['g_latex']}")
        st.markdown("**Bentuk Substitusi:**")
        st.latex(data["notasi_latex"])
        st.success("**Hasil Akhir:**")
        st.latex(f"{jenis_komposisi} = {data['hasil_latex']}")

        fig = buat_grafik_fungsi(
            f_expr,
            hasil_eksplisit=[data["hasil_expr"]],
            g_expr=g_expr,
            label_awal="f(x)",
            label_hasil=jenis_komposisi,
            rentang=rentang_grafik
        )
        st.plotly_chart(fig, use_container_width=True)

        ada_hasil = True
        ringkasan_awal = f"f(x) = {data['f_latex']}, g(x) = {data['g_latex']}"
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

        fig = buat_grafik_fungsi(
            f_expr,
            hasil_eksplisit=data["invers_expr"],
            label_awal="f(x)",
            label_hasil="f⁻¹(x)",
            garis_referensi={"tipe": "y=x", "nama": "Garis Cermin y = x"},
            rentang=rentang_grafik
        )
        st.plotly_chart(fig, use_container_width=True)

        ada_hasil = True
        ringkasan_awal = f"f(x) = {data['f_latex']}"
        ringkasan_operasi = "Menentukan fungsi invers f⁻¹(x)"
        ringkasan_hasil = " atau ".join([f"f⁻¹(x) = {inv}" for inv in data["invers_latex"]])

    elif menu == "Transformasi Tunggal (Translasi, Refleksi, Dilatasi, Rotasi)":
        data = hitung_transformasi_tunggal(fungsi_f, jenis_t, params_t)
        st.latex(f"f(x) = {data['f_latex']}")
        st.info(f"**Operasi:** {deskripsi_t}")
        tampilkan_persamaan_hasil(data)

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
            rentang=rentang_grafik
        )
        st.plotly_chart(fig, use_container_width=True)

        ada_hasil = True
        ringkasan_awal = f"y = {data['f_latex']}"
        ringkasan_operasi = deskripsi_t
        ringkasan_hasil = f"y = {data['eksplisit_latex'][0]}" if len(data["eksplisit_latex"]) == 1 else data["implisit_latex"]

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

            fig = buat_grafik_fungsi(
                f_expr,
                hasil_eksplisit=akhir["eksplisit_expr"],
                hasil_implisit=akhir["implisit_expr"],
                label_awal="Fungsi Awal f(x)",
                label_hasil="Bayangan Akhir",
                rentang=rentang_grafik
            )
            st.plotly_chart(fig, use_container_width=True)

            ada_hasil = True
            ringkasan_awal = f"y = {data['f_latex']}"
            ringkasan_operasi = " dilanjutkan dengan ".join([t["deskripsi"] for t in data["tahapan"]])
            ringkasan_hasil = f"y = {akhir['eksplisit_latex'][0]}" if len(akhir["eksplisit_latex"]) == 1 else akhir["implisit_latex"]

    # ==========================================================================
    # BAGIAN AI TUTOR & DISKUSI LANJUTAN
    # ==========================================================================
    if ada_hasil:
        konteks_sekarang = f"{menu}|{ringkasan_awal}|{ringkasan_operasi}|{ringkasan_hasil}"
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
    st.caption(
        "Dikembangkan oleh **Muhamad Rakha Priyo Utomo** (NIM. 1232050003) | "
        "Mata Kuliah **AI for Education** — Kelas **PMTK-7-D** | "
        "Dosen Pengampu: **Rikrik Nurdiansyah, M.Pd.** & **Afifah Hayati, S.Si., M.Sc.**"
    )

except Exception as e:
    st.error(f"Terjadi kesalahan: {e}")