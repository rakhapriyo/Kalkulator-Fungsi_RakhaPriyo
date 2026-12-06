import numpy as np
import sympy as sp
import plotly.graph_objects as go

x, y = sp.symbols('x y')

def _evaluasi_eksplisit(expr, x_vals: np.ndarray) -> np.ndarray:
    """Mengevaluasi ekspresi y = f(x) secara aman untuk array NumPy."""
    f_num = sp.lambdify(x, expr, modules=["numpy"])
    with np.errstate(divide='ignore', invalid='ignore'):
        y_vals = f_num(x_vals)
        if np.ndim(y_vals) == 0:
            y_vals = np.full_like(x_vals, float(y_vals), dtype=float)
        else:
            y_vals = np.array(y_vals, dtype=float)
        y_vals[np.abs(y_vals) > 50] = np.nan
    return y_vals

def buat_grafik_fungsi(
    f_expr,
    hasil_eksplisit: list = None,
    hasil_implisit=None,
    g_expr=None,
    h_expr=None,
    label_awal: str = "Fungsi Awal f(x)",
    label_hasil: str = "Hasil Operasi",
    garis_referensi: dict = None,
    titik_pusat: tuple = None,
    titik_evaluasi: list = None,
    rentang: int = 10
) -> go.Figure:
    """Membuat grafik interaktif Plotly untuk fungsi awal, hasil, dan elemen bantu."""
    fig = go.Figure()
    x_vals = np.linspace(-rentang, rentang, 600)

    # 1. Plot Fungsi Awal f(x)
    y_awal = _evaluasi_eksplisit(f_expr, x_vals)
    fig.add_trace(go.Scatter(
        x=x_vals, y=y_awal,
        mode="lines",
        name=label_awal,
        line=dict(color="#2563EB", width=2.5, dash="dash")
    ))

    # 2. Plot Fungsi Kedua g(x) jika ada
    if g_expr is not None:
        y_g = _evaluasi_eksplisit(g_expr, x_vals)
        fig.add_trace(go.Scatter(
            x=x_vals, y=y_g,
            mode="lines",
            name="Fungsi g(x)",
            line=dict(color="#10B981", width=2, dash="dot")
        ))

    # 3. Plot Fungsi Ketiga h(x) jika ada (untuk Komposisi 3 Fungsi)
    if h_expr is not None:
        y_h = _evaluasi_eksplisit(h_expr, x_vals)
        fig.add_trace(go.Scatter(
            x=x_vals, y=y_h,
            mode="lines",
            name="Fungsi h(x)",
            line=dict(color="#8B5CF6", width=2, dash="dashdot")
        ))

    # 4. Plot Hasil Operasi
    if hasil_eksplisit and len(hasil_eksplisit) > 0:
        for idx, expr_h in enumerate(hasil_eksplisit, start=1):
            nama_kurva = label_hasil if len(hasil_eksplisit) == 1 else f"{label_hasil} (Cabang {idx})"
            y_hasil = _evaluasi_eksplisit(expr_h, x_vals)
            fig.add_trace(go.Scatter(
                x=x_vals, y=y_hasil,
                mode="lines",
                name=nama_kurva,
                line=dict(color="#DC2626", width=3)
            ))
    elif hasil_implisit is not None:
        grid = np.linspace(-rentang, rentang, 300)
        X, Y = np.meshgrid(grid, grid)
        f_imp = sp.lambdify((x, y), hasil_implisit, modules=["numpy"])
        with np.errstate(divide='ignore', invalid='ignore'):
            Z = f_imp(X, Y)
            if np.ndim(Z) == 0:
                Z = np.full_like(X, float(Z), dtype=float)
            else:
                Z = np.array(Z, dtype=float)

        fig.add_trace(go.Contour(
            x=grid, y=grid, z=Z,
            contours=dict(start=0, end=0, size=1, coloring="none"),
            line=dict(color="#DC2626", width=3),
            showscale=False,
            name=label_hasil,
            showlegend=True
        ))

    # 5. Garis Referensi / Cermin
    if garis_referensi:
        tipe = garis_referensi.get("tipe")
        nilai = garis_referensi.get("nilai", 0)
        nama_garis = garis_referensi.get("nama", "Garis Cermin")
        if tipe == "y=x":
            fig.add_trace(go.Scatter(
                x=x_vals, y=x_vals, mode="lines", name=nama_garis,
                line=dict(color="#6B7280", width=1.5, dash="dot")
            ))
        elif tipe == "y=-x":
            fig.add_trace(go.Scatter(
                x=x_vals, y=-x_vals, mode="lines", name=nama_garis,
                line=dict(color="#6B7280", width=1.5, dash="dot")
            ))
        elif tipe == "x=c":
            fig.add_trace(go.Scatter(
                x=[nilai, nilai], y=[-rentang, rentang], mode="lines", name=nama_garis,
                line=dict(color="#6B7280", width=1.5, dash="dot")
            ))
        elif tipe == "y=c":
            fig.add_trace(go.Scatter(
                x=[-rentang, rentang], y=[nilai, nilai], mode="lines", name=nama_garis,
                line=dict(color="#6B7280", width=1.5, dash="dot")
            ))

    # 6. Titik Pusat Rotasi atau Dilatasi
    if titik_pusat is not None:
        px, py = titik_pusat
        fig.add_trace(go.Scatter(
            x=[px], y=[py],
            mode="markers+text",
            name=f"Titik Pusat ({px:g}, {py:g})",
            text=[f"P({px:g}, {py:g})"],
            textposition="top right",
            marker=dict(color="#D97706", size=10, symbol="x")
        ))

    # 7. Titik Koordinat Hasil Evaluasi Nilai x = a
    if titik_evaluasi:
        for idx, (ex, ey, elabel) in enumerate(titik_evaluasi, start=1):
            fig.add_trace(go.Scatter(
                x=[ex], y=[ey],
                mode="markers+text",
                name=f"Titik Evaluasi {elabel}" if len(titik_evaluasi) == 1 else f"Titik Evaluasi {idx} {elabel}",
                text=[elabel],
                textposition="top center",
                marker=dict(color="#111827", size=11, symbol="diamond", line=dict(color="#F59E0B", width=2))
            ))

    fig.update_layout(
        title="Visualisasi Grafik Interaktif",
        xaxis=dict(
            title="Sumbu X", range=[-rentang, rentang],
            zeroline=True, zerolinewidth=2, zerolinecolor="#374151",
            gridcolor="#E5E7EB"
        ),
        yaxis=dict(
            title="Sumbu Y", range=[-rentang, rentang],
            zeroline=True, zerolinewidth=2, zerolinecolor="#374151",
            gridcolor="#E5E7EB",
            scaleanchor="x", scaleratio=1
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=520,
        margin=dict(l=20, r=20, t=60, b=20),
        template="plotly_white"
    )
    return fig