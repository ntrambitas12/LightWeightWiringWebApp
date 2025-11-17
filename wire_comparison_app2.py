import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import base64
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="CNT vs Copper Wire Comparison",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.0rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .metric-card-copper {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1.0rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .savings-highlight {
        font-size: 1.6rem;
        font-weight: 700;
        color: #00ff00;
        text-align: center;
        padding: 0.8rem;
        background: rgba(0, 255, 0, 0.1);
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

def set_bg_local(image_path: str):
    img_bytes = Path(image_path).read_bytes()
    encoded = base64.b64encode(img_bytes).decode()
    st.markdown(f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-position: center center;
            background-attachment: fixed;
        }}
        .block-container {{
            background: rgba(255,255,255,0.85);
            border-radius: 12px;
            padding: 1rem 2rem;
        }}
        </style>
    """, unsafe_allow_html=True)

# Call this once near the top of app (after set_page_config)
set_bg_local("airplane_bg.jpg")

# Transparent containers and sidebar style
st.markdown("""
    <style>
    /* White background for the whole app */
    .stApp { background: #ffffff !important; }
    .stApp::before { display: none !important; }

    /* Solid white content container */
    .block-container {
        background: #ffffff !important;
        border-radius: 12px;
        padding: 1rem 2rem;
        position: relative;
        z-index: 1;
    }

    /* Tabs on white */
    .stTabs [data-baseweb="tab-panel"] { background: #ffffff !important; }

    /* Metrics and charts on white */
    .stMetric { background: transparent !important; }
    div[data-testid="stPlotlyChart"] { background: #ffffff !important; }
    </style>
""", unsafe_allow_html=True)


# Dark sidebar and widget theming
st.markdown("""
    <style>
    :root {
        --sb-bg: #0f172a;
        --sb-text: #e2e8f0;
        --sb-muted: #94a3b8; 
        --sb-accent: #38bdf8;
        --sb-field: #111827;
        --sb-border: rgba(148,163,184,0.25);
    }

    section[data-testid="stSidebar"] {
        background: var(--sb-bg) !important;
        color: var(--sb-text) !important;
    }

    section[data-testid="stSidebar"] .stSelectbox,
    section[data-testid="stSidebar"] .stNumberInput,
    section[data-testid="stSidebar"] .stSlider,
    section[data-testid="stSidebar"] .stTextInput,
    section[data-testid="stSidebar"] .stMultiSelect,
    section[data-testid="stSidebar"] .stDateInput,
    section[data-testid="stSidebar"] .stTimeInput {
        background: var(--sb-bg) !important;
        color: var(--sb-text) !important;
        border-radius: 8px;
    }

    section[data-testid="stSidebar"] .stSlider > div > div { background: var(--sb-bg) !important; }
    section[data-testid="stSidebar"] label, 
    section[data-testid="stSidebar"] [data-baseweb="slider"] { color: var(--sb-text) !important; }
    section[data-testid="stSidebar"] [data-baseweb="slider"] .rc-slider-rail { background-color: rgba(226,232,240,0.18) !important; }
    section[data-testid="stSidebar"] [data-baseweb="slider"] .rc-slider-track { background-color: var(--sb-accent) !important; }
    section[data-testid="stSidebar"] [data-baseweb="slider"] .rc-slider-handle {
        border: 2px solid var(--sb-accent) !important;
        background-color: var(--sb-field) !important;
        box-shadow: 0 0 0 2px rgba(56,189,248,0.25) !important;
    }

    section[data-testid="stSidebar"] input, 
    section[data-testid="stSidebar"] select, 
    section[data-testid="stSidebar"] textarea {
        background: var(--sb-field) !important;
        color: var(--sb-text) !important;
        border: 1px solid var(--sb-border) !important;
        border-radius: 8px !important;
    }
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] .stCaption, 
    section[data-testid="stSidebar"] .stCheckbox { color: var(--sb-muted) !important; }
    </style>
""", unsafe_allow_html=True)

# ----------------- Core calculations -----------------
def get_wire_properties(gauge_cnt, gauge_cu, copper_plating_percent=0):
    # AWG conversions
    diameter1_mm = 0.127 * (92 ** ((36 - gauge_cu) / 39))
    area1_mm2 = np.pi * (diameter1_mm / 2) ** 2
    area1_cm2 = area1_mm2 / 100

    diameter2_mm = 0.127 * (92 ** ((36 - gauge_cnt) / 39))
    area2_mm2 = np.pi * (diameter2_mm / 2) ** 2
    area2_cm2 = area2_mm2 / 100

    # Base properties
    cnt_density = 1.3
    cnt_conductivity = 4.6e5
    cnt_breaking_strain = 0.30
    cnt_tensile_strength = 63

    cu_density = 8.96
    cu_conductivity = 5.96e5
    cu_breaking_strain = 0.20
    cu_tensile_strength = 0.22

    # Plating mixing rules (CNT)
    plating_factor = copper_plating_percent / 100.0
    cnt_mixed_density = cnt_density * (1 - plating_factor) + cu_density * plating_factor
    cnt_mixed_conductivity = cnt_conductivity * (1 - plating_factor * 0.3) + cu_conductivity * plating_factor
    cnt_mixed_strain = cnt_breaking_strain * (1 - plating_factor * 0.2)
    cnt_mixed_strength = cnt_tensile_strength * (1 - plating_factor * 0.1)

    # Reference length for per-1000 ft basis
    length_m = 304.8  # 1000 ft in meters
    length_cm = length_m * 100

    # Weight per 1000 ft
    cnt_weight_kg = (area2_cm2 * length_cm * cnt_mixed_density) / 1000
    cu_weight_kg = (area1_cm2 * length_cm * cu_density) / 1000

    # Ampacity (simplified)
    cnt_max_amps = area2_cm2 * 700 * (cnt_mixed_conductivity / cu_conductivity)
    cu_max_amps = area1_cm2 * 700

    # Resistivity and resistance (per 1000 ft)
    cnt_resistivity = 1 / cnt_mixed_conductivity
    cu_resistivity = 1 / cu_conductivity
    cnt_resistance = cnt_resistivity * (length_cm / area2_cm2)
    cu_resistance = cu_resistivity * (length_cm / area1_cm2)

    # Bendability score
    cnt_bendability = min(100, cnt_mixed_strain * 333 + (1 / diameter2_mm) * 20)
    cu_bendability = min(100, cu_breaking_strain * 333 + (1 / diameter1_mm) * 20)

    return {
        'cnt': {
            'weight_kg_per_1000ft': cnt_weight_kg,
            'max_amperage': cnt_max_amps,
            'conductivity': cnt_mixed_conductivity,
            'resistivity': cnt_resistivity,
            'resistance_per_1000ft': cnt_resistance,
            'bendability_score': cnt_bendability,
            'breaking_strain': cnt_mixed_strain,
            'tensile_strength_gpa': cnt_mixed_strength,
            'diameter_mm': diameter2_mm,
            'area_mm2': area2_mm2
        },
        'copper': {
            'weight_kg_per_1000ft': cu_weight_kg,
            'max_amperage': cu_max_amps,
            'conductivity': cu_conductivity,
            'resistivity': cu_resistivity,
            'resistance_per_1000ft': cu_resistance,
            'bendability_score': cu_bendability,
            'breaking_strain': cu_breaking_strain,
            'tensile_strength_gpa': cu_tensile_strength,
            'diameter_mm': diameter1_mm,
            'area_mm2': area1_mm2
        }
    }

def calculate_aircraft_savings(cnt_weight, cu_weight, total_wire_length_ft=50000):
    weight_diff_per_1000ft = cu_weight - cnt_weight
    total_savings_kg = (total_wire_length_ft / 1000) * weight_diff_per_1000ft
    total_savings_lbs = total_savings_kg * 2.20462
    savings_percent = (weight_diff_per_1000ft / cu_weight) * 100 if cu_weight > 0 else 0.0
    return {
        'total_savings_kg': total_savings_kg,
        'total_savings_lbs': total_savings_lbs,
        'savings_percent': savings_percent
    }

# Main header
st.markdown('<h1 class="main-header">⚡ Carbon Nanotube vs Copper Wire Comparison</h1>', unsafe_allow_html=True)

# Sidebar controls
st.sidebar.header("🛠️ Wire Configuration")

gauge_cnt = st.sidebar.slider("CNT Wire Gauge (AWG)", min_value=0, max_value=40, value=12,
                              help="Lower numbers = thicker wire (0 = very thick, 40 = very thin)")
gauge_cu = st.sidebar.slider("Copper Wire Gauge (AWG)", min_value=0, max_value=40, value=12,
                             help="Lower numbers = thicker wire (0 = very thick, 40 = very thin)")
copper_plating = st.sidebar.slider("Copper Plating (%)", min_value=0, max_value=100, value=0,
                                   help="Percentage of copper coating on CNT wire")
total_wire_length = st.sidebar.number_input("Total Wire Length (feet)", min_value=1000, max_value=1_000_000,
                                            value=50_000, step=1000, help="Estimated total wire length in aircraft")
operating_current = st.sidebar.number_input("Operating Current (A)", min_value=0.0, max_value=1000.0,
                                            value=100.0, step=10.0, help="Current for power loss and voltage drop calculations")
supply_voltage = st.sidebar.number_input("Supply Voltage (V)", min_value=0.0, max_value=1000.0,
                                         value=115.0, step=5.0, help="Optional: used to show percent power loss relative to supply power")

# NEW: variable reference length for electrical calcs
electrical_ref_length_ft = st.sidebar.number_input(
    "Reference Length for Electrical Calcs (ft)",
    min_value=1, max_value=1_000, value=100, step=10,
    help="Used for voltage drop and power loss calculations (scales linearly with length)."
)

# Cost by weight
st.sidebar.header("💲 Cost Inputs (by Weight)")
cost_weight_unit = st.sidebar.selectbox("Cost Basis (by weight)", options=["$/kg", "$/lb"], index=0,
                                        help="Enter material cost by weight; cost scales with wire size")
cnt_cost_per_weight = st.sidebar.number_input(f"CNT Cost ({cost_weight_unit})", min_value=0.0, value=565.7, step=10.0)
cu_cost_per_weight = st.sidebar.number_input(f"Copper Cost ({cost_weight_unit})", min_value=0.0, value=12.0, step=1.0)

# Normalize to $/kg internally
lb_to_kg = 0.45359237
if cost_weight_unit == "$/lb":
    cnt_cost_per_kg = cnt_cost_per_weight / lb_to_kg
    cu_cost_per_kg = cu_cost_per_weight / lb_to_kg
else:
    cnt_cost_per_kg = cnt_cost_per_weight
    cu_cost_per_kg = cu_cost_per_weight

# Monetize weight saved
st.sidebar.header("💡 Value of Weight Saved")
value_of_weight_per_lb = st.sidebar.number_input(
    "Value of weight saved ($/lb)",
    min_value=0.0, value=200.0, step=10.0,
    help="Translate each lb saved into dollars (e.g., structural value, payload, maintenance, or energy benefits)."
)
show_weight_value_sensitivity = st.sidebar.checkbox("Show break-even $/lb sensitivity", value=True)

# Fuel savings heuristic
st.sidebar.header("⛽ Fuel Savings Model (Heuristic)")
use_fixed_three_percent = st.sidebar.checkbox(
    "Use fixed 3.0% fuel saved per 1% weight saved", value=True,
    help="Uncheck to enter a custom coefficient"
)
fuel_sensitivity_coeff = 3.0 if use_fixed_three_percent else st.sidebar.number_input(
    "Fuel sensitivity (% fuel saved per 1% weight saved)",
    min_value=0.0, max_value=10.0, value=3.0, step=0.1,
    help="Heuristic. 3.0 means 3% fuel saved for each 1% weight saved."
)
fuel_per_flight = st.sidebar.number_input("Baseline fuel per flight", min_value=0.0, value=8000.0, step=100.0,
                                          help="Fuel used per typical mission")
fuel_per_flight_unit = st.sidebar.selectbox("Fuel per flight unit", ["kg", "gal"], index=0)
flights_per_year = st.sidebar.number_input("Flights per year", min_value=0, value=200, step=50)
years = st.sidebar.number_input("Years in service (analysis horizon)", min_value=1, value=10, step=1)
fuel_price_basis = st.sidebar.selectbox("Fuel price basis", ["$/kg", "$/gal"], index=1)
fuel_price_input = st.sidebar.number_input(f"Fuel price ({fuel_price_basis})",
                                           min_value=0.0, value=3.00 if fuel_price_basis == "$/gal" else 0.90,
                                           step=0.05)

# Normalize fuel units
JET_A_KG_PER_GAL = 3.03  # approx; refine as needed
fuel_per_flight_kg = fuel_per_flight if fuel_per_flight_unit == "kg" else fuel_per_flight * JET_A_KG_PER_GAL
fuel_price_per_kg = fuel_price_input if fuel_price_basis == "$/kg" else fuel_price_input / JET_A_KG_PER_GAL

# Calculate properties
props = get_wire_properties(gauge_cnt, gauge_cu, copper_plating)
props_cnt = props['cnt']
props_cu = props['copper']

# Electrical: scale to selected reference length
cnt_R_1000ft = props_cnt['resistance_per_1000ft']
cu_R_1000ft  = props_cu['resistance_per_1000ft']
length_scale = electrical_ref_length_ft / 1000.0
cnt_R_len = cnt_R_1000ft * length_scale
cu_R_len  = cu_R_1000ft  * length_scale

cnt_power_loss_W = (operating_current ** 2) * cnt_R_len
cu_power_loss_W  = (operating_current ** 2) * cu_R_len
cnt_vdrop_V = operating_current * cnt_R_len
cu_vdrop_V  = operating_current * cu_R_len

input_power_W = operating_current * supply_voltage if supply_voltage > 0 else None
cnt_loss_pct = (cnt_power_loss_W / input_power_W * 100) if input_power_W else None
cu_loss_pct = (cu_power_loss_W / input_power_W * 100) if input_power_W else None

# Weight savings
savings = calculate_aircraft_savings(
    props_cnt['weight_kg_per_1000ft'],
    props_cu['weight_kg_per_1000ft'],
    total_wire_length
)

# Cost from weight (per 1000 ft basis remains correct)
cnt_w_kg_1000 = props_cnt['weight_kg_per_1000ft']
cu_w_kg_1000 = props_cu['weight_kg_per_1000ft']
cnt_cost_per_1000ft = cnt_w_kg_1000 * cnt_cost_per_kg
cu_cost_per_1000ft = cu_w_kg_1000 * cu_cost_per_kg
cnt_cost_per_ft = cnt_cost_per_1000ft / 1000.0
cu_cost_per_ft = cu_cost_per_1000ft / 1000.0

total_wire_length_cnt = total_wire_length
total_wire_length_cu = total_wire_length
cnt_total_cost = cnt_cost_per_1000ft * (total_wire_length_cnt / 1000.0)
cu_total_cost = cu_cost_per_1000ft * (total_wire_length_cu / 1000.0)
cost_diff_1000 = cu_cost_per_1000ft - cnt_cost_per_1000ft
cost_diff_total = cu_total_cost - cnt_total_cost

# Fuel heuristic calculations
percent_weight_reduction = max(0.0, savings["savings_percent"])
percent_fuel_reduction = fuel_sensitivity_coeff * .01 * percent_weight_reduction
baseline_fuel_kg = fuel_per_flight_kg * flights_per_year * years
fuel_saved_kg = baseline_fuel_kg * (percent_fuel_reduction / 100.0)
fuel_saved_gal = fuel_saved_kg / JET_A_KG_PER_GAL
fuel_cost_saved_total = fuel_saved_kg * fuel_price_per_kg

# Tabs (added "All Details")
tab_overview, tab_elec, tab_weight_cost, tab_fuel, tab_all = st.tabs(
    ["Overview", "Electrical", "Weight & Cost", "Fuel & Payback", "All Details"]
)

# ===================== Overview Tab =====================
with tab_overview:
    # KPI tiles
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Total Weight Saved", f"{savings['total_savings_kg']:.1f} kg", f"{savings['savings_percent']:.1f}%")
    kpi2.metric("Fuel Saved (horizon)", f"{fuel_saved_kg:,.0f} kg", f"${fuel_cost_saved_total:,.0f}")
    kpi3.metric(f"Power Loss Δ (@ {electrical_ref_length_ft} ft)", f"{(cu_power_loss_W - cnt_power_loss_W):.1f} W")
    kpi4.metric("Cost Δ (total)", f"${cost_diff_total:,.0f}")
    st.caption(f"Electrical KPIs computed for {electrical_ref_length_ft} ft")

    st.markdown(f'<div class="savings-highlight">{savings["total_savings_kg"]:.1f} kg saved<br>${fuel_cost_saved_total:,.0f} fuel cost saved (horizon)</div>', unsafe_allow_html=True)
    st.markdown("---")

    # Enhanced bar chart with dynamic labels for electrical metrics
    metrics_data = {
        'Metric': [
            'Weight\n(kg/1000ft)',
            'Max Amperage\n(A)',
            'Conductivity\n(×10^5 S/cm)',
            'Bendability\n(Score)',
            'Breaking Strain\n(%)',
            f'Power Loss @ I\n(W/{electrical_ref_length_ft}ft)',
            f'Voltage Drop @ I\n(V/{electrical_ref_length_ft}ft)',
            'Cost\n($/1000ft, weight-based)'
        ],
        'CNT Wire': [
            props_cnt['weight_kg_per_1000ft'],
            props_cnt['max_amperage'],
            props_cnt['conductivity'] / 1e5,
            props_cnt['bendability_score'],
            props_cnt['breaking_strain'] * 100,
            cnt_power_loss_W,
            cnt_vdrop_V,
            cnt_cost_per_1000ft
        ],
        'Copper Wire': [
            props_cu['weight_kg_per_1000ft'],
            props_cu['max_amperage'],
            props_cu['conductivity'] / 1e5,
            props_cu['bendability_score'],
            props_cu['breaking_strain'] * 100,
            cu_power_loss_W,
            cu_vdrop_V,
            cu_cost_per_1000ft
        ]
    }
    df = pd.DataFrame(metrics_data)
    df_melted = df.melt(id_vars='Metric', var_name='Wire Type', value_name='Value')
    fig_bar = px.bar(
        df_melted, x='Metric', y='Value', color='Wire Type', barmode='group',
        title='Side-by-side Comparison',
        color_discrete_map={'CNT Wire': '#667eea', 'Copper Wire': '#f5576c'}
    )
    fig_bar.update_layout(height=420, showlegend=True)
    fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_bar, use_container_width=True)

    # Improved radar chart
    categories = ['Weight (lower=better)', 'Amperage', 'Conductivity', 'Bendability', 'Breaking Strain']
    max_weight = max(props_cnt['weight_kg_per_1000ft'], props_cu['weight_kg_per_1000ft'])
    cnt_values = [
        max(0, 100 - (props_cnt['weight_kg_per_1000ft'] / max_weight) * 100),
        min(100, (props_cnt['max_amperage'] / max(props_cnt['max_amperage'], props_cu['max_amperage'])) * 100),
        min(100, (props_cnt['conductivity'] / max(props_cnt['conductivity'], props_cu['conductivity'])) * 100),
        props_cnt['bendability_score'],
        min(100, props_cnt['breaking_strain'] * 333)
    ]
    cu_values = [
        max(0, 100 - (props_cu['weight_kg_per_1000ft'] / max_weight) * 100),
        min(100, (props_cu['max_amperage'] / max(props_cnt['max_amperage'], props_cu['max_amperage'])) * 100),
        min(100, (props_cu['conductivity'] / max(props_cnt['conductivity'], props_cu['conductivity'])) * 100),
        props_cu['bendability_score'],
        min(100, props_cu['breaking_strain'] * 333)
    ]
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(r=cnt_values, theta=categories, fill='toself', name='CNT Wire', line_color='#667eea'))
    fig_radar.add_trace(go.Scatterpolar(r=cu_values, theta=categories, fill='toself', name='Copper Wire', line_color='#f5576c'))
    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), showlegend=True, height=420, title="Normalized Properties Comparison")
    fig_radar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_radar, use_container_width=True)

# ===================== Electrical Tab =====================
with tab_elec:
    st.subheader("Electrical Performance Sensitivity")

    gauges = list(range(0, 41))
    sweep_cnt_power = []
    sweep_cu_power = []
    sweep_cnt_vdrop = []
    sweep_cu_vdrop = []

    # Sweep both materials across AWG; plating held constant for CNT
    for g in gauges:
        p = get_wire_properties(g, g, copper_plating)
        cnt_R1000 = p['cnt']['resistance_per_1000ft']
        cu_R1000  = p['copper']['resistance_per_1000ft']
        Rscale = electrical_ref_length_ft / 1000.0
        cnt_RL = cnt_R1000 * Rscale
        cu_RL  = cu_R1000  * Rscale
        sweep_cnt_power.append((g, (operating_current ** 2) * cnt_RL))
        sweep_cu_power.append((g, (operating_current ** 2) * cu_RL))
        sweep_cnt_vdrop.append((g, operating_current * cnt_RL))
        sweep_cu_vdrop.append((g, operating_current * cu_RL))

    sweep_df = pd.DataFrame({
        'AWG': gauges,
        f'CNT Power Loss (W/{electrical_ref_length_ft}ft)': [x[1] for x in sweep_cnt_power],
        f'Copper Power Loss (W/{electrical_ref_length_ft}ft)': [x[1] for x in sweep_cu_power],
        f'CNT Vdrop (V/{electrical_ref_length_ft}ft)': [x[1] for x in sweep_cnt_vdrop],
        f'Copper Vdrop (V/{electrical_ref_length_ft}ft)': [x[1] for x in sweep_cu_vdrop],
    })

    fig_pl = px.line(
        sweep_df, x='AWG',
        y=[f'CNT Power Loss (W/{electrical_ref_length_ft}ft)', f'Copper Power Loss (W/{electrical_ref_length_ft}ft)'],
        title=f'Power Loss vs AWG (for {electrical_ref_length_ft} ft)',
        color_discrete_map={f'CNT Power Loss (W/{electrical_ref_length_ft}ft)': '#667eea',
                            f'Copper Power Loss (W/{electrical_ref_length_ft}ft)': '#f5576c'}
    )
    fig_pl.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')

    fig_vd = px.line(
        sweep_df, x='AWG',
        y=[f'CNT Vdrop (V/{electrical_ref_length_ft}ft)', f'Copper Vdrop (V/{electrical_ref_length_ft}ft)'],
        title=f'Voltage Drop vs AWG (for {electrical_ref_length_ft} ft)',
        color_discrete_map={f'CNT Vdrop (V/{electrical_ref_length_ft}ft)': '#667eea',
                            f'Copper Vdrop (V/{electrical_ref_length_ft}ft)': '#f5576c'}
    )
    fig_vd.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')

    st.plotly_chart(fig_pl, use_container_width=True)
    st.plotly_chart(fig_vd, use_container_width=True)

    # Card-style current settings
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown(f"### CNT @ AWG {gauge_cnt}")
        st.write(f"Power Loss: {cnt_power_loss_W:.2f} W / {electrical_ref_length_ft} ft | "
                 f"Vdrop: {cnt_vdrop_V:.3f} V / {electrical_ref_length_ft} ft")
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="metric-card-copper">', unsafe_allow_html=True)
        st.markdown(f"### Copper @ AWG {gauge_cu}")
        st.write(f"Power Loss: {cu_power_loss_W:.2f} W / {electrical_ref_length_ft} ft | "
                 f"Vdrop: {cu_vdrop_V:.3f} V / {electrical_ref_length_ft} ft")
        st.markdown('</div>', unsafe_allow_html=True)

# ===================== Weight & Cost Tab =====================
with tab_weight_cost:
    st.subheader("Weight and Cost Overview")

    # KPI: $ per lb saved
    lbs_saved = savings['total_savings_lbs']
    delta_cost_total = cnt_total_cost - cu_total_cost  # positive if CNT more expensive
    if lbs_saved != 0:
        kpi = delta_cost_total / lbs_saved
        st.metric("Incremental $ per lb saved", f"${kpi:,.2f}/lb", "higher" if kpi > 0 else "lower")
    
    incremental_acq_cost = max(0.0, cnt_total_cost - cu_total_cost)

    # Monetize weight saved
    value_of_weight_per_lb = value_of_weight_per_lb  # variable already defined in sidebar
    monetized_weight_value = lbs_saved * value_of_weight_per_lb
    net_value = monetized_weight_value - incremental_acq_cost
    break_even_dollars_per_lb = (incremental_acq_cost / lbs_saved) if lbs_saved > 0 else None

    kpiA, kpiB, kpiC = st.columns(3)
    kpiA.metric("Weight Saved", f"{lbs_saved:,.0f} lb")
    kpiB.metric("Monetized Weight Value", f"${monetized_weight_value:,.0f}")
    kpiC.metric("Net Value (Monetized − Incremental Cost)", f"${net_value:,.0f}",
                "positive" if net_value >= 0 else "negative")

    summary_df = pd.DataFrame({
        "Metric": [
            "Incremental acquisition cost (CNT − Cu)",
            "Weight saved (lb)",
            "Value of weight ($/lb)",
            "Monetized weight value ($)",
            "Net value ($)",
            "Break-even $/lb"
        ],
        "Value": [
            incremental_acq_cost,
            lbs_saved,
            value_of_weight_per_lb,
            monetized_weight_value,
            net_value,
            break_even_dollars_per_lb if break_even_dollars_per_lb is not None else float("nan")
        ]
    })
    st.dataframe(summary_df)

    cost_df = pd.DataFrame({
        'Item': ['CNT Total Cost', 'Copper Total Cost'],
        'Cost ($)': [cnt_total_cost, cu_total_cost]
    })
    fig_cost = px.bar(
        cost_df, x='Item', y='Cost ($)', color='Item', title='Total Cost Comparison',
        color_discrete_map={'CNT Total Cost': '#667eea', 'Copper Total Cost': '#f5576c'}
    )
    fig_cost.update_layout(height=420, showlegend=False)
    fig_cost.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_cost, use_container_width=True)

    weight_df = pd.DataFrame({
        'Wire Type': ['CNT', 'Copper'],
        'kg per 1000ft': [props_cnt['weight_kg_per_1000ft'], props_cu['weight_kg_per_1000ft']]
    })
    fig_w = px.bar(
        weight_df, x='Wire Type', y='kg per 1000ft', color='Wire Type', title='Weight per 1000 ft',
        color_discrete_map={'CNT': '#667eea', 'Copper': '#f5576c'}
    )
    fig_w.update_layout(height=380, showlegend=False)
    fig_w.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_w, use_container_width=True)

# ===================== Fuel & Payback Tab =====================
with tab_fuel:
    st.subheader("Fuel Savings and Payback")

    annual_fuel_saved_kg = fuel_per_flight_kg * flights_per_year * (percent_fuel_reduction / 100.0)
    annual_fuel_cost_saved = annual_fuel_saved_kg * fuel_price_per_kg
    years_axis = np.arange(1, years + 1)
    cum_savings = np.cumsum([annual_fuel_cost_saved] * years)
    incremental_acq_cost = max(0.0, cnt_total_cost - cu_total_cost)
    net_value = cum_savings - incremental_acq_cost

    k1, k2, k3 = st.columns(3)
    k1.metric("Fuel Reduction (assumed)", f"{percent_fuel_reduction:.1f}%")
    k2.metric("Annual Fuel Cost Saved", f"${annual_fuel_cost_saved:,.0f}")
    if incremental_acq_cost > 0 and annual_fuel_cost_saved > 0:
        payback_years = incremental_acq_cost / annual_fuel_cost_saved
        k3.metric("Estimated Payback", f"{payback_years:.1f} years")
    else:
        k3.metric("Estimated Payback", "N/A")

    df_s = pd.DataFrame({
        'Year': years_axis,
        'Cumulative Fuel Cost Saved ($)': cum_savings,
        'Net vs. Incremental Cost ($)': net_value
    })
    fig_s = px.line(
        df_s, x='Year',
        y=['Cumulative Fuel Cost Saved ($)', 'Net vs. Incremental Cost ($)'],
        title='Cumulative Fuel Savings and Net Value vs Incremental Cost'
    )
    fig_s.update_layout(height=420, showlegend=True)
    fig_s.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_s, use_container_width=True)

# ===================== All Details Tab =====================
with tab_all:
    st.subheader("All Details: CNT vs Copper")

    details = {
        "Metric": [
            "Gauge (AWG)",
            "Copper Plating (%)",
            "Diameter (mm)",
            "Area (mm^2)",
            "Weight (kg/1000ft)",
            "Max Amperage (A)",
            "Conductivity (S/cm)",
            "Resistivity (ohm·cm)",
            f"Resistance ({electrical_ref_length_ft} ft) (Ω)",
            f"Voltage Drop @ {operating_current:.1f} A ({electrical_ref_length_ft} ft) (V)",
            f"Power Loss @ {operating_current:.1f} A ({electrical_ref_length_ft} ft) (W)",
            "Bendability (0–100)",
            "Breaking Strain (%)",
            "Tensile Strength (GPa)",
            "Cost ($/1000ft, weight-based)",
            "Cost ($/ft, weight-based)",
            "Total Cost ($)",
        ],
        "CNT": [
            gauge_cnt,
            copper_plating,
            props_cnt["diameter_mm"],
            props_cnt["area_mm2"],
            props_cnt["weight_kg_per_1000ft"],
            props_cnt["max_amperage"],
            props_cnt["conductivity"],
            props_cnt["resistivity"],
            cnt_R_len,
            cnt_vdrop_V,
            cnt_power_loss_W,
            props_cnt["bendability_score"],
            props_cnt["breaking_strain"] * 100,
            props_cnt["tensile_strength_gpa"],
            cnt_cost_per_1000ft,
            cnt_cost_per_ft,
            cnt_total_cost,
        ],
        "Copper": [
            gauge_cu,
            0,
            props_cu["diameter_mm"],
            props_cu["area_mm2"],
            props_cu["weight_kg_per_1000ft"],
            props_cu["max_amperage"],
            props_cu["conductivity"],
            props_cu["resistivity"],
            cu_R_len,
            cu_vdrop_V,
            cu_power_loss_W,
            props_cu["bendability_score"],
            props_cu["breaking_strain"] * 100,
            props_cu["tensile_strength_gpa"],
            cu_cost_per_1000ft,
            cu_cost_per_ft,
            cu_total_cost,
        ],
    }

    df_details = pd.DataFrame(details)
    # Format numbers for readability
    for col in ["CNT", "Copper"]:
        df_details[col] = df_details[col].apply(lambda x: f"{x:,.4f}" if isinstance(x, (int, float)) else x)

    st.dataframe(df_details, use_container_width=True)

    # KPI summary
    kpi_summary = pd.DataFrame({
        "KPI": [
            "Weight Saved (kg)",
            "Weight Saved (lb)",
            "Savings Percent (weight)",
            f"Fuel Saved (kg, horizon)",
            f"Fuel Saved (gal, horizon)",
            "Fuel Cost Saved (total $)",
            "Total Cost Difference ($)",
            f"Power Loss Δ ({electrical_ref_length_ft} ft, W)",
            f"Vdrop Δ ({electrical_ref_length_ft} ft, V)",
        ],
        "Value": [
            savings["total_savings_kg"],
            savings["total_savings_lbs"],
            savings["savings_percent"],
            fuel_saved_kg,
            fuel_saved_gal,
            fuel_cost_saved_total,
            cost_diff_total,
            (cu_power_loss_W - cnt_power_loss_W),
            (cu_vdrop_V - cnt_vdrop_V),
        ]
    })
    for c in ["Value"]:
        kpi_summary[c] = kpi_summary[c].apply(lambda x: f"{x:,.4f}" if isinstance(x, (int, float)) else x)
    st.markdown("### KPI Summary")
    st.dataframe(kpi_summary, use_container_width=True)

    # Downloads
    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            label="Download Details (CSV)",
            data=df_details.to_csv(index=False).encode("utf-8"),
            file_name="wire_details_cnt_vs_copper.csv",
            mime="text/csv"
        )
    with col_dl2:
        st.download_button(
            label="Download KPI Summary (CSV)",
            data=kpi_summary.to_csv(index=False).encode("utf-8"),
            file_name="wire_kpi_summary.csv",
            mime="text/csv"
        )

# Footer notes
expander = st.expander("ℹ️ About the Calculations")
expander.markdown("""
This tool compares carbon nanotube (CNT) wiring and traditional copper wiring for aircraft applications.

Key Assumptions:
- Material properties are simplified and normalized for comparison.
- Copper plating is modeled via mixing rules (density, conductivity, strain).
- Electrical quantities (R, Vdrop, I^2R) scale with selected reference length (ft).
- Weight and cost are reported per 1000 ft where indicated.
- Cost scales with weight using user-specified $/kg or $/lb.
- Fuel savings use a heuristic coefficient (default 3% fuel saved per 1% weight saved).
- Results are scoping estimates; detailed mission analysis is recommended for design decisions.

Update the sidebar inputs to explore sensitivity and scenarios.
""")
