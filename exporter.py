"""
exporter.py
-----------
Módulo de exportación de resultados.

Genera archivos Excel (.xlsx) con:
  - Hoja 1: Asignación del portfolio
  - Hoja 2: Evolución anual por activo
  - Hoja 3: Simulación Monte Carlo
  - Hoja 4: Resumen ejecutivo
"""

import io
import pandas as pd
from datetime import datetime

try:
    from openpyxl import Workbook
    from openpyxl.styles import (
        PatternFill, Font, Alignment, Border, Side, GradientFill
    )
    from openpyxl.utils.dataframe import dataframe_to_rows
    from openpyxl.chart import BarChart, LineChart, Reference
    from openpyxl.chart.series import SeriesLabel
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

from financial_engine import AllocationResult
from simulator import SimulationResult


# ──────────────────────────────────────────────
# Colores para el Excel
# ──────────────────────────────────────────────
COLOR_HEADER     = "1C3553"   # Azul marino oscuro
COLOR_SUBHEADER  = "2E6DA4"   # Azul medio
COLOR_ACCENT     = "F0B429"   # Dorado
COLOR_ROW_ALT    = "EBF4FA"   # Azul muy claro (filas alternas)
COLOR_WHITE      = "FFFFFF"
COLOR_DARK_TEXT  = "1A1A2E"


def _style_header_cell(cell, text: str, bg_color: str = COLOR_HEADER):
    """Aplica estilo de encabezado a una celda."""
    cell.value = text
    cell.fill = PatternFill("solid", fgColor=bg_color)
    cell.font = Font(bold=True, color=COLOR_WHITE, size=11)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _thin_border():
    thin = Side(style="thin", color="CCCCCC")
    return Border(left=thin, right=thin, top=thin, bottom=thin)


def _write_df_to_sheet(ws, df: pd.DataFrame, start_row: int = 1, start_col: int = 1):
    """Escribe un DataFrame en una hoja con formato profesional."""
    border = _thin_border()

    # Encabezados
    for col_idx, col_name in enumerate(df.columns, start=start_col):
        cell = ws.cell(row=start_row, column=col_idx, value=col_name)
        _style_header_cell(cell, col_name)
        cell.border = border

    # Datos con filas alternas
    for row_idx, row in enumerate(df.itertuples(index=False), start=start_row + 1):
        bg = COLOR_ROW_ALT if (row_idx - start_row) % 2 == 0 else COLOR_WHITE
        for col_idx, value in enumerate(row, start=start_col):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill = PatternFill("solid", fgColor=bg)
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border
            cell.font = Font(color=COLOR_DARK_TEXT, size=10)

    # Auto-ajustar ancho de columnas
    for col_idx, col_name in enumerate(df.columns, start=start_col):
        col_letter = ws.cell(row=start_row, column=col_idx).column_letter
        max_len = max(len(str(col_name)), 12)
        for row_data in df[col_name]:
            max_len = max(max_len, len(str(row_data)) + 2)
        ws.column_dimensions[col_letter].width = min(max_len, 35)


def export_to_excel(
    allocation: AllocationResult,
    simulation: SimulationResult,
    analysis_text: str,
) -> bytes:
    """
    Genera un archivo Excel profesional con todos los resultados.

    Args:
        allocation:    Resultado de asignación de activos.
        simulation:    Resultado de la simulación.
        analysis_text: Texto del análisis de IA.

    Returns:
        Bytes del archivo Excel listo para descarga.
    """
    if not OPENPYXL_AVAILABLE:
        raise ImportError("openpyxl no está instalado. Ejecuta: pip install openpyxl")

    wb = Workbook()
    inp = allocation.input_data
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    # ── HOJA 1: PORTADA / RESUMEN ──────────────────────────────────────────
    ws_cover = wb.active
    ws_cover.title = "📊 Resumen"
    ws_cover.sheet_view.showGridLines = False
    ws_cover.column_dimensions["A"].width = 30
    ws_cover.column_dimensions["B"].width = 40

    # Título principal
    ws_cover.merge_cells("A1:B1")
    title_cell = ws_cover["A1"]
    title_cell.value = "🏦 INFORME DE PORTFOLIO – FINANCIAL ADVISOR AI"
    title_cell.fill = PatternFill("solid", fgColor=COLOR_HEADER)
    title_cell.font = Font(bold=True, color=COLOR_WHITE, size=16)
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws_cover.row_dimensions[1].height = 40

    # Subtítulo
    ws_cover.merge_cells("A2:B2")
    ws_cover["A2"].value = f"Generado el {timestamp}"
    ws_cover["A2"].font = Font(italic=True, color="666666", size=10)
    ws_cover["A2"].alignment = Alignment(horizontal="center")

    # Datos del cliente
    summary_data = [
        ("Capital Inicial", f"USD {inp.capital:,.2f}"),
        ("Perfil de Riesgo", inp.perfil.capitalize()),
        ("Horizonte de Inversión", f"{inp.horizonte.capitalize()} plazo"),
        ("Objetivo", inp.objetivo.replace("_", " ").capitalize()),
        ("", ""),
        ("Retorno Anual Esperado", f"{allocation.exp_return*100:.2f}%"),
        ("Volatilidad Estimada", f"{allocation.exp_volatility*100:.2f}%"),
        ("Valor Final Proyectado", f"USD {simulation.final_value:,.2f}"),
        ("Retorno Total Acumulado", f"{simulation.total_return_pct:.1f}%"),
    ]

    for row_idx, (label, value) in enumerate(summary_data, start=4):
        cell_label = ws_cover.cell(row=row_idx, column=1, value=label)
        cell_value = ws_cover.cell(row=row_idx, column=2, value=value)
        if label:
            cell_label.font = Font(bold=True, color=COLOR_DARK_TEXT)
            cell_value.font = Font(color=COLOR_DARK_TEXT)
            cell_label.fill = PatternFill("solid", fgColor=COLOR_ROW_ALT if row_idx % 2 == 0 else COLOR_WHITE)
            cell_value.fill = PatternFill("solid", fgColor=COLOR_ROW_ALT if row_idx % 2 == 0 else COLOR_WHITE)
        ws_cover.row_dimensions[row_idx].height = 20

    # ── HOJA 2: ASIGNACIÓN DE ACTIVOS ──────────────────────────────────────
    ws_alloc = wb.create_sheet("📈 Portfolio")
    ws_alloc.sheet_view.showGridLines = False

    ws_alloc.merge_cells("A1:G1")
    ws_alloc["A1"].value = "ASIGNACIÓN DE ACTIVOS"
    ws_alloc["A1"].fill = PatternFill("solid", fgColor=COLOR_SUBHEADER)
    ws_alloc["A1"].font = Font(bold=True, color=COLOR_WHITE, size=13)
    ws_alloc["A1"].alignment = Alignment(horizontal="center")
    ws_alloc.row_dimensions[1].height = 30

    _write_df_to_sheet(ws_alloc, allocation.df, start_row=3)

    # Gráfico de barras de asignación
    chart = BarChart()
    chart.type = "col"
    chart.title = "Distribución del Portfolio (%)"
    chart.y_axis.title = "Peso (%)"
    chart.style = 10
    n_rows = len(allocation.df) + 1

    data_ref = Reference(ws_alloc, min_col=4, min_row=3, max_row=3 + n_rows)
    cats_ref = Reference(ws_alloc, min_col=1, min_row=4, max_row=3 + n_rows)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.shape = 4
    ws_alloc.add_chart(chart, "A" + str(n_rows + 6))

    # ── HOJA 3: EVOLUCIÓN ANUAL ─────────────────────────────────────────────
    ws_sim = wb.create_sheet("📉 Simulación")
    ws_sim.sheet_view.showGridLines = False

    ws_sim.merge_cells("A1:B1")
    ws_sim["A1"].value = "PROYECCIÓN ANUAL DEL PORTFOLIO"
    ws_sim["A1"].fill = PatternFill("solid", fgColor=COLOR_SUBHEADER)
    ws_sim["A1"].font = Font(bold=True, color=COLOR_WHITE, size=13)
    ws_sim["A1"].alignment = Alignment(horizontal="center")
    ws_sim.row_dimensions[1].height = 30

    # Tabla simple de evolución
    simple_df = pd.DataFrame({
        "Año": simulation.years,
        "Valor Portfolio (USD)": [f"{v:,.2f}" for v in simulation.annual_values],
        "Crecimiento (%)": [
            "–" if i == 0 else f"{((v / simulation.annual_values[0]) - 1) * 100:.1f}%"
            for i, v in enumerate(simulation.annual_values)
        ]
    })
    _write_df_to_sheet(ws_sim, simple_df, start_row=3)

    # Gráfico de línea – evolución
    line_chart = LineChart()
    line_chart.title = "Evolución del Portfolio"
    line_chart.y_axis.title = "Valor (USD)"
    line_chart.x_axis.title = "Año"
    line_chart.style = 10

    sim_rows = len(simple_df) + 1
    data_r = Reference(ws_sim, min_col=2, min_row=3, max_row=3 + sim_rows)
    line_chart.add_data(data_r, titles_from_data=True)
    ws_sim.add_chart(line_chart, "D3")

    # ── HOJA 4: MONTE CARLO ─────────────────────────────────────────────────
    ws_mc = wb.create_sheet("🎲 Monte Carlo")
    ws_mc.sheet_view.showGridLines = False

    ws_mc.merge_cells("A1:F1")
    ws_mc["A1"].value = "SIMULACIÓN MONTE CARLO – ESCENARIOS (1,000 trayectorias)"
    ws_mc["A1"].fill = PatternFill("solid", fgColor=COLOR_SUBHEADER)
    ws_mc["A1"].font = Font(bold=True, color=COLOR_WHITE, size=13)
    ws_mc["A1"].alignment = Alignment(horizontal="center")
    ws_mc.row_dimensions[1].height = 30

    mc_display = simulation.mc_percentiles.copy()
    for col in mc_display.columns[1:]:
        mc_display[col] = mc_display[col].apply(lambda x: f"USD {x:,.0f}")
    _write_df_to_sheet(ws_mc, mc_display, start_row=3)

    # ── HOJA 5: DESGLOSE POR ACTIVO ─────────────────────────────────────────
    ws_break = wb.create_sheet("🔍 Desglose Activos")
    ws_break.sheet_view.showGridLines = False

    ws_break.merge_cells("A1:Z1")
    ws_break["A1"].value = "EVOLUCIÓN POR ACTIVO AÑO A AÑO"
    ws_break["A1"].fill = PatternFill("solid", fgColor=COLOR_SUBHEADER)
    ws_break["A1"].font = Font(bold=True, color=COLOR_WHITE, size=13)
    ws_break["A1"].alignment = Alignment(horizontal="center")
    ws_break.row_dimensions[1].height = 30

    breakdown_display = simulation.annual_breakdown.copy()
    for col in breakdown_display.columns[1:]:
        breakdown_display[col] = breakdown_display[col].apply(lambda x: f"USD {x:,.0f}")
    _write_df_to_sheet(ws_break, breakdown_display, start_row=3)

    # ── HOJA 6: ANÁLISIS DE IA ──────────────────────────────────────────────
    ws_ai = wb.create_sheet("🤖 Análisis IA")
    ws_ai.sheet_view.showGridLines = False
    ws_ai.column_dimensions["A"].width = 100

    ws_ai.merge_cells("A1:A2")
    ws_ai["A1"].value = "ANÁLISIS Y RECOMENDACIONES – FINANCIAL ADVISOR AI"
    ws_ai["A1"].fill = PatternFill("solid", fgColor=COLOR_HEADER)
    ws_ai["A1"].font = Font(bold=True, color=COLOR_WHITE, size=14)
    ws_ai["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws_ai.row_dimensions[1].height = 35

    # Limpiar markdown del texto para Excel
    clean_text = (analysis_text
                  .replace("**", "")
                  .replace("##", "")
                  .replace("#", "")
                  .replace("---", "─" * 50))

    for row_idx, line in enumerate(clean_text.split("\n"), start=4):
        cell = ws_ai.cell(row=row_idx, column=1, value=line.strip())
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.font = Font(size=10, color=COLOR_DARK_TEXT)
        if line.strip().startswith("1.") or line.strip().startswith("2.") or \
           line.strip().startswith("3.") or line.strip().startswith("4.") or \
           line.strip().startswith("5."):
            cell.font = Font(bold=True, size=11, color=COLOR_HEADER)
        ws_ai.row_dimensions[row_idx].height = 15

    # Guardar en buffer de bytes
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
