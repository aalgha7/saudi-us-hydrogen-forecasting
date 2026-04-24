"""
monte_carlo.py — Probabilistic simulation of the hydrogen model.

Runs a Monte Carlo simulation over key uncertain parameters to produce
a distribution of LCOH and Profit outcomes.
"""

import numpy as np
import pandas as pd
from src.economics import (
    compute_wacc,
    compute_crf,
    compute_total_capex,
    compute_annualized_capex,
    compute_annual_opex,
    compute_annual_electricity_cost,
    compute_lcoh,
    compute_total_annual_cost,
    compute_revenue,
    compute_profit,
    compute_profit_margin
)

def run_monte_carlo(country_assumptions, shared_assumptions, n_iterations: int = 10000, seed: int = 42) -> pd.DataFrame:
    """
    Run a Monte Carlo simulation using vector operations.
    
    Parameters
    ----------
    country_assumptions : SaudiAssumptions or USAssumptions
    shared_assumptions  : SharedAssumptions
    n_iterations        : number of Monte Carlo draws
    seed                : random seed for reproducibility
    
    Returns
    -------
    pd.DataFrame containing the simulated results for each iteration.
    """
    np.random.seed(seed)
    ca = country_assumptions
    sa = shared_assumptions
    
    # Base deterministic values
    base_elec = ca.electricity_cost_per_kwh
    base_capex = ca.electrolyzer_capex_per_kw
    base_price = sa.hydrogen_sale_price_per_kg
    
    # 1. Define distributions
    # Electricity cost: Triangular around base +/- 50%
    elec_samples = np.random.triangular(base_elec * 0.5, base_elec, base_elec * 1.5, size=n_iterations)
    
    # CAPEX: Uniform sweep for future technology cost (e.g. 600 to base+200)
    # Using 600 as optimistic floor for learning rate, and base+200 as pessimistic
    lower_capex = min(600, base_capex * 0.8)
    upper_capex = base_capex * 1.2
    capex_samples = np.random.uniform(lower_capex, upper_capex, size=n_iterations)
    
    # Demand factor: Triangular covering low usage (0.3), expected (0.7), and full (1.0)
    demand_samples = np.random.triangular(0.3, 0.7, 1.0, size=n_iterations)
    
    # Sale price: Normal distribution
    price_samples = np.random.normal(base_price, 0.5, size=n_iterations)
    
    # 2. Re-calculate metrics using vectorised economics functions
    wacc = compute_wacc(ca.debt_share, ca.equity_share, ca.cost_of_debt, ca.cost_of_equity)
    crf = compute_crf(wacc, sa.plant_lifetime_years)
    
    total_capex = compute_total_capex(capex_samples, ca.plant_capacity_kw)
    annualized_capex = compute_annualized_capex(total_capex, crf)
    annual_opex = compute_annual_opex(total_capex, sa.o_and_m_fraction_of_capex)
    
    annual_elec_cost = compute_annual_electricity_cost(
        elec_samples, sa.electricity_kwh_per_kg_h2, ca.annual_hydrogen_output_kg
    )
    
    lcoh = compute_lcoh(annualized_capex, annual_opex, annual_elec_cost, ca.annual_hydrogen_output_kg)
    
    total_annual_cost = compute_total_annual_cost(annualized_capex, annual_opex, annual_elec_cost)
    
    revenue = compute_revenue(
        price_samples, ca.annual_hydrogen_output_kg, demand_samples, ca.subsidy_per_kg
    )
    
    profit = compute_profit(revenue, total_annual_cost)
    margin = compute_profit_margin(profit, revenue)
    
    # 3. Store results
    results = pd.DataFrame({
        "Electricity Cost ($/kWh)": elec_samples,
        "CAPEX ($/kW)": capex_samples,
        "Demand Factor": demand_samples,
        "Sale Price ($/kg)": price_samples,
        "LCOH ($/kg)": lcoh,
        "Revenue ($)": revenue,
        "Profit ($)": profit,
        "Margin (%)": margin * 100
    })
    
    return results
