"""
plotting.py — Publication-quality chart functions for the hydrogen model.

Three core sensitivity plots:
  1. LCOH vs Electricity Cost  (Saudi + US comparison)
  2. LCOH vs WACC              (financing sensitivity)
  3. Profit vs Demand Factor   (demand risk analysis)

All functions return (fig, ax) tuples so the caller can further customize.
Charts use seaborn styling with a consistent color palette.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

# ──────────────────────────────────────────────────────────────────────
# Global style configuration
# ──────────────────────────────────────────────────────────────────────

# Color palette — professional and accessible
COLORS = {
    "saudi":       "#0D7C66",   # deep teal
    "us":          "#E63946",   # muted red
    "us_subsidy":  "#457B9D",   # steel blue
    "neutral":     "#6C757D",   # gray
    "profit":      "#2A9D8F",   # green-teal
    "loss":        "#E76F51",   # coral-red
    "grid":        "#E0E0E0",   # light gray
    "capex":       "#1f77b4",   # blue
    "opex":        "#2ca02c",   # green
    "elec":        "#ff7f0e",   # yellow/orange
    "export":      "#9467bd",   # purple
    "subsidy":     "#d62728",   # red (negative)
}

def _apply_style(ax, title, xlabel, ylabel):
    """Apply consistent dark-mode styling to an axis to blend with the dashboard."""
    text_color = "#E2E8F0"
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12, color=text_color)
    ax.set_xlabel(xlabel, fontsize=11, color=text_color)
    ax.set_ylabel(ylabel, fontsize=11, color=text_color)
    
    legend = ax.legend(fontsize=10, frameon=False)
    if legend:
        for text in legend.get_texts():
            text.set_color(text_color)
            
    ax.grid(True, alpha=0.15, color="#94a3b8", linestyle="--")
    ax.tick_params(labelsize=10, colors=text_color)
    
    for spine in ax.spines.values():
        spine.set_color("#334155")
        
    fig = ax.get_figure()
    fig.patch.set_facecolor('none')
    ax.set_facecolor('none')
    sns.despine(ax=ax)


# ======================================================================
# PLOT 1: LCOH vs Electricity Cost
# ======================================================================

def plot_lcoh_vs_electricity(
    elec_costs: np.ndarray,
    saudi_lcohs: np.ndarray,
    us_lcohs: np.ndarray,
    saudi_baseline_elec: float = 0.02,
    us_baseline_elec: float = 0.05,
    sale_price: float = 4.0,
    figsize: tuple = (10, 6),
):
    """Plot LCOH as a function of electricity cost for Saudi and U.S.

    Parameters
    ----------
    elec_costs        : array of electricity costs ($/kWh)
    saudi_lcohs       : corresponding Saudi LCOH values ($/kg)
    us_lcohs          : corresponding US LCOH values ($/kg)
    saudi_baseline_elec : Saudi baseline electricity cost for marker
    us_baseline_elec    : US baseline electricity cost for marker
    sale_price          : hydrogen sale price for break-even reference line
    figsize             : figure size tuple
    """
    sns.set_style("whitegrid")
    fig, ax = plt.subplots(figsize=figsize)

    # Main lines
    ax.plot(elec_costs, saudi_lcohs, color=COLORS["saudi"],
            linewidth=2.5, label="Saudi Arabia", zorder=3)
    ax.plot(elec_costs, us_lcohs, color=COLORS["us"],
            linewidth=2.5, label="United States", zorder=3)

    # Break-even reference line
    ax.axhline(y=sale_price, color=COLORS["neutral"], linestyle="--",
               linewidth=1.2, alpha=0.7, label=f"Sale Price (${sale_price}/kg)")

    # Baseline markers (vertical dashed lines)
    ax.axvline(x=saudi_baseline_elec, color=COLORS["saudi"], linestyle=":",
               linewidth=1, alpha=0.5)
    ax.axvline(x=us_baseline_elec, color=COLORS["us"], linestyle=":",
               linewidth=1, alpha=0.5)

    # Annotate baselines
    y_max = max(max(saudi_lcohs), max(us_lcohs))
    ax.annotate(f"SA baseline\n${saudi_baseline_elec}/kWh",
                xy=(saudi_baseline_elec, y_max * 0.15),
                fontsize=8, color=COLORS["saudi"], ha="center",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                          edgecolor=COLORS["saudi"], alpha=0.8))
    ax.annotate(f"US baseline\n${us_baseline_elec}/kWh",
                xy=(us_baseline_elec, y_max * 0.15),
                fontsize=8, color=COLORS["us"], ha="center",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                          edgecolor=COLORS["us"], alpha=0.8))

    _apply_style(ax,
                 "Levelized Cost of Hydrogen vs Electricity Cost",
                 "Electricity Cost ($/kWh)",
                 "LCOH ($/kg)")

    ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("$%.3f"))
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.2f"))
    fig.tight_layout()
    return fig, ax


# ======================================================================
# PLOT 2: LCOH vs WACC
# ======================================================================

def plot_lcoh_vs_wacc(
    waccs: np.ndarray,
    saudi_lcohs: np.ndarray,
    us_lcohs: np.ndarray,
    baseline_wacc: float = 0.07,
    sale_price: float = 4.0,
    figsize: tuple = (10, 6),
):
    """Plot LCOH as a function of WACC for Saudi and U.S.

    Parameters
    ----------
    waccs         : array of WACC values (decimal)
    saudi_lcohs   : corresponding Saudi LCOH values
    us_lcohs      : corresponding US LCOH values
    baseline_wacc : baseline WACC for marker
    sale_price    : hydrogen sale price for reference line
    figsize       : figure size tuple
    """
    sns.set_style("whitegrid")
    fig, ax = plt.subplots(figsize=figsize)

    ax.plot(waccs * 100, saudi_lcohs, color=COLORS["saudi"],
            linewidth=2.5, label="Saudi Arabia", zorder=3)
    ax.plot(waccs * 100, us_lcohs, color=COLORS["us"],
            linewidth=2.5, label="United States", zorder=3)

    # Break-even reference
    ax.axhline(y=sale_price, color=COLORS["neutral"], linestyle="--",
               linewidth=1.2, alpha=0.7, label=f"Sale Price (${sale_price}/kg)")

    # Baseline marker
    ax.axvline(x=baseline_wacc * 100, color=COLORS["neutral"], linestyle=":",
               linewidth=1.2, alpha=0.5)
    ax.annotate(f"Baseline WACC\n{baseline_wacc*100:.0f}%",
                xy=(baseline_wacc * 100, min(min(saudi_lcohs), min(us_lcohs))),
                fontsize=9, color=COLORS["neutral"], ha="center",
                xytext=(0, -25), textcoords="offset points",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                          edgecolor=COLORS["neutral"], alpha=0.8))

    _apply_style(ax,
                 "Levelized Cost of Hydrogen vs WACC (Financing Sensitivity)",
                 "Weighted Average Cost of Capital (%)",
                 "LCOH ($/kg)")

    ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.2f"))
    fig.tight_layout()
    return fig, ax


# ======================================================================
# PLOT 3: Profit vs Demand Realization Factor
# ======================================================================

def plot_profit_vs_demand(
    demand_factors: np.ndarray,
    saudi_profits: np.ndarray,
    us_profits: np.ndarray,
    us_profits_no_subsidy: np.ndarray = None,
    figsize: tuple = (10, 6),
):
    """Plot annual profit as a function of demand realization factor.

    Parameters
    ----------
    demand_factors         : array of demand factors (0 to 1)
    saudi_profits          : Saudi profit values ($)
    us_profits             : US profit values (with subsidy) ($)
    us_profits_no_subsidy  : optional US profit without subsidy ($)
    figsize                : figure size tuple
    """
    sns.set_style("whitegrid")
    fig, ax = plt.subplots(figsize=figsize)

    # Convert to millions for readability
    ax.plot(demand_factors * 100, saudi_profits / 1e6, color=COLORS["saudi"],
            linewidth=2.5, marker="o", markersize=4, label="Saudi Arabia", zorder=3)
    ax.plot(demand_factors * 100, us_profits / 1e6, color=COLORS["us"],
            linewidth=2.5, marker="s", markersize=4,
            label="US (with $3/kg subsidy)", zorder=3)

    if us_profits_no_subsidy is not None:
        ax.plot(demand_factors * 100, us_profits_no_subsidy / 1e6,
                color=COLORS["us_subsidy"], linewidth=2, linestyle="--",
                marker="^", markersize=4,
                label="US (no subsidy)", zorder=3)

    # Break-even line
    ax.axhline(y=0, color=COLORS["neutral"], linestyle="-",
               linewidth=1.5, alpha=0.5)

    # Shade loss region
    y_min = ax.get_ylim()[0]
    ax.fill_between(demand_factors * 100, y_min, 0,
                    alpha=0.06, color=COLORS["loss"], zorder=1)
    ax.text(15, y_min * 0.3, "LOSS ZONE", fontsize=10, color=COLORS["loss"],
            alpha=0.5, fontweight="bold")

    _apply_style(ax,
                 "Annual Profit vs Demand Realization Factor",
                 "Demand Realization (%)",
                 "Annual Profit ($ Million)")

    ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f"${x:,.0f}M"))
    fig.tight_layout()
    return fig, ax


# ======================================================================
# PLOT 4: Monte Carlo Distribution
# ======================================================================

def plot_monte_carlo_lcoh(saudi_mc: pd.DataFrame, us_mc: pd.DataFrame, figsize=(10, 6)):
    """Plot Monte Carlo distributions for LCOH."""
    sns.set_style("whitegrid")
    fig, ax = plt.subplots(figsize=figsize)
    
    sns.kdeplot(data=saudi_mc['LCOH ($/kg)'], fill=True, color=COLORS["saudi"], label="Saudi Arabia", alpha=0.5, ax=ax)
    sns.kdeplot(data=us_mc['LCOH ($/kg)'], fill=True, color=COLORS["us"], label="United States", alpha=0.5, ax=ax)
    
    # Break-even reference
    ax.axvline(x=4.0, color=COLORS["neutral"], linestyle="--",
               linewidth=1.5, alpha=0.8, label="Sale Price ($4.00/kg)")
               
    _apply_style(ax,
                 "Probabilistic Distribution of LCOH",
                 "LCOH ($/kg)",
                 "Probability Density")
                 
    ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("$%.2f"))
    fig.tight_layout()
    return fig, ax

# ======================================================================
# PLOT 5: Stacked LCOH Breakdown Bar Chart
# ======================================================================

def plot_lcoh_breakdown_bar(saudi_comp: dict, us_comp: dict):
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    categories = ["Saudi Arabia", "United States"]
    
    capex = np.array([saudi_comp["capex"], us_comp["capex"]])
    opex = np.array([saudi_comp["opex"], us_comp["opex"]])
    elec = np.array([saudi_comp["elec"], us_comp["elec"]])
    export = np.array([saudi_comp["export"], us_comp["export"]])
    subsidy = np.array([saudi_comp["subsidy"], us_comp["subsidy"]])
    
    bar_width = 0.5
    
    bot_opex = capex
    bot_elec = bot_opex + opex
    bot_export = bot_elec + elec
    
    ax.bar(categories, capex, bar_width, label="CAPEX", color=COLORS["capex"], edgecolor="none")
    ax.bar(categories, opex, bar_width, bottom=bot_opex, label="OPEX", color=COLORS["opex"], edgecolor="none")
    ax.bar(categories, elec, bar_width, bottom=bot_elec, label="Electricity", color=COLORS["elec"], edgecolor="none")
    ax.bar(categories, export, bar_width, bottom=bot_export, label="Export", color=COLORS["export"], edgecolor="none")
    
    _apply_style(ax, "LCOH Cost Breakdown", "Region", "Cost ($/kg H₂)")
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.2f"))
    
    leg = ax.legend(bbox_to_anchor=(1.01, 1), loc='upper left', frameon=False, fontsize=9)
    for text in leg.get_texts(): text.set_color("#E2E8F0")
    
    fig.tight_layout()
    return fig, ax

# ======================================================================
# PLOT 6: Waterfall Chart for U.S. Policy Impact
# ======================================================================

def plot_waterfall_policy(raw_lcoh: float, export_cost: float, subsidy: float):
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    
    labels = ["Raw\nLCOH", "Add\nExport", "Subtotal\nDelivered", "IRA\nSubsidy", "Net\nCost"]
    values = [raw_lcoh, export_cost, 0, -subsidy, 0]
    
    subtotal = raw_lcoh + export_cost
    net = subtotal - subsidy
    
    starts = [0, raw_lcoh, 0, subtotal, 0]
    heights = [raw_lcoh, export_cost, subtotal, -subsidy, net]
    colors = [COLORS["neutral"], COLORS["export"], COLORS["capex"], COLORS["subsidy"], COLORS["saudi"]]
    
    x = np.arange(len(labels))
    bars = ax.bar(x, heights, bottom=starts, color=colors, edgecolor="white", width=0.6)
    
    for i, bar in enumerate(bars):
        yval = bar.get_y() + bar.get_height()
        label_y = yval + 0.1 if heights[i] >= 0 else yval - 0.2
        ax.text(bar.get_x() + bar.get_width() / 2, label_y, f"${heights[i]:.2f}", 
                ha='center', va='bottom' if heights[i] >= 0 else 'top', fontsize=10, fontweight='bold')
                
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.axhline(0, color="black", linewidth=1)
    
    # Ensure lower ylim gives space
    ax.set_ylim(-0.5, max(heights) + 1.0)
    _apply_style(ax, "U.S. Policy Waterfall", "Cost Stage", "Cost ($/kg H₂)")
    if ax.get_legend(): ax.get_legend().remove()
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.2f"))
    fig.tight_layout()
    return fig, ax

# ======================================================================
# PLOT 7: Competitiveness Bar
# ======================================================================

def plot_competitiveness_bar(sa_dict: dict, us_dict: dict):
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    
    labels = ["Saudi Delivered", "U.S. Raw Delivered", "U.S. Net (Subsidized)"]
    x = np.arange(len(labels))
    
    values = [sa_dict["raw"], us_dict["raw"], us_dict["net"]]
    bar_colors = [COLORS["saudi"], COLORS["neutral"], COLORS["profit"]]
    
    bars = ax.bar(x, values, width=0.6, color=bar_colors, edgecolor="white")
    
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    
    for bar in bars:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, yval + 0.05, f"${yval:.2f}", ha='center', fontsize=10, fontweight='bold')

    _apply_style(ax, "Competitiveness Overview", "Cost Scenario", "Delivered Cost ($/kg H₂)")
    if ax.get_legend(): ax.get_legend().remove()
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.2f"))
    fig.tight_layout()
    return fig, ax

# ======================================================================
# PLOT 8: Tornado Chart
# ======================================================================

def plot_tornado_sensitivity(base_value: float, impacts: dict):
    fig, ax = plt.subplots(figsize=(8, 6))
    
    labels = list(impacts.keys())
    lows = [impacts[k][0] for k in labels]
    highs = [impacts[k][1] for k in labels]
    
    y = np.arange(len(labels))
    
    ax.barh(y, lows, align='center', color=COLORS["profit"], label="-20% Parameter Scenario")
    ax.barh(y, highs, align='center', color=COLORS["loss"], label="+20% Parameter Scenario")
    
    ax.axvline(0, color='black', linewidth=1)
    
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    
    for i, (l, h) in enumerate(zip(lows, highs)):
        ax.text(l - 0.05 if l < 0 else l + 0.05, i, f"${base_value + l:.2f}", 
                va='center', ha='right' if l < 0 else 'left', fontsize=9)
        ax.text(h - 0.05 if h < 0 else h + 0.05, i, f"${base_value + h:.2f}", 
                va='center', ha='right' if h < 0 else 'left', fontsize=9)

    ax.set_xlabel("Change in LCOH ($/kg)")
    ax.set_title(f"Sensitivity Tornado (Base LCOH: ${base_value:.2f})", fontsize=14, fontweight="bold", pad=12)
    ax.legend(loc='lower right')
    ax.grid(True, alpha=0.3, color=COLORS["grid"], axis="x")
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig, ax

# ======================================================================
# PLOT 9: Annual Cost Donut Charts
# ======================================================================

def plot_annual_cost_shares_bar(saudi_comp: dict, us_comp: dict):
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    
    labels = ["Saudi Arabia", "United States"]
    
    def get_pcts(comp):
        tot = comp["capex"] + comp["opex"] + comp["elec"] + comp["export"]
        return np.array([comp["capex"]/tot, comp["opex"]/tot, comp["elec"]/tot, comp["export"]/tot]) * 100
        
    sa_p = get_pcts(saudi_comp)
    us_p = get_pcts(us_comp)
    
    capex = np.array([sa_p[0], us_p[0]])
    opex = np.array([sa_p[1], us_p[1]])
    elec = np.array([sa_p[2], us_p[2]])
    export = np.array([sa_p[3], us_p[3]])
    
    width = 0.5
    
    bot_opex = capex
    bot_elec = bot_opex + opex
    bot_export = bot_elec + elec
    
    ax.barh(labels, capex, width, label="CAPEX", color=COLORS["capex"], edgecolor="none")
    ax.barh(labels, opex, width, left=bot_opex, label="OPEX", color=COLORS["opex"], edgecolor="none")
    ax.barh(labels, elec, width, left=bot_elec, label="Electricity", color=COLORS["elec"], edgecolor="none")
    ax.barh(labels, export, width, left=bot_export, label="Export", color=COLORS["export"], edgecolor="none")
    
    for i, (c, o, e, ex) in enumerate(zip(capex, opex, elec, export)):
        if c > 4: ax.text(c/2, i, f"{c:.1f}%", ha='center', va='center', color='white', fontweight='bold', fontsize=9)
        if o > 4: ax.text(c + o/2, i, f"{o:.1f}%", ha='center', va='center', color='white', fontweight='bold', fontsize=9)
        if e > 4: ax.text(c + o + e/2, i, f"{e:.1f}%", ha='center', va='center', color='white', fontweight='bold', fontsize=9)
        if ex > 4: ax.text(c + o + e + ex/2, i, f"{ex:.1f}%", ha='center', va='center', color='white', fontweight='bold', fontsize=9)

    _apply_style(ax, "Annual Cost Shares", "Share of Total Cost (%)", "")
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    
    leg = ax.legend(bbox_to_anchor=(0.5, -0.2), loc='upper center', ncol=4, frameon=False, fontsize=9)
    for text in leg.get_texts(): text.set_color("#E2E8F0")
    
    fig.tight_layout()
    return fig, ax

