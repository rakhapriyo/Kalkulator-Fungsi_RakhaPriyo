import re
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor
)

x, y = sp.symbols('x y')

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

def _normalisasi_input(expr_str: str) -> str:
    """Mengubah penulisan simbol matematika natural siswa menjadi sintaks standar."""
    if not expr_str or not expr_str.strip():
        raise ValueError("Kotak fungsi masih kosong. Silakan masukkan rumus fungsi terlebih dahulu.")

    # Hapus awalan seperti 'f(x) =', 'g(x) =', 'h(x) =', atau 'y =' jika ikut diketik
    teks = re.sub(r'^\s*(?:[fgh]\s*\(\s*x\s*\)|y)\s*=\s*', '', expr_str.strip(), flags=re.IGNORECASE)

    # Ubah pangkat Unicode (x², x³, dst.) menjadi sintaks pangkat
    peta_pangkat = {
        '⁰': '**0', '¹': '**1', '²': '**2', '³': '**3', '⁴': '**4',
        '⁵': '**5', '⁶': '**6', '⁷': '**7', '⁸': '**8', '⁹': '**9'
    }
    for simbol, pengganti in peta_pangkat.items():
        teks = teks.replace(simbol, pengganti)

    # Ubah operator matematika ala Word/kalkulator
    teks = teks.replace('×', '*').replace('·', '*').replace('÷', '/').replace('−', '-')

    # Ubah desimal koma (misal 0,5) menjadi titik (0.5)
    teks = re.sub(r'(\d),(\d)', r'\1.\2', teks)

    # Ubah simbol akar √(...) atau √x menjadi sqrt(...)
    teks = teks.replace('√(', 'sqrt(')
    teks = re.sub(r'√([a-zA-Z0-9]+)', r'sqrt(\1)', teks)

    # Ubah tanda nilai mutlak |...| menjadi Abs(...)
    teks = re.sub(r'\|([^|]+)\|', r'Abs(\1)', teks)

    # Validasi keseimbangan tanda kurung
    if teks.count('(') != teks.count(')'):
        raise ValueError("Jumlah kurung buka '(' dan kurung tutup ')' belum seimbang. Periksa kembali penulisan pecahan atau akar Anda.")

    return teks

def parse_fungsi(expr_str: str):
    """Mengubah teks input siswa menjadi ekspresi simbolik SymPy."""
    teks_bersih = _normalisasi_input(expr_str)
    local_dict = {
        'x': x, 'y': y,
        'sqrt': sp.sqrt, 'sin': sp.sin, 'cos': sp.cos,
        'tan': sp.tan, 'log': sp.log, 'exp': sp.exp,
        'Abs': sp.Abs, 'pi': sp.pi
    }
    try:
        return parse_expr(teks_bersih, local_dict=local_dict, transformations=TRANSFORMATIONS)
    except Exception:
        raise ValueError(
            "Format fungsi belum terbaca. Pastikan tanda kurung pada pecahan atau akar sudah lengkap (lihat Panduan Penulisan)."
        )

def parse_nilai_x(val_str: str):
    """Mengubah input nilai x (misal 3, -5, 1/2, 0,5) menjadi konstanta simbolik SymPy."""
    if not val_str or not val_str.strip():
        raise ValueError("Masukkan nilai x terlebih dahulu (contoh: 3 atau -5).")
    teks_bersih = _normalisasi_input(val_str)
    local_dict = {'sqrt': sp.sqrt, 'pi': sp.pi, 'e': sp.E}
    try:
        nilai_expr = parse_expr(teks_bersih, local_dict=local_dict, transformations=TRANSFORMATIONS)
    except Exception:
        raise ValueError("Nilai x tidak valid. Masukkan bilangan seperti 3, -5, 1/2, atau 0,5.")
    if nilai_expr.free_symbols:
        raise ValueError("Nilai x harus berupa bilangan konstanta (bukan variabel).")
    return sp.simplify(nilai_expr)

def evaluasi_hasil_pada_x(eksplisit_list: list, implisit_expr=None, nilai_x_str: str = "") -> dict:
    """Mengevaluasi hasil fungsi eksplisit maupun kurva implisit pada x = a."""
    a_expr = parse_nilai_x(nilai_x_str)
    a_float = float(sp.N(a_expr)) if a_expr.is_real and a_expr.is_finite else None

    kandidat_y = []
    if eksplisit_list and len(eksplisit_list) > 0:
        for expr_y in eksplisit_list:
            kandidat_y.append(sp.simplify(expr_y.subs(x, a_expr)))
    elif implisit_expr is not None:
        pers_y = sp.simplify(implisit_expr.subs(x, a_expr))
        try:
            sol_y = sp.solve(pers_y, y)
            kandidat_y = [sp.simplify(s) for s in sol_y]
        except Exception:
            kandidat_y = []

    daftar_nilai = []
    ringkasan_items = []

    for val in kandidat_y:
        if val.is_finite is False or val in [sp.zoo, sp.oo, -sp.oo, sp.nan]:
            daftar_nilai.append({
                "y_expr": val,
                "y_latex": r"\text{Tidak terdefinisi (pembagian dengan nol)}",
                "y_float": None,
                "status": "undefined"
            })
            ringkasan_items.append("Tidak terdefinisi")
        elif val.is_real is False:
            daftar_nilai.append({
                "y_expr": val,
                "y_latex": f"{sp.latex(val)} \\; (\\text{{bukan bilangan real}})",
                "y_float": None,
                "status": "complex"
            })
            ringkasan_items.append(f"{sp.latex(val)} (bukan bilangan real)")
        else:
            y_flt = float(sp.N(val))
            daftar_nilai.append({
                "y_expr": val,
                "y_latex": sp.latex(val),
                "y_float": y_flt,
                "status": "real"
            })
            ringkasan_items.append(sp.latex(val))

    return {
        "x_expr": a_expr,
        "x_latex": sp.latex(a_expr),
        "x_float": a_float,
        "daftar_nilai": daftar_nilai,
        "ringkasan_teks": " atau ".join(ringkasan_items) if ringkasan_items else "Tidak memiliki penyelesaian real"
    }

def hitung_komposisi(f_str: str, g_str: str, jenis: str, h_str: str = None) -> dict:
    """Menghitung fungsi komposisi 2 fungsi maupun 3 fungsi beserta bentuk LaTeX-nya."""
    f_expr = parse_fungsi(f_str)
    g_expr = parse_fungsi(g_str)
    h_expr = parse_fungsi(h_str) if h_str is not None else None

    peta_fungsi = {"f": f_expr, "g": g_expr}
    if h_expr is not None:
        peta_fungsi["h"] = h_expr

    # Ekstrak urutan huruf fungsi dari notasi seperti '(f ∘ g ∘ h)(x)' -> ['f', 'g', 'h']
    bagian_kiri = jenis.split("(x)")[0]
    urutan = [huruf.strip() for huruf in bagian_kiri.strip("() ").split("∘")]

    if len(urutan) == 2:
        luar, dalam = urutan[0], urutan[1]
        expr_luar = peta_fungsi[luar]
        expr_dalam = peta_fungsi[dalam]
        hasil = sp.simplify(expr_luar.subs(x, expr_dalam))
        notasi = f"{luar}({dalam}(x)) = {luar}\\left({sp.latex(expr_dalam)}\\right)"
        tahap_antara = None

    elif len(urutan) == 3:
        f1, f2, f3 = urutan[0], urutan[1], urutan[2]
        expr_1, expr_2, expr_3 = peta_fungsi[f1], peta_fungsi[f2], peta_fungsi[f3]

        # Tahap 1: Komposisi dua fungsi bagian dalam (f2 ∘ f3)(x) = f2(f3(x))
        komp_dalam = sp.simplify(expr_2.subs(x, expr_3))
        tahap_antara = (
            f"({f2} \\circ {f3})(x) = {f2}({f3}(x)) = "
            f"{f2}\\left({sp.latex(expr_3)}\\right) = {sp.latex(komp_dalam)}"
        )

        # Tahap 2: Substitusi hasil komposisi dalam ke fungsi terluar f1
        hasil = sp.simplify(expr_1.subs(x, komp_dalam))
        notasi = (
            f"{f1}({f2}({f3}(x))) = "
            f"{f1}\\left({f2}\\left({sp.latex(expr_3)}\\right)\\right) = "
            f"{f1}\\left({sp.latex(komp_dalam)}\\right)"
        )
    else:
        raise ValueError("Format komposisi fungsi tidak dikenali.")

    return {
        "f_latex": sp.latex(f_expr),
        "g_latex": sp.latex(g_expr),
        "h_latex": sp.latex(h_expr) if h_expr is not None else None,
        "tahap_antara_latex": tahap_antara,
        "notasi_latex": notasi,
        "hasil_expr": hasil,
        "hasil_latex": sp.latex(hasil)
    }

def hitung_invers(f_str: str) -> dict:
    """Mencari fungsi invers f^-1(x) dengan menyelesaikan persamaan y = f(x)."""
    f_expr = parse_fungsi(f_str)
    persamaan = sp.Eq(y, f_expr)
    solusi_x = sp.solve(persamaan, x)

    if not solusi_x:
        raise ValueError("Fungsi ini tidak memiliki bentuk invers aljabar eksplisit.")

    daftar_invers = [sp.simplify(sol.subs(y, x)) for sol in solusi_x]
    daftar_latex = [sp.latex(inv) for inv in daftar_invers]

    return {
        "f_latex": sp.latex(f_expr),
        "invers_expr": daftar_invers,
        "invers_latex": daftar_latex,
        "multi_cabang": len(daftar_invers) > 1
    }

def _terapkan_satu_transformasi(expr_implisit, jenis: str, params: dict):
    """Menerapkan substitusi koordinat invers pada persamaan implisit E(x, y) = 0."""
    if jenis == "Translasi":
        h = sp.nsimplify(params["h"])
        k = sp.nsimplify(params["k"])
        x_inv = x - h
        y_inv = y - k

    elif jenis == "Refleksi":
        sumbu = params["sumbu"]
        c = sp.nsimplify(params.get("nilai_garis", 0))
        if sumbu == "Sumbu-x (y = 0)":
            x_inv, y_inv = x, -y
        elif sumbu == "Sumbu-y (x = 0)":
            x_inv, y_inv = -x, y
        elif sumbu == "Garis y = x":
            x_inv, y_inv = y, x
        elif sumbu == "Garis y = -x":
            x_inv, y_inv = -y, -x
        elif sumbu == "Garis x = h":
            x_inv, y_inv = 2 * c - x, y
        elif sumbu == "Garis y = k":
            x_inv, y_inv = x, 2 * c - y
        else:
            raise ValueError("Jenis refleksi tidak dikenali.")

    elif jenis == "Dilatasi":
        kx = sp.nsimplify(params["kx"])
        ky = sp.nsimplify(params["ky"])
        a = sp.nsimplify(params.get("pusat_x", 0))
        b = sp.nsimplify(params.get("pusat_y", 0))
        if kx == 0 or ky == 0:
            raise ValueError("Faktor skala dilatasi tidak boleh bernilai 0.")
        x_inv = a + (x - a) / kx
        y_inv = b + (y - b) / ky

    elif jenis == "Rotasi":
        sudut = sp.nsimplify(params["sudut"])
        a = sp.nsimplify(params.get("pusat_x", 0))
        b = sp.nsimplify(params.get("pusat_y", 0))
        theta = sudut * sp.pi / 180
        x_inv = a + (x - a) * sp.cos(theta) + (y - b) * sp.sin(theta)
        y_inv = b - (x - a) * sp.sin(theta) + (y - b) * sp.cos(theta)

    else:
        raise ValueError("Jenis transformasi tidak dikenali.")

    hasil_implisit = expr_implisit.subs({x: x_inv, y: y_inv}, simultaneous=True)
    return sp.simplify(hasil_implisit)

def _format_hasil_persamaan(expr_implisit) -> dict:
    """Mengekstrak bentuk eksplisit y = g(x) jika memungkinkan, atau bentuk implisit."""
    solusi_y = []
    try:
        solusi_y = [sp.simplify(s) for s in sp.solve(expr_implisit, y)]
    except Exception:
        solusi_y = []

    return {
        "implisit_expr": expr_implisit,
        "implisit_latex": f"{sp.latex(expr_implisit)} = 0",
        "eksplisit_expr": solusi_y,
        "eksplisit_latex": [sp.latex(s) for s in solusi_y]
    }

def hitung_transformasi_tunggal(f_str: str, jenis: str, params: dict) -> dict:
    """Menghitung satu transformasi fungsi dari y = f(x)."""
    f_expr = parse_fungsi(f_str)
    persamaan_awal = y - f_expr
    persamaan_akhir = _terapkan_satu_transformasi(persamaan_awal, jenis, params)

    hasil = _format_hasil_persamaan(persamaan_akhir)
    hasil["f_latex"] = sp.latex(f_expr)
    return hasil

def hitung_kombinasi_transformasi(f_str: str, daftar_tahap: list) -> dict:
    """Menghitung rangkaian transformasi berurutan dan menyimpan persamaan tiap tahap."""
    f_expr = parse_fungsi(f_str)
    persamaan_saat_ini = y - f_expr
    riwayat_tahap = []

    for idx, tahap in enumerate(daftar_tahap, start=1):
        persamaan_saat_ini = _terapkan_satu_transformasi(
            persamaan_saat_ini, tahap["jenis"], tahap["params"]
        )
        info_tahap = _format_hasil_persamaan(persamaan_saat_ini)
        info_tahap["urutan"] = idx
        info_tahap["deskripsi"] = tahap["deskripsi"]
        riwayat_tahap.append(info_tahap)

    return {
        "f_latex": sp.latex(f_expr),
        "tahapan": riwayat_tahap,
        "akhir": riwayat_tahap[-1]
    }