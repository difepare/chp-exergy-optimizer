import sys
import os
import streamlit as st
import plotly.graph_objects as go

sys.path.append(os.path.join(os.path.dirname(__file__), "src"))
from brayton import simulate_brayton_cycle
from rankine import simulate_rankine_chp
from finance import evaluate_chp_economics

st.set_page_config(page_title="CHP & Combined Cycle Exergy Auditor", layout="wide")

st.title("🏭 Combined Cycle & CHP Exergy + Financial Auditor")
st.markdown(
    "First & Second Law thermodynamic modeling (`CoolProp`) for industrial cogeneration (**Brayton + HRSG + Extraction Steam Turbine**) "
    "linked to B2B fuel savings, emissions, and CAPEX payback."
)

# --- SIDEBAR PARAMETERS ---
st.sidebar.header("🔥 Gas Turbine (Brayton)")
m_dot_air = st.sidebar.slider("Air Mass Flow Rate (kg/s)", 15.0, 100.0, 40.0, step=5.0)
rp = st.sidebar.slider("Compressor Pressure Ratio", 8.0, 22.0, 12.0, step=1.0)
tit_c = st.sidebar.slider("Turbine Inlet Temp - TIT (°C)", 950.0, 1400.0, 1150.0, step=25.0)

st.sidebar.header("💨 Steam Cycle & Process (HRSG)")
p_boiler = st.sidebar.slider("HRSG Steam Pressure (bar)", 20.0, 80.0, 40.0, step=5.0)
t_steam = st.sidebar.slider("Superheated Steam Temp (°C)", 350.0, 540.0, 450.0, step=10.0)
proc_frac = st.sidebar.slider("Process Steam Extraction (%)", 0, 100, 60, step=5) / 100.0

st.sidebar.header("💰 B2B Financial Assumptions")
op_hours = st.sidebar.slider("Annual Operating Hours", 4000, 8760, 8000, step=250)
elec_price = st.sidebar.slider("Industrial Grid Electricity ($/MWh)", 40.0, 180.0, 95.0, step=5.0)
gas_price = st.sidebar.slider("Natural Gas Price ($/MMBtu)", 2.0, 12.0, 4.5, step=0.25)
capex_kw = st.sidebar.slider("Installed CHP CAPEX ($/kW)", 900, 2200, 1350, step=50)

# --- RUN MODELS ---
gt = simulate_brayton_cycle(m_dot_air=m_dot_air, pressure_ratio=rp, tit_c=tit_c)
st_res = simulate_rankine_chp(
    m_dot_gas=gt["m_dot_gas"],
    t4_exhaust_c=gt["t4_exhaust_c"],
    p_boiler_bar=p_boiler,
    t_steam_c=t_steam,
    process_fraction=proc_frac
)
fin = evaluate_chp_economics(
    gt, st_res,
    operating_hours=op_hours,
    elec_price_mwh=elec_price,
    gas_price_mmbtu=gas_price,
    capex_per_kw=capex_kw
)

# --- ROW 1: THERMODYNAMIC & EXERGY KPIS ---
st.subheader("⚡ Thermodynamic & Second-Law (Exergy) Performance")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Net Electrical Output", f"{fin['w_total_mw']:.2f} MW", f"GT: {gt['w_net_gt_mw']:.1f} MW | ST: {st_res['w_net_st_mw']:.1f} MW")
c2.metric("Industrial Process Heat", f"{fin['q_steam_mw']:.2f} MW_th", f"{st_res['m_proc_tph']:.1f} tonnes/hr steam")
c3.metric("1st Law CHP Efficiency", f"{fin['eta_first_law']:.1f}%", f"GT Exhaust: {gt['t4_exhaust_c']:.0f} °C")
c4.metric("2nd Law Exergy Efficiency", f"{fin['eta_second_law']:.1f}%", f"Useful Exergy: {fin['ex_useful_mw']:.2f} MW")

# --- ROW 2: FINANCIAL KPIS ---
st.subheader("💵 B2B Financial & Carbon Impact")
f1, f2, f3, f4 = st.columns(4)
f1.metric("Annual OPEX Savings", f"${fin['annual_savings_usd']:,.0f} USD")
f2.metric("Total Installed CAPEX", f"${fin['total_capex_usd']/1e6:,.2f} M USD", f"${capex_kw}/kW")
f3.metric("Simple Payback Period", f"{fin['simple_payback_yrs']:.2f} yrs")
f4.metric("Annual CO₂ Reduction", f"{fin['co2_reduction_tons']:,.0f} tonnes/yr")

st.divider()

# --- CHARTS: EXERGY SANKEY & IRREVERSIBILITY BREAKDOWN ---
col_left, col_right = st.columns([3, 2])

with col_left:
    st.subheader("1. Plant Exergy Flow Diagram (Sankey - MW)")
    ex_fuel = gt["ex_fuel_mw"]
    ex_comb_loss = gt["ex_dest_comb_mw"]
    ex_gt_power = gt["w_net_gt_mw"]
    ex_gt_loss = gt["ex_dest_comp_mw"] + gt["ex_dest_turb_mw"]
    ex_exhaust = gt["ex_exhaust_mw"]

    ex_st_power = st_res["w_net_st_mw"]
    ex_proc = st_res["ex_process_mw"]
    ex_hrsg_cond_loss = max(0.0, ex_exhaust - ex_st_power - ex_proc - st_res["ex_dest_st_mw"])
    ex_st_loss = st_res["ex_dest_st_mw"]

    labels = [
        "Fuel Chemical Exergy",          # 0
        "Gas Turbine & Combustor",       # 1
        "Combustor Irreversibility",     # 2
        "GT Net Power (MW)",             # 3
        "GT Mechanical/Aero Loss",       # 4
        "GT Exhaust Gas Exergy",         # 5
        "HRSG & Steam Turbine",          # 6
        "ST Net Power (MW)",             # 7
        "Process Steam Exergy",          # 8
        "HRSG/Condenser Losses"          # 9
    ]

    source = [0, 1, 1, 1, 1, 5, 6, 6, 6]
    target = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    values = [
        ex_fuel,
        ex_comb_loss,
        ex_gt_power,
        ex_gt_loss,
        ex_exhaust,
        ex_exhaust,
        ex_st_power,
        ex_proc,
        ex_hrsg_cond_loss + ex_st_loss
    ]

    fig_sankey = go.Figure(data=[go.Sankey(
        node=dict(
            pad=18, thickness=20,
            line=dict(color="black", width=0.5),
            label=labels,
            color=["#333333", "#1f77b4", "#d62728", "#2ca02c", "#ff7f0e", "#9467bd", "#17becf", "#2ca02c", "#1f77b4", "#d62728"]
        ),
        link=dict(source=source, target=target, value=values)
    )])
    fig_sankey.update_layout(height=430, margin=dict(l=10, r=10, t=20, b=20))
    st.plotly_chart(fig_sankey, use_container_width=True)

with col_right:
    st.subheader("2. Exergy Destruction by Component (MW)")
    components = ["Combustion Chamber", "HRSG & Condenser", "GT Comp. & Turbine", "Steam Turbine"]
    losses = [
        gt["ex_dest_comb_mw"],
        max(0.0, ex_exhaust - ex_st_power - ex_proc - st_res["ex_dest_st_mw"]),
        gt["ex_dest_comp_mw"] + gt["ex_dest_turb_mw"],
        st_res["ex_dest_st_mw"]
    ]
    fig_bar = go.Figure(go.Bar(
        x=losses, y=components, orientation="h",
        marker_color=["#d62728", "#ff7f0e", "#9467bd", "#8c564b"],
        text=[f"{v:.2f} MW" for v in losses], textposition="auto"
    ))
    fig_bar.update_layout(
        xaxis_title="Exergy Destroyed (MW)",
        height=430,
        yaxis=dict(autorange="reversed"),
        margin=dict(l=10, r=10, t=20, b=20)
    )
    st.plotly_chart(fig_bar, use_container_width=True)
