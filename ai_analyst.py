"""
ai_analyst.py
-------------
Motor de IA para generación de análisis financiero profesional.

Usa la API de Anthropic (Claude) para generar un informe detallado
en lenguaje natural, similar a un reporte de banco de inversión.

Requiere: pip install anthropic
"""

import anthropic
from financial_engine import AllocationResult, ASSET_CLASS
from simulator import SimulationResult


def _build_prompt(allocation: AllocationResult, simulation: SimulationResult) -> str:
    """
    Construye el prompt detallado para el modelo de IA.
    Incluye todos los datos del portfolio para que el análisis sea preciso.
    """
    inp = allocation.input_data
    years = simulation.years[-1]
    capital = inp.capital
    final = simulation.final_value
    ret_pct = simulation.total_return_pct
    exp_ret = allocation.exp_return * 100
    exp_vol = allocation.exp_volatility * 100

    # Construir descripción de posiciones
    positions = []
    for _, row in allocation.df.iterrows():
        positions.append(
            f"  - {row['Ticker']} ({row['Clase']}): {row['Peso (%)']:.1f}% "
            f"→ USD {row['Monto (USD)']:,.2f} | Retorno esperado: {row['Retorno Anual']} | "
            f"Volatilidad: {row['Volatilidad']}"
        )
    positions_text = "\n".join(positions)

    # Percentiles Monte Carlo del año final
    mc_last = simulation.mc_percentiles.iloc[-1]

    prompt = f"""Eres un analista financiero senior de un banco de inversión de primer nivel (Goldman Sachs, JP Morgan nivel).
Tu tarea es redactar un INFORME DE ANÁLISIS DE PORTFOLIO completo, profesional y detallado en español.

=== DATOS DEL CLIENTE ===
Capital inicial:        USD {capital:,.2f}
Perfil de riesgo:       {inp.perfil.capitalize()}
Horizonte de inversión: {inp.horizonte.capitalize()} plazo ({years} años)
Objetivo financiero:    {inp.objetivo.replace("_", " ").capitalize()}

=== ASIGNACIÓN DE ACTIVOS ===
{positions_text}

=== MÉTRICAS DEL PORTFOLIO ===
Retorno esperado anual ponderado: {exp_ret:.2f}%
Volatilidad estimada:             {exp_vol:.2f}%
Ratio Retorno/Riesgo:             {(exp_ret/exp_vol):.2f}x

=== PROYECCIÓN A {years} AÑOS ===
Valor proyectado (base):    USD {final:,.2f}
Retorno total acumulado:    {ret_pct:.1f}%
Escenario pesimista (P10):  USD {mc_last['P10 (Pesimista)']:,.2f}
Escenario base (P50):       USD {mc_last['P50 (Base)']:,.2f}
Escenario optimista (P90):  USD {mc_last['P90 (Optimista)']:,.2f}

=== INSTRUCCIONES PARA EL INFORME ===
Redacta un informe estructurado con las siguientes secciones:

1. **RESUMEN EJECUTIVO** (2-3 párrafos)
   - Síntesis del portfolio y su adecuación al perfil del cliente
   - Outlook general

2. **JUSTIFICACIÓN ESTRATÉGICA DE LA ASIGNACIÓN**
   - Por qué esta distribución es apropiada para el perfil {inp.perfil}
   - Lógica detrás de cada clase de activo seleccionada
   - Alineación con el objetivo de {inp.objetivo}

3. **ANÁLISIS DE RIESGOS**
   - Riesgos específicos de cada posición
   - Riesgo sistémico y de mercado
   - Factores macroeconómicos a monitorear
   - Escenarios adversos

4. **PROYECCIÓN Y EXPECTATIVAS**
   - Interpretación de los escenarios Monte Carlo
   - Hitos esperados en el horizonte {inp.horizonte} plazo
   - Condiciones que podrían mejorar o deteriorar el retorno

5. **RECOMENDACIONES OPERATIVAS**
   - Frecuencia de rebalanceo sugerida
   - Señales de alerta que deben disparar revisión del portfolio
   - Próximos pasos concretos para el cliente

El tono debe ser profesional, técnico pero comprensible, evitando jerga innecesaria.
Usa datos específicos del portfolio en tu análisis. Sé directo y concreto.
"""
    return prompt


def generate_analysis(allocation: AllocationResult, simulation: SimulationResult) -> str:
    """
    Llama a la API de Anthropic para generar el análisis financiero.

    Args:
        allocation: Resultado de asignación de activos.
        simulation: Resultado de la simulación del portfolio.

    Returns:
        String con el análisis financiero completo en markdown.
    """
    client = anthropic.Anthropic()
    prompt = _build_prompt(allocation, simulation)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text


def generate_analysis_fallback(allocation: AllocationResult, simulation: SimulationResult) -> str:
    """
    Versión de respaldo sin API: genera análisis template-based.
    Útil para testing sin API key.
    """
    inp = allocation.input_data
    years = simulation.years[-1]
    final = simulation.final_value
    ret_pct = simulation.total_return_pct
    exp_ret = allocation.exp_return * 100

    # Textos específicos por perfil
    perfil_texts = {
        "conservador": (
            "La estrategia conservadora prioriza la preservación del capital y la estabilidad. "
            "Con una asignación predominante en bonos del Tesoro (TLT), el portfolio ofrece "
            "protección ante la volatilidad del mercado y flujos de ingresos predecibles. "
            "Esta configuración es especialmente adecuada en contextos de incertidumbre macroeconómica."
        ),
        "moderado": (
            "La estrategia moderada equilibra el crecimiento del capital con la gestión del riesgo. "
            "La diversificación entre acciones, bonos y mercados emergentes permite capturar "
            "oportunidades de apreciación mientras se mitiga la volatilidad extrema. "
            "Este enfoque es óptimo para inversores con un horizonte de mediano plazo."
        ),
        "agresivo": (
            "La estrategia agresiva maximiza el potencial de retorno asumiendo mayor volatilidad. "
            "La concentración en activos de renta variable (SPY, QQQ) y la exposición a Bitcoin "
            "posicionan al portfolio para capturar ciclos alcistas de mercado. "
            "Requiere tolerancia a drawdowns temporales significativos."
        ),
    }

    perfil_key = inp.perfil.lower()
    perfil_text = perfil_texts.get(perfil_key, perfil_texts["moderado"])

    # Construir informe template
    tickers_list = ", ".join(allocation.weights.keys())

    analysis = f"""## 📋 INFORME DE ANÁLISIS DE PORTFOLIO

---

### 1. RESUMEN EJECUTIVO

El portfolio ha sido estructurado para un inversor con perfil **{inp.perfil.upper()}**, 
horizonte de inversión de **{inp.horizonte} plazo ({years} años)** y objetivo de 
**{inp.objetivo.replace("_", " ")}**. Con un capital inicial de **USD {inp.input_data.capital:,.2f}**, 
la proyección base estima un valor final de **USD {final:,.2f}**, representando un 
retorno acumulado del **{ret_pct:.1f}%** ({exp_ret:.2f}% anualizado).

{perfil_text}

---

### 2. JUSTIFICACIÓN ESTRATÉGICA

La asignación seleccionada ({tickers_list}) responde directamente al perfil {inp.perfil} 
del cliente. Cada posición fue elegida por su liquidez, transparencia de costos y 
track record comprobado:

- Los ETFs de acciones (SPY/QQQ) ofrecen exposición diversificada a economías líderes
- TLT provee estabilidad y actúa como cobertura ante recesiones
- La exposición a mercados emergentes (EEM) o crypto (BTC) amplía el universo de retornos

---

### 3. ANÁLISIS DE RIESGOS

**Riesgos identificados:**
- **Riesgo de mercado**: Correcciones en renta variable pueden impactar negativamente en el corto plazo
- **Riesgo de tasa de interés**: Subidas de tasas afectan el precio de los bonos (TLT)
- **Riesgo cambiario**: Todos los activos están denominados en USD
- **Riesgo de concentración**: El portfolio tiene exposición significativa a mercados estadounidenses
{"- **Riesgo cripto**: Bitcoin presenta volatilidad extrema (±75% anual)" if "BTC" in allocation.weights else ""}

---

### 4. PROYECCIÓN Y EXPECTATIVAS

Con una tasa de retorno ponderada del **{exp_ret:.2f}% anual**, el portfolio proyecta:

| Año | Valor Estimado |
|-----|----------------|
""" + "\n".join(
        f"| {yr}   | USD {val:,.0f} |"
        for yr, val in zip(simulation.years[1:], simulation.annual_values[1:])
    ) + f"""

Los escenarios Monte Carlo sugieren un rango de resultados amplio, lo que subraya 
la importancia de mantener la disciplina inversora durante períodos de volatilidad.

---

### 5. RECOMENDACIONES OPERATIVAS

1. **Rebalanceo**: Revisar la asignación cada 6-12 meses para mantener los pesos objetivo
2. **DCA**: Considerar inversiones periódicas adicionales para reducir el riesgo de timing
3. **Stop de revisión**: Si el portfolio cae más del 15% en 3 meses, reevaluar el perfil
4. **Horizonte**: Mantener el horizonte definido ({years} años) para maximizar el efecto del interés compuesto
5. **Costos**: Los ETFs seleccionados tienen expense ratios bajos (0.03%-0.20% anual)

---
*Análisis generado por Financial Advisor AI | Los retornos pasados no garantizan resultados futuros*
"""
    return analysis
