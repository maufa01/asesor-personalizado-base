# 🏦 Financial Advisor AI

Sistema profesional de asesoramiento financiero con IA, construido con Python y Streamlit.

---

## 🚀 Instalación y Ejecución

### 1. Requisitos previos
- Python 3.10 o superior
- pip actualizado

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación

```bash
streamlit run app.py
```

La app se abrirá automáticamente en `http://localhost:8501`

---

## 📁 Estructura del Proyecto

```
financial_advisor/
│
├── app.py                # 🖥️  Interfaz Streamlit (punto de entrada)
├── financial_engine.py   # 💹  Lógica de asset allocation
├── simulator.py          # 📈  Simulación determinista + Monte Carlo
├── ai_analyst.py         # 🤖  Motor de análisis con IA (Anthropic)
├── exporter.py           # 📥  Exportación a Excel
├── requirements.txt      # 📦  Dependencias
└── README.md             # 📖  Esta guía
```

---

## 🔧 Funcionalidades

### 1. Input del Usuario
- Capital inicial (USD)
- Perfil de riesgo: Conservador | Moderado | Agresivo
- Horizonte: Corto (3a) | Medio (5a) | Largo (10a)
- Objetivo: Crecimiento | Ingresos | Preservación

### 2. Asset Allocation

| Perfil       | Composición                              |
|--------------|------------------------------------------|
| Conservador  | 70% TLT · 20% SPY · 10% Cash            |
| Moderado     | 30% SPY · 20% QQQ · 30% TLT · 20% EEM  |
| Agresivo     | 50% SPY · 30% QQQ · 10% BTC · 10% Cash |

### 3. Simulación
- **Proyección determinista**: Crece cada activo a su tasa anual supuesta
- **Monte Carlo**: 1,000 trayectorias con retornos aleatorios normales
- **Percentiles**: P10 (pesimista), P50 (base), P90 (optimista)

### 4. Análisis con IA (Opcional)
Requiere API Key de Anthropic (`ANTHROPIC_API_KEY`).
Genera un informe de 5 secciones como un banco de inversión:
1. Resumen Ejecutivo
2. Justificación Estratégica
3. Análisis de Riesgos
4. Proyección y Expectativas
5. Recomendaciones Operativas

### 5. Exportación Excel
6 hojas con formato profesional:
- 📊 Resumen ejecutivo
- 📈 Portfolio con gráfico
- 📉 Simulación con gráfico de línea
- 🎲 Monte Carlo por percentiles
- 🔍 Desglose por activo
- 🤖 Análisis completo de IA

---

## 🔑 Configuración de API Key (para análisis IA)

### Opción A: Variable de entorno (recomendado)
```bash
# Linux/Mac
export ANTHROPIC_API_KEY="sk-ant-..."

# Windows PowerShell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

### Opción B: Ingresarla directamente en la UI
Activa el toggle "🤖 Análisis con IA" en el sidebar e ingresa la key.

---

## 📊 Activos y Retornos Supuestos

| Ticker | Descripción                  | Retorno Anual | Volatilidad |
|--------|------------------------------|---------------|-------------|
| SPY    | S&P 500 ETF                  | 8%            | 15%         |
| QQQ    | Nasdaq 100 ETF               | 10%           | 20%         |
| TLT    | Treasury Bonds 20+ años      | 4%            | 12%         |
| BTC    | Bitcoin                      | 15%           | 75%         |
| EEM    | Emerging Markets ETF         | 7%            | 22%         |
| CASH   | Efectivo / Money Market      | 1%            | 0%          |

---

## 🛣️ Roadmap (Mejoras Futuras)

- [ ] **Optimización Markowitz**: Frontera eficiente de Markowitz
- [ ] **Datos reales**: Integración con Yahoo Finance / Alpha Vantage API
- [ ] **Backtesting**: Validación histórica de la estrategia
- [ ] **Rebalanceo automático**: Simulación con rebalanceo periódico
- [ ] **Multi-moneda**: Soporte para ARS, EUR, etc.
- [ ] **Autenticación**: Guardar portfolios por usuario

---

## ⚠️ Disclaimer

Este sistema es **exclusivamente para fines educativos y de investigación**.
No constituye asesoramiento financiero, de inversión, legal o impositivo.
Los retornos pasados no garantizan resultados futuros.
Consulte a un asesor financiero certificado (CFA/CFP) antes de invertir.

---

*Desarrollado con Python · Streamlit · Plotly · Anthropic Claude*
