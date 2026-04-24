"""
economics.py — Core techno-economic calculation functions.

This module provides reusable, well-documented functions organized into
three groups:

  1. FINANCIAL CALCULATIONS  — WACC, CRF
  2. PRODUCTION COST         — CAPEX, OPEX, electricity cost, LCOH
  3. REVENUE & PROFIT        — revenue, profit, margin

All functions use simple, transparent formulas. Each function operates
on explicit scalar inputs (no hidden globals). This makes them easy to
test, debug, and use in scenario sweeps.

Conventions:
  - All monetary values in USD
  - All energy in kWh
  - All hydrogen mass in kg
  - Time horizon in years
"""


# ======================================================================
# 1. FINANCIAL CALCULATIONS
# ======================================================================

def compute_wacc(debt_share: float,
                 equity_share: float,
                 cost_of_debt: float,
                 cost_of_equity: float) -> float:
    """Weighted Average Cost of Capital (WACC).

    WACC = (debt_share × cost_of_debt) + (equity_share × cost_of_equity)

    Parameters
    ----------
    debt_share     : fraction of capital financed by debt     (e.g., 0.60)
    equity_share   : fraction of capital financed by equity   (e.g., 0.40)
    cost_of_debt   : annual interest rate on debt             (e.g., 0.05)
    cost_of_equity : required return on equity                (e.g., 0.10)

    Returns
    -------
    float : WACC as a decimal (e.g., 0.07)

    Notes
    -----
    - This is a simplified pre-tax WACC (no tax shield on debt).
    - debt_share + equity_share should equal 1.0.
    """
    return (debt_share * cost_of_debt) + (equity_share * cost_of_equity)


def compute_crf(wacc: float, lifetime_years: int) -> float:
    """Capital Recovery Factor (CRF).

    Converts a lump-sum CAPEX into an equivalent annual payment,
    given a discount rate (WACC) and project lifetime.

    CRF = WACC × (1 + WACC)^n / [(1 + WACC)^n − 1]

    Parameters
    ----------
    wacc           : weighted average cost of capital (decimal)
    lifetime_years : project economic lifetime (years)

    Returns
    -------
    float : CRF (dimensionless, typically 0.05–0.15)

    Example
    -------
    >>> compute_crf(0.07, 20)
    0.09439...  # ~9.4% of total CAPEX paid annually
    """
    numerator = wacc * (1 + wacc) ** lifetime_years
    denominator = (1 + wacc) ** lifetime_years - 1
    return numerator / denominator


# ======================================================================
# 2. PRODUCTION COST CALCULATIONS
# ======================================================================

def compute_total_capex(electrolyzer_capex_per_kw: float,
                        plant_capacity_kw: float) -> float:
    """Total capital expenditure for the electrolyzer plant.

    Total CAPEX ($) = electrolyzer_capex_per_kw × plant_capacity_kw

    Parameters
    ----------
    electrolyzer_capex_per_kw : installed cost per kW of electrolyzer ($/kW)
    plant_capacity_kw         : total electrolyzer nameplate capacity (kW)

    Returns
    -------
    float : total CAPEX in USD

    Notes
    -----
    This covers electrolyzer equipment and installation only.
    It does NOT include renewable generation assets, storage,
    ammonia synthesis, or balance-of-plant infrastructure.
    For NEOM, the full $8.5B includes all of those.
    """
    return electrolyzer_capex_per_kw * plant_capacity_kw


def compute_annualized_capex(total_capex: float, crf: float) -> float:
    """Annualized capital cost — annual payment equivalent of total CAPEX.

    Annualized CAPEX ($/year) = Total CAPEX × CRF

    Parameters
    ----------
    total_capex : total capital expenditure ($)
    crf         : capital recovery factor (from compute_crf)

    Returns
    -------
    float : annualized CAPEX in $/year
    """
    return total_capex * crf


def compute_annual_opex(total_capex: float,
                        o_and_m_fraction: float) -> float:
    """Annual operating & maintenance cost.

    Annual O&M ($/year) = Total CAPEX × O&M fraction

    Parameters
    ----------
    total_capex      : total capital expenditure ($)
    o_and_m_fraction : O&M as a fraction of CAPEX (e.g., 0.03 = 3%)

    Returns
    -------
    float : annual O&M cost in $/year
    """
    return total_capex * o_and_m_fraction


def compute_annual_electricity_cost(electricity_cost_per_kwh: float,
                                    electricity_kwh_per_kg_h2: float,
                                    annual_hydrogen_output_kg: float) -> float:
    """Annual electricity cost for hydrogen production.

    Annual Electricity Cost ($) = $/kWh × kWh/kg × kg/year

    Parameters
    ----------
    electricity_cost_per_kwh   : price of renewable electricity ($/kWh)
    electricity_kwh_per_kg_h2  : energy consumption per kg H₂ (kWh/kg)
    annual_hydrogen_output_kg  : annual hydrogen production (kg/year)

    Returns
    -------
    float : annual electricity cost in $/year
    """
    return electricity_cost_per_kwh * electricity_kwh_per_kg_h2 * annual_hydrogen_output_kg


def compute_annual_export_cost(export_cost_per_kg: float,
                               annual_hydrogen_output_kg: float,
                               demand_factor: float = 1.0) -> float:
    """Annual export/logistics cost."""
    return export_cost_per_kg * annual_hydrogen_output_kg * demand_factor


def compute_lcoh(annualized_capex: float,
                 annual_opex: float,
                 annual_electricity_cost: float,
                 annual_hydrogen_output_kg: float) -> float:
    """Levelized Cost of Hydrogen (LCOH).

    LCOH ($/kg) = (Annualized CAPEX + Annual O&M + Annual Electricity Cost)
                  ÷ Annual H₂ Output (kg)

    This is the minimum selling price needed to cover all costs
    over the project lifetime, analogous to LCOE in power generation.

    Parameters
    ----------
    annualized_capex          : annual capital cost ($/year)
    annual_opex               : annual O&M cost ($/year)
    annual_electricity_cost   : annual electricity cost ($/year)
    annual_hydrogen_output_kg : annual H₂ production (kg/year)

    Returns
    -------
    float : LCOH in $/kg
    """
    total_annual_cost = annualized_capex + annual_opex + annual_electricity_cost
    return total_annual_cost / annual_hydrogen_output_kg


# ======================================================================
# 3. REVENUE & PROFIT CALCULATIONS
# ======================================================================

def compute_revenue(hydrogen_sale_price_per_kg: float,
                    annual_hydrogen_output_kg: float,
                    demand_factor: float,
                    subsidy_per_kg: float = 0.0) -> float:
    """Annual revenue from hydrogen sales.

    Revenue ($) = (sale_price + subsidy) × annual_output × demand_factor

    Parameters
    ----------
    hydrogen_sale_price_per_kg : offtake price ($/kg)
    annual_hydrogen_output_kg  : rated annual production (kg/year)
    demand_factor              : fraction of output actually sold (0.0–1.0)
    subsidy_per_kg             : production subsidy per kg ($/kg), e.g. IRA 45V

    Returns
    -------
    float : annual revenue in $/year

    Notes
    -----
    The subsidy is added to the sale price because IRA 45V is a
    production tax credit — the producer receives it per kg produced,
    effectively raising the realized price.
    """
    effective_price = hydrogen_sale_price_per_kg + subsidy_per_kg
    return effective_price * annual_hydrogen_output_kg * demand_factor


def compute_total_annual_cost(annualized_capex: float,
                              annual_opex: float,
                              annual_electricity_cost: float,
                              annual_export_cost: float = 0.0) -> float:
    """Total annual cost (CAPEX + OPEX + electricity + export).

    Parameters
    ----------
    annualized_capex        : annual capital cost ($/year)
    annual_opex             : annual O&M cost ($/year)
    annual_electricity_cost : annual electricity cost ($/year)
    annual_export_cost      : annual export cost ($/year)

    Returns
    -------
    float : total annual cost in $/year
    """
    return annualized_capex + annual_opex + annual_electricity_cost + annual_export_cost


def compute_profit(revenue: float, total_annual_cost: float) -> float:
    """Simple annual profit (before tax).

    Profit ($) = Revenue − Total Annual Cost

    Parameters
    ----------
    revenue           : annual revenue ($/year)
    total_annual_cost : total annual cost ($/year)

    Returns
    -------
    float : annual profit in $/year (negative = loss)
    """
    return revenue - total_annual_cost


def compute_profit_margin(profit: float, revenue: float) -> float:
    """Profit margin as a fraction of revenue.

    Margin = Profit / Revenue

    Parameters
    ----------
    profit  : annual profit ($/year)
    revenue : annual revenue ($/year)

    Returns
    -------
    float : profit margin (decimal). Returns 0.0 if revenue is zero.
    """
    if hasattr(revenue, "__len__"):
        import numpy as np
        return np.where(revenue == 0.0, 0.0, profit / revenue)
    if revenue == 0.0:
        return 0.0
    return profit / revenue


# ======================================================================
# 4. CONVENIENCE: RUN A FULL BASELINE CASE
# ======================================================================

def run_case(country_assumptions, shared_assumptions) -> dict:
    """Run the full economic calculation for one country case.

    Takes a country-specific assumptions dataclass (SaudiAssumptions or
    USAssumptions) and a SharedAssumptions instance. Returns a dictionary
    with all intermediate and final results.

    Parameters
    ----------
    country_assumptions : SaudiAssumptions or USAssumptions dataclass instance
    shared_assumptions  : SharedAssumptions dataclass instance

    Returns
    -------
    dict : results including WACC, CRF, LCOH, costs, revenue, profit
    """
    ca = country_assumptions
    sa = shared_assumptions

    # --- Step 1: Financing ---
    wacc = compute_wacc(ca.debt_share, ca.equity_share,
                        ca.cost_of_debt, ca.cost_of_equity)

    crf = compute_crf(wacc, sa.plant_lifetime_years)

    # --- Step 2: Capital costs ---
    total_capex = compute_total_capex(ca.electrolyzer_capex_per_kw,
                                      ca.plant_capacity_kw)

    annualized_capex = compute_annualized_capex(total_capex, crf)

    # --- Step 3: Operating costs ---
    annual_opex = compute_annual_opex(total_capex,
                                      sa.o_and_m_fraction_of_capex)

    annual_elec_cost = compute_annual_electricity_cost(
        ca.electricity_cost_per_kwh,
        sa.electricity_kwh_per_kg_h2,
        ca.annual_hydrogen_output_kg
    )

    # --- Step 4: LCOH ---
    lcoh = compute_lcoh(annualized_capex, annual_opex,
                        annual_elec_cost, ca.annual_hydrogen_output_kg)

    annual_export_cost = compute_annual_export_cost(
        ca.export_cost_per_kg, ca.annual_hydrogen_output_kg, demand_factor=1.0
    )

    # --- Step 5: Revenue & profit (at full demand) ---
    total_annual_cost = compute_total_annual_cost(
        annualized_capex, annual_opex, annual_elec_cost, annual_export_cost
    )

    revenue = compute_revenue(
        sa.hydrogen_sale_price_per_kg,
        ca.annual_hydrogen_output_kg,
        demand_factor=1.0,
        subsidy_per_kg=ca.subsidy_per_kg
    )

    profit = compute_profit(revenue, total_annual_cost)
    margin = compute_profit_margin(profit, revenue)

    return {
        "wacc":                   wacc,
        "crf":                    crf,
        "total_capex_usd":        total_capex,
        "annualized_capex_usd":   annualized_capex,
        "annual_opex_usd":        annual_opex,
        "annual_elec_cost_usd":   annual_elec_cost,
        "annual_export_cost_usd": annual_export_cost,
        "total_annual_cost_usd":  total_annual_cost,
        "raw_lcoh_per_kg":        lcoh,
        "delivered_lcoh_per_kg":  lcoh + ca.export_cost_per_kg,
        "lcoh_per_kg":            (lcoh + ca.export_cost_per_kg) - ca.subsidy_per_kg,
        "annual_h2_output_kg":    ca.annual_hydrogen_output_kg,
        "revenue_usd":            revenue,
        "profit_usd":             profit,
        "profit_margin":          margin,
        "subsidy_per_kg":         ca.subsidy_per_kg,
    }
