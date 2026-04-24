# %% [markdown]
# # Green Hydrogen Techno-Economic Model
# ## Saudi Arabia vs United States — Production Cost & Viability Analysis
#
# **Objective:** Evaluate how production cost, financing structure, and demand
# uncertainty affect the economic viability of green hydrogen exports from
# Saudi Arabia, with a comparison against the U.S. (including IRA subsidy support).
#
# **Data Sources:**
# - IEA Global Hydrogen Review 2025
# - IRENA Hydrogen Overview
# - ACWA Power / NEOM Green Hydrogen Project (NGHC)
# - U.S. IRA Section 45V (Clean Hydrogen Production Tax Credit)
# - OECD NEOM Case Study
#
# **Model Type:** Simplified levelized cost of hydrogen (LCOH) with scenario analysis.
# This is a representative model using transparent, clearly labeled assumptions.

# %% [markdown]
# ---
# ## Stage 1: Imports

# %%
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os

# Ensure src/ is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))
                if "__file__" in dir() else os.getcwd())

from src.assumptions import (
    SharedAssumptions,
    SaudiAssumptions,
    USAssumptions,
    DemandScenarios,
    summarize,
)
from src.economics import (
    compute_wacc,
    compute_crf,
    compute_total_capex,
    compute_annualized_capex,
    compute_annual_opex,
    compute_annual_electricity_cost,
    compute_lcoh,
    compute_revenue,
    compute_total_annual_cost,
    compute_profit,
    compute_profit_margin,
    run_case,
)
from src.plotting import (
    plot_lcoh_vs_electricity,
    plot_lcoh_vs_wacc,
    plot_profit_vs_demand,
    plot_monte_carlo_lcoh
)
from src.monte_carlo import run_monte_carlo

print("All imports successful.")

# %% [markdown]
# ---
# ## Stage 2: Assumptions
#
# All defaults are defined in `src/assumptions.py` as dataclasses.
# Edit the values below to override any parameter for your analysis.

# %%
# ── Instantiate default assumptions ──────────────────────────────────
shared  = SharedAssumptions()       # lifetime, O&M%, kWh/kg, sale price
saudi   = SaudiAssumptions()        # Saudi-specific inputs
us      = USAssumptions()           # U.S.-specific inputs
demand  = DemandScenarios()         # full / medium / low demand factors

# ── Override example (uncomment to change any value) ─────────────────
# shared.hydrogen_sale_price_per_kg = 5.0
# saudi.electricity_cost_per_kwh = 0.015
# us.subsidy_per_kg = 2.0

# ── Print assumption summaries ───────────────────────────────────────
print("=" * 55)
print("SHARED ASSUMPTIONS")
print("=" * 55)
print(summarize(shared))

print("\n" + "=" * 55)
print("SAUDI ARABIA")
print("=" * 55)
print(summarize(saudi))

print("\n" + "=" * 55)
print("UNITED STATES")
print("=" * 55)
print(summarize(us))

# %% [markdown]
# ---
# ## Stage 3: Baseline Calculations
#
# Run the full LCOH pipeline for both countries at default assumptions.

# %%
# ── Run baseline ─────────────────────────────────────────────────────
saudi_results = run_case(saudi, shared)
us_results    = run_case(us, shared)

# ── Display side-by-side ─────────────────────────────────────────────
baseline_df = pd.DataFrame({
    "Metric": [
        "WACC",
        "Capital Recovery Factor",
        "Total CAPEX ($)",
        "Annualized CAPEX ($/yr)",
        "Annual O&M ($/yr)",
        "Annual Electricity Cost ($/yr)",
        "Total Annual Cost ($/yr)",
        "LCOH ($/kg)",
        "Annual H2 Output (kg)",
        "Subsidy ($/kg)",
        "Revenue - Full Demand ($/yr)",
        "Profit - Full Demand ($/yr)",
        "Profit Margin",
    ],
    "Saudi Arabia": [
        f"{saudi_results['wacc']:.2%}",
        f"{saudi_results['crf']:.6f}",
        f"${saudi_results['total_capex_usd']:,.0f}",
        f"${saudi_results['annualized_capex_usd']:,.0f}",
        f"${saudi_results['annual_opex_usd']:,.0f}",
        f"${saudi_results['annual_elec_cost_usd']:,.0f}",
        f"${saudi_results['total_annual_cost_usd']:,.0f}",
        f"${saudi_results['lcoh_per_kg']:.4f}",
        f"{saudi_results['annual_h2_output_kg']:,.0f}",
        f"${saudi_results['subsidy_per_kg']:.2f}",
        f"${saudi_results['revenue_usd']:,.0f}",
        f"${saudi_results['profit_usd']:,.0f}",
        f"{saudi_results['profit_margin']:.1%}",
    ],
    "United States": [
        f"{us_results['wacc']:.2%}",
        f"{us_results['crf']:.6f}",
        f"${us_results['total_capex_usd']:,.0f}",
        f"${us_results['annualized_capex_usd']:,.0f}",
        f"${us_results['annual_opex_usd']:,.0f}",
        f"${us_results['annual_elec_cost_usd']:,.0f}",
        f"${us_results['total_annual_cost_usd']:,.0f}",
        f"${us_results['lcoh_per_kg']:.4f}",
        f"{us_results['annual_h2_output_kg']:,.0f}",
        f"${us_results['subsidy_per_kg']:.2f}",
        f"${us_results['revenue_usd']:,.0f}",
        f"${us_results['profit_usd']:,.0f}",
        f"{us_results['profit_margin']:.1%}",
    ],
})

print("\n>>> BASELINE RESULTS — Side-by-Side Comparison\n")
print(baseline_df.to_string(index=False))

# %% [markdown]
# ---
# ## Stage 4: Scenario Analysis — Electricity Cost Sweep
#
# Vary electricity cost across a wide range and compute LCOH for both countries.
# This shows the dominant impact of electricity pricing on hydrogen cost.

# %%
# ── Electricity cost sweep ───────────────────────────────────────────
elec_range = np.linspace(0.01, 0.08, 50)

# Pre-compute fixed cost components (don't depend on electricity cost)
saudi_capex_total = compute_total_capex(saudi.electrolyzer_capex_per_kw,
                                         saudi.plant_capacity_kw)
saudi_crf = compute_crf(saudi_results["wacc"], shared.plant_lifetime_years)
saudi_ann_capex = compute_annualized_capex(saudi_capex_total, saudi_crf)
saudi_opex = compute_annual_opex(saudi_capex_total,
                                  shared.o_and_m_fraction_of_capex)

us_capex_total = compute_total_capex(us.electrolyzer_capex_per_kw,
                                      us.plant_capacity_kw)
us_crf = compute_crf(us_results["wacc"], shared.plant_lifetime_years)
us_ann_capex = compute_annualized_capex(us_capex_total, us_crf)
us_opex = compute_annual_opex(us_capex_total,
                               shared.o_and_m_fraction_of_capex)

# Sweep: vary electricity cost, recompute LCOH
saudi_lcoh_by_elec = []
us_lcoh_by_elec = []

for ec in elec_range:
    # Saudi
    sa_elec_cost = compute_annual_electricity_cost(
        ec, shared.electricity_kwh_per_kg_h2, saudi.annual_hydrogen_output_kg)
    sa_lcoh = compute_lcoh(saudi_ann_capex, saudi_opex, sa_elec_cost,
                            saudi.annual_hydrogen_output_kg)
    saudi_lcoh_by_elec.append(sa_lcoh)

    # US
    us_elec_cost = compute_annual_electricity_cost(
        ec, shared.electricity_kwh_per_kg_h2, us.annual_hydrogen_output_kg)
    us_lcoh_val = compute_lcoh(us_ann_capex, us_opex, us_elec_cost,
                                us.annual_hydrogen_output_kg)
    us_lcoh_by_elec.append(us_lcoh_val)

saudi_lcoh_by_elec = np.array(saudi_lcoh_by_elec)
us_lcoh_by_elec = np.array(us_lcoh_by_elec)

# Build DataFrame for inspection
elec_sweep_df = pd.DataFrame({
    "Electricity Cost ($/kWh)": elec_range,
    "Saudi LCOH ($/kg)": saudi_lcoh_by_elec,
    "US LCOH ($/kg)": us_lcoh_by_elec,
    "Difference ($/kg)": us_lcoh_by_elec - saudi_lcoh_by_elec,
})

print(">>> Electricity Cost Sweep (sample rows):\n")
print(elec_sweep_df.iloc[::10].to_string(index=False))

# %% [markdown]
# ---
# ## Stage 5: Scenario Analysis — Full Scenario Matrix
#
# Cross electricity cost x demand factor x country to build a comprehensive
# results table.

# %%
# ── Build scenario matrix ────────────────────────────────────────────
elec_scenarios = {
    "Low Elec":      0.01,
    "Baseline Elec": 0.02,
    "Mid Elec":      0.04,
    "High Elec":     0.06,
}

demand_scenarios = demand.to_dict()  # {"full": 1.0, "medium": 0.7, "low": 0.4}

records = []

for country_name, country_obj in [("Saudi Arabia", saudi), ("United States", us)]:
    capex_total = compute_total_capex(country_obj.electrolyzer_capex_per_kw,
                                       country_obj.plant_capacity_kw)
    wacc = compute_wacc(country_obj.debt_share, country_obj.equity_share,
                         country_obj.cost_of_debt, country_obj.cost_of_equity)
    crf = compute_crf(wacc, shared.plant_lifetime_years)
    ann_capex = compute_annualized_capex(capex_total, crf)
    opex = compute_annual_opex(capex_total, shared.o_and_m_fraction_of_capex)

    for elec_label, elec_cost in elec_scenarios.items():
        elec_annual = compute_annual_electricity_cost(
            elec_cost, shared.electricity_kwh_per_kg_h2,
            country_obj.annual_hydrogen_output_kg)

        lcoh = compute_lcoh(ann_capex, opex, elec_annual,
                             country_obj.annual_hydrogen_output_kg)

        total_cost = compute_total_annual_cost(ann_capex, opex, elec_annual)

        for demand_label, demand_factor in demand_scenarios.items():
            revenue = compute_revenue(
                shared.hydrogen_sale_price_per_kg,
                country_obj.annual_hydrogen_output_kg,
                demand_factor,
                subsidy_per_kg=country_obj.subsidy_per_kg,
            )
            profit = compute_profit(revenue, total_cost)
            margin = compute_profit_margin(profit, revenue)

            records.append({
                "Country":          country_name,
                "Elec Scenario":    elec_label,
                "Elec Cost ($/kWh)": elec_cost,
                "Demand Scenario":  demand_label,
                "Demand Factor":    demand_factor,
                "LCOH ($/kg)":      round(lcoh, 4),
                "Revenue ($M)":     round(revenue / 1e6, 1),
                "Total Cost ($M)":  round(total_cost / 1e6, 1),
                "Profit ($M)":      round(profit / 1e6, 1),
                "Margin (%)":       round(margin * 100, 1),
            })

scenario_df = pd.DataFrame(records)

print(">>> Full Scenario Matrix\n")
print(scenario_df.to_string(index=False))

# %%
# ── Pivot table: LCOH by country and electricity scenario ────────────
lcoh_pivot = scenario_df.drop_duplicates(
    subset=["Country", "Elec Scenario"]
)[["Country", "Elec Scenario", "LCOH ($/kg)"]].pivot(
    index="Elec Scenario", columns="Country", values="LCOH ($/kg)"
)

print("\n>>> LCOH Comparison by Electricity Scenario ($/kg)\n")
print(lcoh_pivot.to_string())

# %%
# ── Pivot table: Profit by demand and country (baseline elec) ────────
profit_pivot = scenario_df[
    scenario_df["Elec Scenario"] == "Baseline Elec"
][["Country", "Demand Scenario", "Profit ($M)"]].pivot(
    index="Demand Scenario", columns="Country", values="Profit ($M)"
)

print("\n>>> Profit by Demand Scenario at Baseline Elec Cost ($M)\n")
print(profit_pivot.to_string())

# %% [markdown]
# ---
# ## Stage 6: Sensitivity Plots

# %% [markdown]
# ### Plot 1: LCOH vs Electricity Cost

# %%
fig1, ax1 = plot_lcoh_vs_electricity(
    elec_costs=elec_range,
    saudi_lcohs=saudi_lcoh_by_elec,
    us_lcohs=us_lcoh_by_elec,
    saudi_baseline_elec=saudi.electricity_cost_per_kwh,
    us_baseline_elec=us.electricity_cost_per_kwh,
    sale_price=shared.hydrogen_sale_price_per_kg,
)
plt.savefig("plot_lcoh_vs_electricity.png", dpi=150, bbox_inches="tight")
# plt.show()
print("Saved: plot_lcoh_vs_electricity.png")

# %% [markdown]
# ### Plot 2: LCOH vs WACC

# %%
# ── WACC sweep ───────────────────────────────────────────────────────
wacc_range = np.linspace(0.03, 0.14, 50)

saudi_lcoh_by_wacc = []
us_lcoh_by_wacc = []

for w in wacc_range:
    crf_w = compute_crf(w, shared.plant_lifetime_years)

    # Saudi
    sa_ann_capex_w = compute_annualized_capex(saudi_capex_total, crf_w)
    sa_elec_base = compute_annual_electricity_cost(
        saudi.electricity_cost_per_kwh, shared.electricity_kwh_per_kg_h2,
        saudi.annual_hydrogen_output_kg)
    sa_lcoh_w = compute_lcoh(sa_ann_capex_w, saudi_opex, sa_elec_base,
                              saudi.annual_hydrogen_output_kg)
    saudi_lcoh_by_wacc.append(sa_lcoh_w)

    # US
    us_ann_capex_w = compute_annualized_capex(us_capex_total, crf_w)
    us_elec_base = compute_annual_electricity_cost(
        us.electricity_cost_per_kwh, shared.electricity_kwh_per_kg_h2,
        us.annual_hydrogen_output_kg)
    us_lcoh_w = compute_lcoh(us_ann_capex_w, us_opex, us_elec_base,
                              us.annual_hydrogen_output_kg)
    us_lcoh_by_wacc.append(us_lcoh_w)

saudi_lcoh_by_wacc = np.array(saudi_lcoh_by_wacc)
us_lcoh_by_wacc = np.array(us_lcoh_by_wacc)

fig2, ax2 = plot_lcoh_vs_wacc(
    waccs=wacc_range,
    saudi_lcohs=saudi_lcoh_by_wacc,
    us_lcohs=us_lcoh_by_wacc,
    baseline_wacc=saudi_results["wacc"],
    sale_price=shared.hydrogen_sale_price_per_kg,
)
plt.savefig("plot_lcoh_vs_wacc.png", dpi=150, bbox_inches="tight")
# plt.show()
print("Saved: plot_lcoh_vs_wacc.png")

# %% [markdown]
# ### Plot 3: Profit vs Demand Realization Factor

# %%
# ── Demand sweep ─────────────────────────────────────────────────────
demand_range = np.linspace(0.1, 1.0, 50)

saudi_profit_by_demand = []
us_profit_by_demand = []
us_profit_no_subsidy = []

for d in demand_range:
    # Saudi
    sa_rev = compute_revenue(shared.hydrogen_sale_price_per_kg,
                              saudi.annual_hydrogen_output_kg, d,
                              subsidy_per_kg=saudi.subsidy_per_kg)
    sa_prof = compute_profit(sa_rev, saudi_results["total_annual_cost_usd"])
    saudi_profit_by_demand.append(sa_prof)

    # US with subsidy
    us_rev = compute_revenue(shared.hydrogen_sale_price_per_kg,
                              us.annual_hydrogen_output_kg, d,
                              subsidy_per_kg=us.subsidy_per_kg)
    us_prof = compute_profit(us_rev, us_results["total_annual_cost_usd"])
    us_profit_by_demand.append(us_prof)

    # US without subsidy
    us_rev_ns = compute_revenue(shared.hydrogen_sale_price_per_kg,
                                 us.annual_hydrogen_output_kg, d,
                                 subsidy_per_kg=0.0)
    us_prof_ns = compute_profit(us_rev_ns, us_results["total_annual_cost_usd"])
    us_profit_no_subsidy.append(us_prof_ns)

saudi_profit_by_demand = np.array(saudi_profit_by_demand)
us_profit_by_demand = np.array(us_profit_by_demand)
us_profit_no_subsidy = np.array(us_profit_no_subsidy)

fig3, ax3 = plot_profit_vs_demand(
    demand_factors=demand_range,
    saudi_profits=saudi_profit_by_demand,
    us_profits=us_profit_by_demand,
    us_profits_no_subsidy=us_profit_no_subsidy,
)
plt.savefig("plot_profit_vs_demand.png", dpi=150, bbox_inches="tight")
# plt.show()
print("Saved: plot_profit_vs_demand.png")

# %% [markdown]
# ---
# %% [markdown]
# ---
# ## Stage 7: Monte Carlo Simulation
#
# Running a probabilistic Monte Carlo simulation over key parameters to
# assess the distribution of outcomes and the risk profile of both regions.

# %%
n_iterations = 10000

print("\\n>>> Running Monte Carlo Simulation (N=10,000)...")
saudi_mc = run_monte_carlo(saudi, shared, n_iterations=n_iterations, seed=42)
us_mc = run_monte_carlo(us, shared, n_iterations=n_iterations, seed=43)

print("\\nSaudi Arabia LCOH Distribution:")
print(saudi_mc['LCOH ($/kg)'].describe(percentiles=[0.1, 0.5, 0.9]).to_string())

print("\\nUnited States LCOH Distribution:")
print(us_mc['LCOH ($/kg)'].describe(percentiles=[0.1, 0.5, 0.9]).to_string())

fig4, ax4 = plot_monte_carlo_lcoh(saudi_mc, us_mc)
plt.savefig("plot_monte_carlo.png", dpi=150, bbox_inches="tight")
# plt.show()
print("Saved: plot_monte_carlo.png")

# %%
print("\n" + "=" * 60)
print("MODEL EXECUTION COMPLETE")
print("=" * 60)
print(f"\nBaseline LCOH:")
print(f"  Saudi Arabia:   ${saudi_results['lcoh_per_kg']:.4f}/kg")
print(f"  United States:  ${us_results['lcoh_per_kg']:.4f}/kg")
print(f"\nScenarios analyzed: {len(scenario_df)}")
print(f"Plots saved: 3 PNG files")
print(f"\nNext step: Monte Carlo simulation (on request)")
