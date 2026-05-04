"""
financial_engine.py
--------------------
Módulo central de lógica financiera.
Responsabilidades:
  - Definir perfiles de riesgo y asignaciones de activos
  - Calcular montos a invertir por activo
  - Retornar DataFrames listos para visualización
"""

import pandas as pd
from dataclasses import dataclass, field
from typing import Dict


# ──────────────────────────────────────────────
# Constantes: rendimientos anuales supuestos
# ──────────────────────────────────────────────
EXPECTED_RETURNS: Dict[str, float] = {
    "SPY":  0.08,   # Acciones EEUU (S&P 500)
    "QQQ":  0.10,   # Acciones tech (Nasdaq 100)
    "TLT":  0.04,   # Bonos del Tesoro largo plazo
    "BTC":  0.15,   # Bitcoin / Crypto
    "EEM":  0.07,   # Mercados emergentes (alternativos)
    "CASH": 0.01,   # Efectivo / Money Market
}

# Volatilidad anual estimada por activo (desv. estándar)
VOLATILITY: Dict[str, float] = {
    "SPY":  0.15,
    "QQQ":  0.20,
    "TLT":  0.12,
    "BTC":  0.75,
    "EEM":  0.22,
    "CASH": 0.00,
}

# Descripción legible de cada activo
ASSET_DESCRIPTIONS: Dict[str, str] = {
    "SPY":  "SPDR S&P 500 ETF – Acciones EEUU diversificadas",
    "QQQ":  "Invesco Nasdaq 100 ETF – Tecnología y crecimiento",
    "TLT":  "iShares 20+ Year Treasury Bond ETF – Bonos soberanos",
    "BTC":  "Bitcoin – Activo digital de alta volatilidad",
    "EEM":  "iShares MSCI Emerging Markets ETF – Alternativos",
    "CASH": "Efectivo / Money Market – Liquidez inmediata",
}


# ──────────────────────────────────────────────
# Definición de perfiles de riesgo
# ──────────────────────────────────────────────
# Cada perfil es un dict { ticker: fracción (0-1) }
RISK_PROFILES: Dict[str, Dict[str, float]] = {
    "conservador": {
        "TLT":  0.70,
        "SPY":  0.20,
        "CASH": 0.10,
    },
    "moderado": {
        "SPY":  0.30,
        "QQQ":  0.20,
        "TLT":  0.30,
        "EEM":  0.20,
    },
    "agresivo": {
        "SPY":  0.50,
        "QQQ":  0.30,
        "BTC":  0.10,
        "CASH": 0.10,
    },
}

# Etiqueta de clase de activo por ticker
ASSET_CLASS: Dict[str, str] = {
    "SPY":  "Acciones",
    "QQQ":  "Acciones",
    "TLT":  "Bonos",
    "BTC":  "Crypto",
    "EEM":  "Alternativos",
    "CASH": "Cash",
}


@dataclass
class PortfolioInput:
    """Datos de entrada del usuario."""
    capital:    float
    perfil:     str   # conservador | moderado | agresivo
    horizonte:  str   # corto | medio | largo
    objetivo:   str   # crecimiento | ingresos | preservacion


@dataclass
class AllocationResult:
    """Resultado del cálculo de asignación."""
    input_data:  PortfolioInput
    df:          pd.DataFrame          # DataFrame con desglose
    weights:     Dict[str, float]      # Peso por ticker
    amounts:     Dict[str, float]      # Monto en USD por ticker
    exp_return:  float                 # Retorno esperado ponderado
    exp_volatility: float              # Volatilidad ponderada


def calculate_allocation(user_input: PortfolioInput) -> AllocationResult:
    """
    Calcula la asignación óptima de activos según el perfil del usuario.

    Args:
        user_input: Instancia de PortfolioInput con los datos del usuario.

    Returns:
        AllocationResult con el DataFrame y métricas del portfolio.
    """
    perfil = user_input.perfil.lower()
    if perfil not in RISK_PROFILES:
        raise ValueError(f"Perfil '{perfil}' inválido. Opciones: {list(RISK_PROFILES.keys())}")

    weights = RISK_PROFILES[perfil]
    capital = user_input.capital

    # Calcular montos
    amounts = {ticker: capital * w for ticker, w in weights.items()}

    # Retorno esperado ponderado del portfolio
    exp_return = sum(weights[t] * EXPECTED_RETURNS[t] for t in weights)

    # Volatilidad ponderada (aproximación simplificada, sin correlaciones)
    exp_vol = sum(weights[t] * VOLATILITY[t] for t in weights)

    # Construir DataFrame
    rows = []
    for ticker, weight in weights.items():
        rows.append({
            "Ticker":         ticker,
            "Descripción":    ASSET_DESCRIPTIONS[ticker],
            "Clase":          ASSET_CLASS[ticker],
            "Peso (%)":       round(weight * 100, 2),
            "Monto (USD)":    round(amounts[ticker], 2),
            "Retorno Anual":  f"{EXPECTED_RETURNS[ticker]*100:.1f}%",
            "Volatilidad":    f"{VOLATILITY[ticker]*100:.1f}%",
        })

    df = pd.DataFrame(rows).sort_values("Peso (%)", ascending=False).reset_index(drop=True)

    return AllocationResult(
        input_data=user_input,
        df=df,
        weights=weights,
        amounts=amounts,
        exp_return=exp_return,
        exp_volatility=exp_vol,
    )


def horizonte_to_years(horizonte: str) -> int:
    """Convierte el horizonte textual a años numéricos."""
    mapping = {"corto": 3, "medio": 5, "largo": 10}
    return mapping.get(horizonte.lower(), 5)
