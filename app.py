"""
app.py
------
Financial Advisor AI – Aplicación principal Streamlit.

Para ejecutar:
    streamlit run app.py

Requiere:
    pip install streamlit pandas numpy matplotlib plotly anthropic openpyxl
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from financial_engine import PortfolioInput, calculate_allocation, horizonte_to_years
from simulator import run_full_simulation
from exporter import export_to_excel


# ──────────────────────────────────────────────
# Configuración de la página
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Financial Advisor AI",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# CSS personalizado (estética bancaria premium)
# ──────────────────────────────────────────────
st.markdown("""
<style>
    /* Fuentes premium */
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Fondo general */
    .stApp {
        background: linear-gradient(135deg, #0f1923 0%, #1a2535 50%, #0f1923 100%);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D1B2A 0%, #1B2B3B 100%);
        border-right: 1px solid #2E4057;
    }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] .stMarkdown {
        color: #CBD5E0 !important;
    }

    /* Cards / contenedores */
    .metric-card {
        background: linear-gradient(135deg, #1a2535, #1f3045);
        border: 1px solid #2E4057;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin-bottom: 10px;
    }
    .metric-card h3 { color: #F0B429; font-family: 'DM Serif Display'; margin: 0; font-size: 1.8rem; }
    .metric-card p  { color: #8FA3B1; margin: 5px 0 0 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1px; }

    /* Título principal */
    .main-title {
        font-family: 'DM Serif Display', serif;
        color: #F0B429;
        font-size: 2.5rem;
        text-align: center;
        margin-bottom: 0.2rem;
        text-shadow: 0 2px 20px rgba(240,180,41,0.3);
    }
    .main-subtitle {
        color: #8FA3B1;
        text-align: center;
        font-size: 1rem;
        margin-bottom: 2rem;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #1a2535;
        border-radius: 10px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #8FA3B1;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: #F0B429 !important;
        color: #0D1B2A !important;
        border-radius: 8px;
    }

    /* Botón principal */
    .stButton button {
        background: linear-gradient(135deg, #F0B429, #D4941F);
        color: #0D1B2A;
        font-weight: 700;
        border: none;
        border-radius: 8px;
        padding: 12px 30px;
        font-size: 1rem;
        width: 100%;
        letter-spacing: 1px;
        text-transform: uppercase;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(240,180,41,0.3);
    }
    .stButton button:hover {
        box-shadow: 0 6px 25px rgba(240,180,41,0.5);
        transform: translateY(-1px);
    }

    /* DataFrames */
    [data-testid="stDataFrame"] {
        border: 1px solid #2E4057;
        border-radius: 8px;
    }

    /* Badges de perfil */
    .badge-conservador { background: #1B4332; color: #52B788; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }
    .badge-moderado    { background: #1E3A5F; color: #63B3ED; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }
    .badge-agresivo    { background: #4A1942; color: #F687B3; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }

    /* Divisor dorado */
    .gold-divider { border: none; border-top: 1px solid #F0B429; opacity: 0.3; margin: 20px 0; }

    /* Análisis IA */
    .ai-analysis {
        background: linear-gradient(135deg, #0D1B2A, #1a2535);
        border: 1px solid #2E4057;
        border-left: 4px solid #F0B429;
        border-radius: 8px;
        padding: 24px;
        color: #CBD5E0;
        line-height: 1.8;
        font-size: 0.95rem;
    }
    .ai-analysis h3 { color: #F0B429; font-family: 'DM Serif Display'; }
    .ai-analysis h4 { color: #63B3ED; }
    .ai-analysis strong { color: #F0B429; }

    /* Warning / info */
    .disclaimer {
        background: #1a2535;
        border: 1px solid #2E4057;
        border-radius: 8px;
        padding: 12px 16px;
        color: #8FA3B1;
        font-size: 0.8rem;
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# HELPERS: gráficos Plotly
# ──────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(15,25,35,0)",
    plot_bgcolor="rgba(15,25,35,0)",
    font_color="#CBD5E0",
    font_family="DM Sans",
    title_font_color="#F0B429",
    legend=dict(
        bgcolor="rgba(26,37,53,0.8)",
        bordercolor="#2E4057",
        borderwidth=1,
    ),
    margin=dict(l=40, r=20, t=50, b=40),
)

PALETTE = ["#F0B429", "#63B3ED", "#52B788", "#F687B3", "#FC8181", "#B794F4"]


def plot_donut(allocation):
    """Gráfico de dona para distribución del portfolio."""
    df = allocation.df
    fig = go.Figure(go.Pie(
        labels=df["Ticker"],
        values=df["Peso (%)"],
        hole=0.55,
        marker=dict(colors=PALETTE[:len(df)], line=dict(color="#0f1923", width=2)),
        textinfo="label+percent",
        textfont=dict(size=13),
        hovertemplate="<b>%{label}</b><br>Peso: %{value}%<br>Clase: %{customdata}<extra></extra>",
        customdata=df["Clase"].tolist(),
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT,
        title="Composición del Portfolio",
        annotations=[dict(
            text=f"<b>{allocation.input_data.perfil.upper()}</b>",
            x=0.5, y=0.5, font_size=16, font_color="#F0B429",
            showarrow=False
        )],
        height=380,
    )
    return fig


def plot_evolution(simulation):
    """Gráfico de evolución del portfolio con banda de confianza MC."""
    mc = simulation.mc_percentiles
    years = mc["Año"].tolist()
    base = simulation.annual_values

    fig = go.Figure()

    # Banda de confianza (P10–P90)
    fig.add_trace(go.Scatter(
        x=years + years[::-1],
        y=mc["P90 (Optimista)"].tolist() + mc["P10 (Pesimista)"].tolist()[::-1],
        fill="toself",
        fillcolor="rgba(240,180,41,0.08)",
        line=dict(color="rgba(240,180,41,0)"),
        name="Rango P10–P90",
        hoverinfo="skip",
    ))

    # Percentil 25-75
    fig.add_trace(go.Scatter(
        x=years + years[::-1],
        y=mc["P75"].tolist() + mc["P25"].tolist()[::-1],
        fill="toself",
        fillcolor="rgba(240,180,41,0.15)",
        line=dict(color="rgba(240,180,41,0)"),
        name="Rango P25–P75",
        hoverinfo="skip",
    ))

    # Línea base determinista
    fig.add_trace(go.Scatter(
        x=years, y=base,
        mode="lines+markers",
        line=dict(color="#F0B429", width=3),
        marker=dict(size=7, color="#F0B429"),
        name="Proyección Base",
        hovertemplate="<b>Año %{x}</b><br>USD %{y:,.0f}<extra></extra>",
    ))

    # Mediana MC
    fig.add_trace(go.Scatter(
        x=years, y=mc["P50 (Base)"].tolist(),
        mode="lines",
        line=dict(color="#63B3ED", width=2, dash="dash"),
        name="Mediana MC (P50)",
        hovertemplate="<b>Año %{x}</b><br>USD %{y:,.0f}<extra></extra>",
    ))

    fig.update_layout(
        **PLOTLY_LAYOUT,
        title="Proyección del Portfolio con Simulación Monte Carlo",
        xaxis=dict(title="Año", gridcolor="#2E4057", tickmode="linear"),
        yaxis=dict(title="Valor (USD)", gridcolor="#2E4057",
                   tickformat="$,.0f"),
        height=420,
    )
    return fig


def plot_stacked_area(simulation, allocation):
    """Gráfico de área apilada por activo."""
    df = simulation.annual_breakdown
    tickers = [c for c in df.columns if c not in ["Año", "Total Portfolio"]]

    fig = go.Figure()
    for i, ticker in enumerate(tickers):
        fig.add_trace(go.Scatter(
            x=df["Año"], y=df[ticker],
            mode="lines",
            stackgroup="one",
            name=ticker,
            line=dict(width=0.5, color=PALETTE[i % len(PALETTE)]),
            fillcolor=PALETTE[i % len(PALETTE)].replace("#", "rgba(") + ",0.7)",
            hovertemplate=f"<b>{ticker}</b><br>Año %{{x}}: USD %{{y:,.0f}}<extra></extra>",
        ))

    fig.update_layout(
        **PLOTLY_LAYOUT,
        title="Evolución por Activo (Área Apilada)",
        xaxis=dict(title="Año", gridcolor="#2E4057"),
        yaxis=dict(title="Valor (USD)", gridcolor="#2E4057", tickformat="$,.0f"),
        height=380,
    )
    return fig


def plot_monte_carlo_histogram(simulation, years: int):
    """Histograma de distribución de valores finales MC."""
    mc_final = simulation.mc_percentiles.iloc[-1]
    # Reconstruir distribución aproximada con interpolación log-normal
    p10, p50, p90 = mc_final["P10 (Pesimista)"], mc_final["P50 (Base)"], mc_final["P90 (Optimista)"]

    mu = np.log(p50)
    sigma = (np.log(p90) - np.log(p10)) / (2 * 1.28)
    samples = np.random.lognormal(mu, sigma, 2000)

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=samples,
        nbinsx=50,
        marker_color="#F0B429",
        opacity=0.75,
        name="Distribución",
        hovertemplate="USD %{x:,.0f}<br>Frecuencia: %{y}<extra></extra>",
    ))
    fig.add_vline(x=p50, line_dash="dash", line_color="#63B3ED",
                  annotation_text=f"P50: ${p50:,.0f}", annotation_font_color="#63B3ED")
    fig.add_vline(x=p10, line_dash="dot", line_color="#FC8181",
                  annotation_text=f"P10: ${p10:,.0f}", annotation_font_color="#FC8181")
    fig.add_vline(x=p90, line_dash="dot", line_color="#52B788",
                  annotation_text=f"P90: ${p90:,.0f}", annotation_font_color="#52B788")

    fig.update_layout(
        **PLOTLY_LAYOUT,
        title=f"Distribución de Valores Finales (Año {years})",
        xaxis=dict(title="Valor Final (USD)", tickformat="$,.0f"),
        yaxis=dict(title="Frecuencia"),
        height=350,
        bargap=0.05,
    )
    return fig


# ──────────────────────────────────────────────
# SIDEBAR: inputs del usuario
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; margin-bottom:20px;">
        <div style="font-size:2.5rem">🏦</div>
        <div style="font-family:'DM Serif Display'; color:#F0B429; font-size:1.2rem;">Financial Advisor</div>
        <div style="color:#8FA3B1; font-size:0.75rem; letter-spacing:2px;">POWERED BY AI</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 💼 Datos del Inversor")

    capital = st.number_input(
        "Capital Inicial (USD)",
        min_value=1_000.0,
        max_value=10_000_000.0,
        value=50_000.0,
        step=5_000.0,
        format="%.2f",
        help="Monto total disponible para invertir",
    )

    perfil = st.selectbox(
        "Perfil de Riesgo",
        options=["conservador", "moderado", "agresivo"],
        format_func=lambda x: {
            "conservador": "🟢 Conservador",
            "moderado":    "🟡 Moderado",
            "agresivo":    "🔴 Agresivo",
        }[x],
        help="Define tu tolerancia al riesgo",
    )

    horizonte = st.selectbox(
        "Horizonte de Inversión",
        options=["corto", "medio", "largo"],
        index=1,
        format_func=lambda x: {
            "corto": "⏱️ Corto plazo (3 años)",
            "medio": "📅 Medio plazo (5 años)",
            "largo": "🗓️ Largo plazo (10 años)",
        }[x],
    )

    objetivo = st.selectbox(
        "Objetivo Financiero",
        options=["crecimiento", "ingresos", "preservacion"],
        format_func=lambda x: {
            "crecimiento":  "📈 Crecimiento de capital",
            "ingresos":     "💵 Generación de ingresos",
            "preservacion": "🛡️ Preservación de capital",
        }[x],
    )

    st.markdown("<hr class='gold-divider'>", unsafe_allow_html=True)

    # Opción de análisis con IA
    use_ai = st.toggle(
        "🤖 Análisis con IA (Claude)",
        value=False,
        help="Genera un análisis profesional usando la API de Claude. Requiere ANTHROPIC_API_KEY.",
    )

    if use_ai:
        api_key = st.text_input(
            "API Key de Anthropic",
            type="password",
            placeholder="sk-ant-...",
            help="Obtén tu key en console.anthropic.com",
        )
    else:
        api_key = None

    st.markdown("<hr class='gold-divider'>", unsafe_allow_html=True)

    analyze_btn = st.button("⚡ ANALIZAR PORTFOLIO", use_container_width=True)

    st.markdown("""
    <div class='disclaimer'>
    ⚠️ <strong>Disclaimer:</strong> Este sistema es solo para fines educativos. 
    No constituye asesoramiento financiero profesional. 
    Consulte a un asesor certificado antes de invertir.
    </div>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
# HEADER PRINCIPAL
# ──────────────────────────────────────────────
st.markdown("<div class='main-title'>🏦 Financial Advisor AI</div>", unsafe_allow_html=True)
st.markdown("<div class='main-subtitle'>Sistema Profesional de Gestión de Portfolio</div>", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# ESTADO DE SESIÓN
# ──────────────────────────────────────────────
if "allocation" not in st.session_state:
    st.session_state.allocation  = None
    st.session_state.simulation  = None
    st.session_state.analysis    = None


# ──────────────────────────────────────────────
# LÓGICA PRINCIPAL
# ──────────────────────────────────────────────
if analyze_btn:
    user_input = PortfolioInput(
        capital=capital,
        perfil=perfil,
        horizonte=horizonte,
        objetivo=objetivo,
    )

    with st.spinner("🔄 Calculando asignación óptima..."):
        allocation = calculate_allocation(user_input)

    with st.spinner("📊 Ejecutando simulación Monte Carlo (1,000 escenarios)..."):
        simulation = run_full_simulation(allocation)

    # Análisis de IA
    if use_ai and api_key:
        import os
        os.environ["ANTHROPIC_API_KEY"] = api_key
        try:
            with st.spinner("🤖 Generando análisis con IA..."):
                from ai_analyst import generate_analysis
                analysis = generate_analysis(allocation, simulation)
        except Exception as e:
            st.warning(f"⚠️ Error en API de Anthropic: {e}. Usando análisis template.")
            from ai_analyst import generate_analysis_fallback
            analysis = generate_analysis_fallback(allocation, simulation)
    else:
        from ai_analyst import generate_analysis_fallback
        analysis = generate_analysis_fallback(allocation, simulation)

    st.session_state.allocation = allocation
    st.session_state.simulation = simulation
    st.session_state.analysis   = analysis
    st.success("✅ Análisis completado con éxito")


# ──────────────────────────────────────────────
# RESULTADOS
# ──────────────────────────────────────────────
if st.session_state.allocation is not None:
    allocation = st.session_state.allocation
    simulation = st.session_state.simulation
    analysis   = st.session_state.analysis
    inp        = allocation.input_data
    years      = horizonte_to_years(inp.horizonte)

    # ── KPIs ──────────────────────────────────────────────────────────────
    st.markdown("---")
    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        st.markdown(f"""<div class='metric-card'>
            <h3>USD {inp.capital:,.0f}</h3>
            <p>Capital Inicial</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='metric-card'>
            <h3>USD {simulation.final_value:,.0f}</h3>
            <p>Valor Final ({years}a)</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class='metric-card'>
            <h3>{simulation.total_return_pct:.1f}%</h3>
            <p>Retorno Total</p></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class='metric-card'>
            <h3>{allocation.exp_return*100:.2f}%</h3>
            <p>Retorno Anual Est.</p></div>""", unsafe_allow_html=True)
    with c5:
        st.markdown(f"""<div class='metric-card'>
            <h3>{allocation.exp_volatility*100:.1f}%</h3>
            <p>Volatilidad Est.</p></div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── TABS ──────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Portfolio",
        "📉 Simulación",
        "🎲 Monte Carlo",
        "🤖 Análisis IA",
        "📥 Exportar",
    ])

    # ── TAB 1: PORTFOLIO ──────────────────────────────────────────────────
    with tab1:
        col_left, col_right = st.columns([1.2, 1])

        with col_left:
            st.markdown("#### 📋 Asignación de Activos")
            # Formatear DataFrame para display
            display_df = allocation.df.copy()
            display_df["Monto (USD)"] = display_df["Monto (USD)"].apply(lambda x: f"${x:,.2f}")
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
            )

            # Resumen por clase de activo
            st.markdown("#### 🗂️ Exposición por Clase de Activo")
            class_summary = allocation.df.groupby("Clase")["Peso (%)"].sum().reset_index()
            class_summary.columns = ["Clase de Activo", "Peso Total (%)"]
            class_summary = class_summary.sort_values("Peso Total (%)", ascending=False)
            st.dataframe(class_summary, use_container_width=True, hide_index=True)

        with col_right:
            st.plotly_chart(plot_donut(allocation), use_container_width=True)

    # ── TAB 2: SIMULACIÓN ─────────────────────────────────────────────────
    with tab2:
        st.plotly_chart(plot_evolution(simulation), use_container_width=True)

        col_a, col_b = st.columns(2)
        with col_a:
            st.plotly_chart(plot_stacked_area(simulation, allocation), use_container_width=True)
        with col_b:
            st.markdown("#### 📅 Evolución Anual Detallada")
            bd = simulation.annual_breakdown.copy()
            # Formatear montos
            for col in bd.columns[1:]:
                bd[col] = bd[col].apply(lambda x: f"${x:,.0f}")
            st.dataframe(bd, use_container_width=True, hide_index=True)

    # ── TAB 3: MONTE CARLO ────────────────────────────────────────────────
    with tab3:
        st.markdown("""
        > La simulación Monte Carlo genera **1,000 trayectorias** posibles del portfolio,
        > usando retornos distribuidos normalmente. Los percentiles muestran el rango de
        > resultados esperados con diferentes niveles de confianza.
        """)

        col_mc1, col_mc2 = st.columns([1.2, 1])

        with col_mc1:
            st.plotly_chart(plot_monte_carlo_histogram(simulation, years), use_container_width=True)

        with col_mc2:
            st.markdown("#### 📊 Percentiles por Año")
            mc_display = simulation.mc_percentiles.copy()
            for col in mc_display.columns[1:]:
                mc_display[col] = mc_display[col].apply(lambda x: f"${x:,.0f}")
            st.dataframe(mc_display, use_container_width=True, hide_index=True)

        # Métricas MC del año final
        mc_final = simulation.mc_percentiles.iloc[-1]
        st.markdown(f"#### 🎯 Escenarios al Año {years}")
        cols = st.columns(5)
        labels = ["P10 (Pesimista)", "P25", "P50 (Base)", "P75", "P90 (Optimista)"]
        emojis = ["🔴", "🟠", "🟡", "🟢", "💚"]
        for i, (lbl, emo) in enumerate(zip(labels, emojis)):
            val = mc_final[lbl]
            roi = ((val - inp.capital) / inp.capital) * 100
            cols[i].markdown(f"""<div class='metric-card'>
                <h3>{emo}<br>${val:,.0f}</h3>
                <p>{lbl}<br>{roi:+.0f}%</p>
            </div>""", unsafe_allow_html=True)

    # ── TAB 4: ANÁLISIS IA ────────────────────────────────────────────────
    with tab4:
        st.markdown("#### 🤖 Análisis Financiero Profesional")
        st.markdown(f"""<div class='ai-analysis'>{analysis.replace(chr(10), '<br>')}</div>""",
                    unsafe_allow_html=True)

    # ── TAB 5: EXPORTAR ───────────────────────────────────────────────────
    with tab5:
        st.markdown("#### 📥 Exportar Resultados")
        st.markdown("Descarga el informe completo en formato Excel con todas las hojas:")

        col_ex1, col_ex2 = st.columns(2)

        with col_ex1:
            try:
                excel_bytes = export_to_excel(allocation, simulation, analysis)
                st.download_button(
                    label="📊 Descargar Reporte Excel (.xlsx)",
                    data=excel_bytes,
                    file_name=f"portfolio_{inp.perfil}_{inp.capital:.0f}usd.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            except ImportError:
                st.error("⚠️ openpyxl no instalado. Ejecuta: pip install openpyxl")

        with col_ex2:
            # CSV del portfolio
            csv = allocation.df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📋 Descargar Portfolio CSV",
                data=csv,
                file_name=f"portfolio_{inp.perfil}.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.markdown("---")
        st.markdown("#### 📋 Contenido del Reporte Excel")
        excel_contents = {
            "📊 Resumen": "Datos del cliente, métricas clave del portfolio",
            "📈 Portfolio": "Asignación detallada + gráfico de barras",
            "📉 Simulación": "Proyección anual + gráfico de línea",
            "🎲 Monte Carlo": "Percentiles por año (P10, P25, P50, P75, P90)",
            "🔍 Desglose Activos": "Valor de cada activo año a año",
            "🤖 Análisis IA": "Informe completo de análisis financiero",
        }
        for sheet, desc in excel_contents.items():
            st.markdown(f"- **{sheet}**: {desc}")


else:
    # ── PANTALLA DE BIENVENIDA ────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; padding: 60px 20px;">
        <div style="font-size:4rem; margin-bottom:20px;">📊</div>
        <h2 style="color:#F0B429; font-family:'DM Serif Display';">Configura tu Portfolio</h2>
        <p style="color:#8FA3B1; font-size:1.1rem; max-width:600px; margin:0 auto;">
            Ingresa tus datos en el panel izquierdo y presiona <strong style="color:#F0B429">ANALIZAR PORTFOLIO</strong>
            para obtener tu análisis personalizado con proyecciones y recomendaciones profesionales.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    cols = st.columns(4)
    features = [
        ("🎯", "Asset Allocation", "Asignación optimizada según tu perfil de riesgo"),
        ("📉", "Simulación Monte Carlo", "1,000 escenarios para proyectar tu portfolio"),
        ("🤖", "Análisis con IA", "Informe profesional generado por Claude"),
        ("📥", "Exportación Excel", "Reporte completo con 6 hojas de análisis"),
    ]
    for col, (icon, title, desc) in zip(cols, features):
        col.markdown(f"""
        <div class='metric-card' style="padding:24px; text-align:center;">
            <div style="font-size:2rem; margin-bottom:10px;">{icon}</div>
            <h4 style="color:#F0B429; margin:0 0 8px 0; font-family:'DM Serif Display';">{title}</h4>
            <p style="color:#8FA3B1; font-size:0.85rem; margin:0;">{desc}</p>
        </div>
        """, unsafe_allow_html=True)
