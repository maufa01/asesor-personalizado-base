"""
simulator.py
------------
Módulo de simulación de crecimiento del portfolio.

Implementa:
  1. Simulación determinista (proyección base con retornos supuestos)
  2. Simulación Monte Carlo (distribución de escenarios posibles)
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import List, Tuple

from financial_engine import AllocationResult, EXPECTED_RETURNS, VOLATILITY, horizonte_to_years


# ──────────────────────────────────────────────
# Resultados de simulación
# ──────────────────────────────────────────────
@dataclass
class SimulationResult:
    """Contiene la proyección determinista y los escenarios Monte Carlo."""
    years:           List[int]
    annual_values:   List[float]       # Proyección base año a año
    final_value:     float
    total_return_pct: float
    mc_percentiles:  pd.DataFrame      # Percentiles Monte Carlo por año
    annual_breakdown: pd.DataFrame     # Desglose por activo y año


def simulate_deterministic(allocation: AllocationResult, years: int) -> Tuple[List[int], List[float]]:
    """
    Proyección base: cada activo crece a su tasa anual supuesta.
    El portfolio total es la suma de todos los activos.

    Args:
        allocation: Resultado de asignación de activos.
        years:      Horizonte de simulación en años.

    Returns:
        Tuple (lista de años, lista de valores del portfolio).
    """
    year_list = list(range(0, years + 1))
    portfolio_values = []

    for yr in year_list:
        total = 0.0
        for ticker, amount in allocation.amounts.items():
            rate = EXPECTED_RETURNS[ticker]
            total += amount * ((1 + rate) ** yr)
        portfolio_values.append(round(total, 2))

    return year_list, portfolio_values


def simulate_annual_breakdown(allocation: AllocationResult, years: int) -> pd.DataFrame:
    """
    Tabla detallada: valor de cada activo por año.

    Returns:
        DataFrame con columnas = tickers y filas = años.
    """
    rows = []
    for yr in range(0, years + 1):
        row = {"Año": yr}
        for ticker, amount in allocation.amounts.items():
            rate = EXPECTED_RETURNS[ticker]
            row[ticker] = round(amount * ((1 + rate) ** yr), 2)
        row["Total Portfolio"] = round(
            sum(allocation.amounts[t] * ((1 + EXPECTED_RETURNS[t]) ** yr)
                for t in allocation.amounts), 2
        )
        rows.append(row)

    return pd.DataFrame(rows)


def simulate_monte_carlo(
    allocation: AllocationResult,
    years: int,
    n_simulations: int = 1000,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Simulación Monte Carlo: genera N trayectorias del portfolio usando
    retornos normalmente distribuidos con media=retorno esperado y
    std=volatilidad por activo.

    Args:
        allocation:    Resultado de asignación de activos.
        years:         Horizonte de simulación.
        n_simulations: Número de simulaciones.
        seed:          Semilla para reproducibilidad.

    Returns:
        DataFrame con percentiles P10, P25, P50, P75, P90 por año.
    """
    rng = np.random.default_rng(seed)
    tickers = list(allocation.amounts.keys())
    initial_amounts = np.array([allocation.amounts[t] for t in tickers])
    means = np.array([EXPECTED_RETURNS[t] for t in tickers])
    vols  = np.array([VOLATILITY[t]      for t in tickers])

    # Matriz de simulaciones: shape (n_simulations, years+1)
    all_portfolios = np.zeros((n_simulations, years + 1))
    all_portfolios[:, 0] = initial_amounts.sum()

    for sim in range(n_simulations):
        asset_values = initial_amounts.copy()
        for yr in range(1, years + 1):
            # Retorno aleatorio anual por activo (distribución log-normal)
            annual_returns = rng.normal(means, vols)
            asset_values = asset_values * (1 + annual_returns)
            asset_values = np.maximum(asset_values, 0)  # Sin valores negativos
            all_portfolios[sim, yr] = asset_values.sum()

    # Calcular percentiles
    percentile_data = []
    for yr in range(years + 1):
        col = all_portfolios[:, yr]
        percentile_data.append({
            "Año": yr,
            "P10 (Pesimista)":  round(np.percentile(col, 10), 2),
            "P25":              round(np.percentile(col, 25), 2),
            "P50 (Base)":       round(np.percentile(col, 50), 2),
            "P75":              round(np.percentile(col, 75), 2),
            "P90 (Optimista)":  round(np.percentile(col, 90), 2),
        })

    return pd.DataFrame(percentile_data)


def run_full_simulation(allocation: AllocationResult) -> SimulationResult:
    """
    Ejecuta todas las simulaciones y retorna un SimulationResult completo.

    Args:
        allocation: Resultado del cálculo de asignación de activos.

    Returns:
        SimulationResult con proyecciones deterministas y Monte Carlo.
    """
    years = horizonte_to_years(allocation.input_data.horizonte)

    year_list, values = simulate_deterministic(allocation, years)
    final_value = values[-1]
    total_return_pct = ((final_value - allocation.input_data.capital) /
                        allocation.input_data.capital) * 100

    mc_df = simulate_monte_carlo(allocation, years)
    breakdown_df = simulate_annual_breakdown(allocation, years)

    return SimulationResult(
        years=year_list,
        annual_values=values,
        final_value=final_value,
        total_return_pct=total_return_pct,
        mc_percentiles=mc_df,
        annual_breakdown=breakdown_df,
    )
