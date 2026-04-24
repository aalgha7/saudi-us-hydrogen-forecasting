import streamlit as st
import numpy as np
import pandas as pd
import sys
import os

from src.assumptions import SharedAssumptions, SaudiAssumptions, USAssumptions, DemandScenarios
from src.economics import (
    compute_wacc, compute_crf, compute_total_capex, compute_annualized_capex,
    compute_annual_opex, compute_annual_electricity_cost, compute_lcoh,
    compute_revenue, compute_total_annual_cost, compute_profit, compute_profit_margin,
    run_case
)
from src.plotting import (
    plot_lcoh_vs_electricity, plot_lcoh_vs_wacc, plot_profit_vs_demand, plot_monte_carlo_lcoh,
    plot_lcoh_breakdown_bar, plot_tornado_sensitivity,
    plot_annual_cost_shares_bar
)
from src.monte_carlo import run_monte_carlo

st.set_page_config(page_title="Green Hydrogen LCOH Dashboard", layout="wide", initial_sidebar_state="expanded")

# --- CUSTOM CSS FOR HIGH-END AESTHETICS ---
st.markdown("""
<style>
/* Modern typography */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"]  {
    font-family: 'Inter', sans-serif;
}
/* Main background and text */
.stApp {
    background-color: #0b0f19;
    color: #e2e8f0;
}
/* Glassmorphism sidebar */
[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, 0.8) !important;
    backdrop-filter: blur(10px);
    border-right: 1px solid rgba(255,255,255,0.1);
}
/* Vibrant accents on metrics */
[data-testid="stMetricValue"] {
    color: #00f2fe;
    font-weight: 700;
}
[data-testid="stMetricLabel"] {
    color: #94a3b8;
    font-weight: 600;
}
/* Micro animations for inputs */
input:focus, .stSelectbox:focus {
    transform: scale(1.02);
    transition: all 0.3s ease;
}
/* Headers */
h1, h2, h3 {
    color: #f8fafc;
    background: -webkit-linear-gradient(45deg, #4facfe, #00f2fe);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
/* Adjust grid spacing and borders */
.css-1r6slb0, .css-12oz5g7 {
    background: rgba(30, 41, 59, 0.5);
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    border: 1px solid rgba(255,255,255,0.05);
}
/* Tabs styling */
[data-baseweb="tab-list"] button {
    background-color: transparent;
    color: #94a3b8;
}
[data-baseweb="tab-list"] button[aria-selected="true"] {
    color: #00f2fe;
    border-bottom: 2px solid #00f2fe;
}
</style>
""", unsafe_allow_html=True)

st.title("🔋 LCOH Model Dashboard")
st.markdown("### Green Hydrogen LCOH: Saudi Arabia vs. United States")

# ==============================================================
# SIDEBAR CONFIGURATION
# ==============================================================
with st.sidebar:
    st.header("⚙️ Variables Configuration")
    
    st.subheader("Shared Assumptions")
    h2_price = st.slider("Hydrogen Sale Price ($/kg)", 1.0, 10.0, 4.0, step=0.5)
    lifetime = st.number_input("Plant Lifetime (Years)", min_value=10, max_value=30, value=20)
    
    st.subheader("🇸🇦 Saudi Arabia Inputs")
    sa_elec = st.slider("Electricity Cost ($/kWh)", 0.01, 0.10, 0.02, step=0.005)
    sa_capex = st.slider("Electrolyzer CAPEX ($/kW)", 500.0, 2000.0, 900.0, step=50.0)
    sa_export = st.slider("Saudi Export Cost ($/kg)", 0.0, 2.0, 0.75, step=0.05)
    
    st.subheader("🇺🇸 United States Inputs")
    us_elec = st.slider("US Electricity Cost ($/kWh)", 0.01, 0.15, 0.05, step=0.005)
    us_capex = st.slider("US Electrolyzer CAPEX ($/kW)", 500.0, 2500.0, 1000.0, step=50.0)
    us_subsidy = st.slider("US IRA Subsidy ($/kg)", 0.0, 5.0, 3.0, step=0.1)
    us_export = st.slider("US Export Cost ($/kg)", 0.0, 2.0, 0.20, step=0.05)

# Modify parameters dynamically
shared = SharedAssumptions()
shared.hydrogen_sale_price_per_kg = h2_price
shared.plant_lifetime_years = lifetime

saudi = SaudiAssumptions()
saudi.electricity_cost_per_kwh = sa_elec
saudi.electrolyzer_capex_per_kw = sa_capex
saudi.export_cost_per_kg = sa_export

us = USAssumptions()
us.electricity_cost_per_kwh = us_elec
us.electrolyzer_capex_per_kw = us_capex
us.subsidy_per_kg = us_subsidy
us.export_cost_per_kg = us_export

# Run Baseline Computations
saudi_results = run_case(saudi, shared)
us_results = run_case(us, shared)

# ==============================================================
# METRICS AT A GLANCE
# ==============================================================
st.write("---")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🇸🇦 Saudi Arabia")
    m1, m2 = st.columns(2)
    m1.metric("Raw LCOH", f"${saudi_results['raw_lcoh_per_kg']:.2f} / kg")
    m2.metric("Delivered LCOH", f"${saudi_results['delivered_lcoh_per_kg']:.2f} / kg")
    m3, m4, m5 = st.columns(3)
    m3.metric("Profit Margin", f"{saudi_results['profit_margin']*100:.1f} %")
    m4.metric("Annual Profit", f"${saudi_results['profit_usd']/1e6:,.1f} M")
    m5.metric("Total CAPEX", f"${saudi_results['total_capex_usd']/1e6:,.1f} M")

with col2:
    st.markdown("### 🇺🇸 United States")
    m1, m2, m3 = st.columns(3)
    m1.metric("Raw LCOH", f"${us_results['raw_lcoh_per_kg']:.2f} / kg")
    m2.metric("Delivered LCOH", f"${us_results['delivered_lcoh_per_kg']:.2f} / kg")
    m3.metric("Net Cost (after subsidy)", f"${us_results['lcoh_per_kg']:.2f} / kg")
    m4, m5, m6 = st.columns(3)
    m4.metric("Profit Margin", f"{us_results['profit_margin']*100:.1f} %")
    m5.metric("Annual Profit", f"${us_results['profit_usd']/1e6:,.1f} M")
    m6.metric("Total CAPEX", f"${us_results['total_capex_usd']/1e6:,.1f} M")

st.write("---")
st.markdown("### 💰 Cost Composition & Competitiveness")

# LCOH Sub-components
sa_comp = {
    "capex": saudi_results["annualized_capex_usd"] / saudi_results["annual_h2_output_kg"],
    "opex": saudi_results["annual_opex_usd"] / saudi_results["annual_h2_output_kg"],
    "elec": saudi_results["annual_elec_cost_usd"] / saudi_results["annual_h2_output_kg"],
    "export": saudi_results["annual_export_cost_usd"] / saudi_results["annual_h2_output_kg"],
    "subsidy": 0.0
}
us_comp = {
    "capex": us_results["annualized_capex_usd"] / us_results["annual_h2_output_kg"],
    "opex": us_results["annual_opex_usd"] / us_results["annual_h2_output_kg"],
    "elec": us_results["annual_elec_cost_usd"] / us_results["annual_h2_output_kg"],
    "export": us_results["annual_export_cost_usd"] / us_results["annual_h2_output_kg"],
    "subsidy": us.subsidy_per_kg
}

r1c1, r1c2 = st.columns(2)
with r1c1:
    fig_bar, _ = plot_lcoh_breakdown_bar(sa_comp, us_comp)
    st.pyplot(fig_bar, use_container_width=False)

with r1c2:
    fig_shares, _ = plot_annual_cost_shares_bar(sa_comp, us_comp)
    st.pyplot(fig_shares, use_container_width=False)

st.write("---")
st.markdown("### 📈 Sensitivities & Deep Dives")

tab_elec, tab_wacc, tab_demand, tab_tornado, tab_mc = st.tabs([
    "⚡ Electricity Sweep", "🏦 WACC Sweep", "📉 Demand Scenario", "🌪️ Tornado", "🎲 Monte Carlo"
])

with tab_elec:
    elec_range = np.linspace(0.01, 0.08, 50)
    
    saudi_capex_total = compute_total_capex(saudi.electrolyzer_capex_per_kw, saudi.plant_capacity_kw)
    saudi_crf = compute_crf(saudi_results["wacc"], shared.plant_lifetime_years)
    saudi_ann_capex = compute_annualized_capex(saudi_capex_total, saudi_crf)
    saudi_opex = compute_annual_opex(saudi_capex_total, shared.o_and_m_fraction_of_capex)
    
    us_capex_total = compute_total_capex(us.electrolyzer_capex_per_kw, us.plant_capacity_kw)
    us_crf = compute_crf(us_results["wacc"], shared.plant_lifetime_years)
    us_ann_capex = compute_annualized_capex(us_capex_total, us_crf)
    us_opex = compute_annual_opex(us_capex_total, shared.o_and_m_fraction_of_capex)
    
    saudi_lcoh_by_elec = []
    us_lcoh_by_elec = []
    
    for ec in elec_range:
        sa_elec_cost = compute_annual_electricity_cost(ec, shared.electricity_kwh_per_kg_h2, saudi.annual_hydrogen_output_kg)
        sa_lcoh = compute_lcoh(saudi_ann_capex, saudi_opex, sa_elec_cost, saudi.annual_hydrogen_output_kg)
        saudi_lcoh_by_elec.append(sa_lcoh)
        
        us_elec_cost = compute_annual_electricity_cost(ec, shared.electricity_kwh_per_kg_h2, us.annual_hydrogen_output_kg)
        us_lcoh_val = compute_lcoh(us_ann_capex, us_opex, us_elec_cost, us.annual_hydrogen_output_kg)
        us_lcoh_by_elec.append(us_lcoh_val)
        
    saudi_lcoh_by_elec = np.array(saudi_lcoh_by_elec)
    us_lcoh_by_elec = np.array(us_lcoh_by_elec)
    
    fig, ax = plot_lcoh_vs_electricity(
        elec_costs=elec_range,
        saudi_lcohs=saudi_lcoh_by_elec,
        us_lcohs=us_lcoh_by_elec,
        saudi_baseline_elec=saudi.electricity_cost_per_kwh,
        us_baseline_elec=us.electricity_cost_per_kwh,
        sale_price=shared.hydrogen_sale_price_per_kg
    )
    st.pyplot(fig, use_container_width=False)

with tab_wacc:
    wacc_range = np.linspace(0.03, 0.15, 50)
    
    saudi_lcoh_by_wacc = []
    us_lcoh_by_wacc = []
    
    for wc in wacc_range:
        sa_crf = compute_crf(wc, shared.plant_lifetime_years)
        sa_ann_capex = compute_annualized_capex(saudi_capex_total, sa_crf)
        sa_lcoh = compute_lcoh(sa_ann_capex, saudi_opex, saudi_results["annual_elec_cost_usd"], saudi.annual_hydrogen_output_kg)
        saudi_lcoh_by_wacc.append(sa_lcoh)
        
        us_crf_val = compute_crf(wc, shared.plant_lifetime_years)
        us_ann_capex_val = compute_annualized_capex(us_capex_total, us_crf_val)
        us_lcoh_val = compute_lcoh(us_ann_capex_val, us_opex, us_results["annual_elec_cost_usd"], us.annual_hydrogen_output_kg)
        us_lcoh_by_wacc.append(us_lcoh_val)
        
    saudi_lcoh_by_wacc = np.array(saudi_lcoh_by_wacc)
    us_lcoh_by_wacc = np.array(us_lcoh_by_wacc)
    
    fig2, ax2 = plot_lcoh_vs_wacc(
        waccs=wacc_range,
        saudi_lcohs=saudi_lcoh_by_wacc,
        us_lcohs=us_lcoh_by_wacc,
        baseline_wacc=0.07,
        sale_price=shared.hydrogen_sale_price_per_kg
    )
    st.pyplot(fig2, use_container_width=False)

with tab_demand:
    demand_factors = np.linspace(0.3, 1.0, 50)
    
    sa_profits = []
    us_profits = []
    us_profits_nosub = []
    
    for df in demand_factors:
        sa_rev = compute_revenue(shared.hydrogen_sale_price_per_kg, saudi.annual_hydrogen_output_kg, df, saudi.subsidy_per_kg)
        sa_profits.append(compute_profit(sa_rev, saudi_results["total_annual_cost_usd"]))
        
        us_rev = compute_revenue(shared.hydrogen_sale_price_per_kg, us.annual_hydrogen_output_kg, df, us.subsidy_per_kg)
        us_profits.append(compute_profit(us_rev, us_results["total_annual_cost_usd"]))
        
        us_rev_nosub = compute_revenue(shared.hydrogen_sale_price_per_kg, us.annual_hydrogen_output_kg, df, 0.0)
        us_profits_nosub.append(compute_profit(us_rev_nosub, us_results["total_annual_cost_usd"]))
        
    sa_profits = np.array(sa_profits)
    us_profits = np.array(us_profits)
    us_profits_nosub = np.array(us_profits_nosub)
    
    fig3, ax3 = plot_profit_vs_demand(
        demand_factors=demand_factors,
        saudi_profits=sa_profits,
        us_profits=us_profits,
        us_profits_no_subsidy=us_profits_nosub
    )
    st.pyplot(fig3, use_container_width=False)

with tab_tornado:
    st.markdown("### U.S. Case Tornado Sensitivity")
    base_us_net = us_results["lcoh_per_kg"]
    
    def calc_d(param, m):
        return us_comp[param] * m - us_comp[param]
        
    impacts = {
        "CAPEX (±20%)": [calc_d("capex", 0.8), calc_d("capex", 1.2)],
        "OPEX (±20%)": [calc_d("opex", 0.8), calc_d("opex", 1.2)],
        "Electricity (±20%)": [calc_d("elec", 0.8), calc_d("elec", 1.2)],
    }
    if us_comp["export"] > 0:
        impacts["Export Cost (±20%)"] = [calc_d("export", 0.8), calc_d("export", 1.2)]
        
    fig_tor, _ = plot_tornado_sensitivity(base_us_net, impacts)
    st.pyplot(fig_tor, use_container_width=False)

with tab_mc:
    st.write("Running 10,000 randomized simulations...")
    saudi_mc = run_monte_carlo(saudi, shared, n_iterations=10000)
    us_mc = run_monte_carlo(us, shared, n_iterations=10000)
    fig4, ax4 = plot_monte_carlo_lcoh(saudi_mc, us_mc)
    st.pyplot(fig4, use_container_width=False)

