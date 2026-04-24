"""
assumptions.py — Default parameters for the green hydrogen techno-economic model.

All assumptions are organized as Python dataclasses so they are:
  - Clearly labeled and documented
  - Easy to override for scenario analysis
  - Printable as clean summaries

Data sources:
  - IEA Global Hydrogen Review 2025
  - IRENA Hydrogen Overview
  - ACWA Power / NEOM Green Hydrogen Project (NGHC)
  - U.S. IRA Section 45V (hydrogen production tax credit)

NOTE: This is a representative model. Values are transparent defaults,
not proprietary project economics. Edit any field to test sensitivities.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict


# ──────────────────────────────────────────────────────────────────────
# Shared assumptions (apply to both Saudi and U.S. cases)
# ──────────────────────────────────────────────────────────────────────

@dataclass
class SharedAssumptions:
    """Parameters that are identical across country cases."""

    plant_lifetime_years: int = 20
    """Project economic lifetime (years). Range: 20–25."""

    o_and_m_fraction_of_capex: float = 0.03
    """Annual O&M cost as a fraction of total CAPEX. Range: 0.02–0.05."""

    electricity_kwh_per_kg_h2: float = 50.0
    """Electricity consumed per kilogram of hydrogen produced (kWh/kg).
    This is the *actual* system-level consumption, not the theoretical minimum.
    Theoretical minimum ≈ 33.3 kWh/kg (LHV). At 70% efficiency → ~47.6 kWh/kg.
    We use 50 kWh/kg as a conservative round number."""

    hydrogen_sale_price_per_kg: float = 4.0
    """Assumed offtake / selling price for hydrogen ($/kg).
    Range for scenario analysis: 2.0–6.0 $/kg."""


# ──────────────────────────────────────────────────────────────────────
# Saudi Arabia case
# ──────────────────────────────────────────────────────────────────────

@dataclass
class SaudiAssumptions:
    """Baseline inputs for a NEOM-class green hydrogen project in Saudi Arabia.

    Key reference: ACWA Power NEOM Green Hydrogen Project
      - 2.2 GW electrolyzer capacity (thyssenkrupp)
      - 4 GW solar + wind + storage
      - 600 tonnes/day → ~219,000 tonnes/year of H₂
      - Total project cost: ~$8.5 billion (includes renewables + ammonia)
      - Joint venture: NEOM / Air Products / ACWA Power (33.3% each)
    """

    # --- Production ---
    electricity_cost_per_kwh: float = 0.02
    """Renewable electricity cost ($/kWh). Saudi solar PPAs among world's lowest.
    Range: 0.01–0.03 $/kWh."""

    electrolyzer_capex_per_kw: float = 900.0
    """Electrolyzer installed cost ($/kW).
    IEA 2025: $600–1,200 (China), $2,000–2,600 (non-China).
    $900 reflects bulk procurement at NEOM scale. Range: 600–1,500."""

    electrolyzer_efficiency: float = 0.70
    """System-level electrolyzer efficiency (LHV basis). Range: 0.65–0.75.
    Used for documentation; actual energy use is set by electricity_kwh_per_kg_h2."""

    plant_capacity_kw: float = 2_200_000.0
    """Electrolyzer nameplate capacity (kW) = 2.2 GW.
    Source: ACWA Power — NEOM uses thyssenkrupp 20 MW alkaline modules."""

    annual_hydrogen_output_kg: float = 219_000_000.0
    """Annual hydrogen production (kg/year).
    600 tonnes/day × 365 days = 219,000 tonnes = 219,000,000 kg."""

    # --- Financing ---
    debt_share: float = 0.60
    """Fraction of capital financed by debt. Range: 0.50–0.70."""

    equity_share: float = 0.40
    """Fraction of capital financed by equity. Range: 0.30–0.50."""

    cost_of_debt: float = 0.05
    """Annual cost of debt (interest rate). Range: 0.04–0.07."""

    cost_of_equity: float = 0.10
    """Required return on equity. Range: 0.08–0.12."""

    # --- Subsidy ---
    subsidy_per_kg: float = 0.0
    """Government production subsidy ($/kg). Saudi Arabia: none assumed."""

    # --- Logistics ---
    export_cost_per_kg: float = 0.75
    """Export and logistics cost per kg."""


# ──────────────────────────────────────────────────────────────────────
# United States case
# ──────────────────────────────────────────────────────────────────────

@dataclass
class USAssumptions:
    """Baseline inputs for a U.S. green hydrogen project with IRA support.

    Key reference: IRA Section 45V Clean Hydrogen Production Tax Credit
      - Up to $3.00/kg for lifecycle emissions < 0.45 kg CO₂e/kg H₂
      - Requires prevailing wage and apprenticeship compliance
      - Available for 10 years after facility placed in service
      - Construction must begin before January 1, 2033
    """

    # --- Production ---
    electricity_cost_per_kwh: float = 0.05
    """Renewable electricity cost ($/kWh). Higher than Saudi due to
    U.S. PPA pricing. Range: 0.03–0.07 $/kWh."""

    electrolyzer_capex_per_kw: float = 1_000.0
    """Electrolyzer installed cost ($/kW).
    IEA 2025: $2,000–2,600 for non-China supply chains.
    $1,000 assumes competitive U.S. sourcing / partial domestic content.
    Range: 800–1,500."""

    electrolyzer_efficiency: float = 0.70
    """System-level electrolyzer efficiency (LHV basis). Same technology assumed."""

    plant_capacity_kw: float = 2_200_000.0
    """Electrolyzer nameplate capacity (kW). Same scale as Saudi for comparison."""

    annual_hydrogen_output_kg: float = 219_000_000.0
    """Annual hydrogen production (kg/year). Same scale as Saudi for comparison."""

    # --- Financing ---
    debt_share: float = 0.60
    """Fraction of capital financed by debt."""

    equity_share: float = 0.40
    """Fraction of capital financed by equity."""

    cost_of_debt: float = 0.05
    """Annual cost of debt (interest rate)."""

    cost_of_equity: float = 0.10
    """Required return on equity."""

    # --- Subsidy ---
    subsidy_per_kg: float = 3.0
    """IRA 45V hydrogen production tax credit ($/kg).
    Maximum tier: $3.00/kg for < 0.45 kg CO₂e/kg H₂ with prevailing wage.
    Available for 10 years."""

    # --- Logistics ---
    export_cost_per_kg: float = 0.0
    """Export and logistics cost per kg. Default 0.0 for domestic delivery baseline."""


# ──────────────────────────────────────────────────────────────────────
# Demand scenarios
# ──────────────────────────────────────────────────────────────────────

@dataclass
class DemandScenarios:
    """Demand realization factors representing how much of the rated
    annual production is actually sold / contracted.

    full_demand   = 1.0  →  all output is sold
    medium_demand = 0.7  →  30% demand shortfall
    low_demand    = 0.4  →  60% demand shortfall (pessimistic)
    """

    full_demand: float = 1.0
    medium_demand: float = 0.7
    low_demand: float = 0.4

    def to_dict(self) -> Dict[str, float]:
        """Return scenarios as {name: factor} dict for easy iteration."""
        return {
            "full":   self.full_demand,
            "medium": self.medium_demand,
            "low":    self.low_demand,
        }


# ──────────────────────────────────────────────────────────────────────
# Convenience: print a summary of any assumptions dataclass
# ──────────────────────────────────────────────────────────────────────

def summarize(assumptions) -> str:
    """Return a formatted string summary of a dataclass instance."""
    lines = [f"{'Parameter':<35} {'Value':>15}"]
    lines.append("-" * 52)
    for key, value in asdict(assumptions).items():
        if isinstance(value, float):
            lines.append(f"{key:<35} {value:>15,.4f}")
        else:
            lines.append(f"{key:<35} {value:>15}")
    return "\n".join(lines)
