"""
validate_baseline.py — Run and validate baseline calculations for both cases.

This script imports the assumptions and economics modules, runs the full
baseline for Saudi Arabia and the U.S., and prints formatted results.
"""

import sys
import os

# Ensure src/ is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.assumptions import (
    SharedAssumptions,
    SaudiAssumptions,
    USAssumptions,
    DemandScenarios,
    summarize,
)
from src.economics import run_case, compute_revenue, compute_profit

# ──────────────────────────────────────────────────────────────────────
# Instantiate assumptions
# ──────────────────────────────────────────────────────────────────────
shared = SharedAssumptions()
saudi = SaudiAssumptions()
us = USAssumptions()
demand = DemandScenarios()

# ──────────────────────────────────────────────────────────────────────
# Print assumption summaries
# ──────────────────────────────────────────────────────────────────────
print("=" * 60)
print("SHARED ASSUMPTIONS")
print("=" * 60)
print(summarize(shared))
print()

print("=" * 60)
print("SAUDI ARABIA — BASELINE ASSUMPTIONS")
print("=" * 60)
print(summarize(saudi))
print()

print("=" * 60)
print("UNITED STATES — BASELINE ASSUMPTIONS")
print("=" * 60)
print(summarize(us))
print()

# ──────────────────────────────────────────────────────────────────────
# Run baseline cases
# ──────────────────────────────────────────────────────────────────────
saudi_results = run_case(saudi, shared)
us_results = run_case(us, shared)

def print_results(label, r):
    """Print formatted results for one case."""
    print(f"{'-' * 60}")
    print(f"  {label}")
    print(f"{'-' * 60}")
    print(f"  WACC:                    {r['wacc']:.4f}  ({r['wacc']*100:.2f}%)")
    print(f"  CRF:                     {r['crf']:.6f}")
    print(f"  Total CAPEX:             ${r['total_capex_usd']:>18,.0f}")
    print(f"  Annualized CAPEX:        ${r['annualized_capex_usd']:>18,.0f} /year")
    print(f"  Annual O&M:              ${r['annual_opex_usd']:>18,.0f} /year")
    print(f"  Annual Electricity Cost: ${r['annual_elec_cost_usd']:>18,.0f} /year")
    print(f"  Total Annual Cost:       ${r['total_annual_cost_usd']:>18,.0f} /year")
    print()
    print(f"  >> LCOH:                  ${r['lcoh_per_kg']:.4f} /kg")
    print()
    print(f"  Annual H2 Output:        {r['annual_h2_output_kg']:>18,.0f} kg")
    print(f"  Subsidy:                  ${r['subsidy_per_kg']:.2f} /kg")
    print(f"  Revenue (full demand):   ${r['revenue_usd']:>18,.0f} /year")
    print(f"  Profit  (full demand):   ${r['profit_usd']:>18,.0f} /year")
    print(f"  Profit Margin:            {r['profit_margin']*100:.1f}%")
    print()

print("\n" + "=" * 60)
print("BASELINE RESULTS")
print("=" * 60)
print_results("SAUDI ARABIA", saudi_results)
print_results("UNITED STATES (with $3/kg IRA subsidy)", us_results)

# ──────────────────────────────────────────────────────────────────────
# Demand scenario comparison (Saudi case)
# ──────────────────────────────────────────────────────────────────────
print("=" * 60)
print("DEMAND SCENARIO ANALYSIS — SAUDI ARABIA")
print("=" * 60)
print(f"  {'Scenario':<12} {'Demand Factor':>14} {'Revenue ($M)':>14} {'Profit ($M)':>14} {'Margin':>10}")
print(f"  {'-'*12} {'-'*14} {'-'*14} {'-'*14} {'-'*10}")

for name, factor in demand.to_dict().items():
    rev = compute_revenue(
        shared.hydrogen_sale_price_per_kg,
        saudi.annual_hydrogen_output_kg,
        demand_factor=factor,
        subsidy_per_kg=saudi.subsidy_per_kg,
    )
    prof = compute_profit(rev, saudi_results["total_annual_cost_usd"])
    margin = prof / rev if rev > 0 else 0
    print(f"  {name:<12} {factor:>14.1f} {rev/1e6:>14,.1f} {prof/1e6:>14,.1f} {margin*100:>9.1f}%")

print()

# ──────────────────────────────────────────────────────────────────────
# Quick sanity checks
# ──────────────────────────────────────────────────────────────────────
print("=" * 60)
print("SANITY CHECKS")
print("=" * 60)

# LCOH should be in the $1–$8/kg range for green hydrogen
assert 0.5 < saudi_results["lcoh_per_kg"] < 10, f"Saudi LCOH out of range: {saudi_results['lcoh_per_kg']}"
assert 0.5 < us_results["lcoh_per_kg"] < 10, f"US LCOH out of range: {us_results['lcoh_per_kg']}"

# WACC should be reasonable (3%–15%)
assert 0.03 < saudi_results["wacc"] < 0.15, f"Saudi WACC out of range: {saudi_results['wacc']}"
assert 0.03 < us_results["wacc"] < 0.15, f"US WACC out of range: {us_results['wacc']}"

# Saudi LCOH should be lower than US LCOH (lower electricity cost, lower CAPEX)
assert saudi_results["raw_lcoh_per_kg"] < us_results["raw_lcoh_per_kg"], \
    "Expected Saudi raw LCOH < US raw LCOH"

# With $3/kg subsidy, US should be profitable at full demand
assert us_results["profit_usd"] > 0, "Expected US to be profitable with $3/kg subsidy"

print("  [OK] Saudi LCOH in valid range")
print("  [OK] US LCOH in valid range")
print("  [OK] WACC values reasonable")
print(f"  [OK] Saudi LCOH (${saudi_results['lcoh_per_kg']:.2f}) < US LCOH (${us_results['lcoh_per_kg']:.2f})")
print("  [OK] US profitable with IRA subsidy at full demand")
print("\n  All sanity checks passed.")
