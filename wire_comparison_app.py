import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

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
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .metric-card-copper {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .comparison-number {
        font-size: 1.8rem;
        font-weight: bold;
    }
    .savings-highlight {
        font-size: 2rem;
        font-weight: 700;
        color: #00ff00;
        text-align: center;
        padding: 1rem;
        background: rgba(0, 255, 0, 0.1);
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# Wire properties and calculations
def get_wire_properties(gauge2, gauge1, copper_plating_percent=0):
    """
    Calculate wire properties for both CNT and Copper wires
    
    Parameters:
    - gauge_cu: AWG1 (American Wire Gauge) from 0 to 40
    - gauge_cnt: AWG2 (American Wire Gauge) from 0 to 40
    - copper_plating_percent: Percentage of copper plating (0-100)
    """
    
    # Copper AWG to diameter (mm) and area (mm²) conversion
    # AWG formula: diameter1 = 0.127 * 92^((36-AWG1)/39)
    diameter1_mm = 0.127 * (92 ** ((36 - gauge_cu) / 39))
    area1_mm2 = np.pi * (diameter1_mm / 2) ** 2
    area1_cm2 = area1_mm2 / 100
    
    # CNT AWG to diameter (mm) and area (mm²) conversion
    # AWG formula: diameter2 = 0.127 * 92^((36-AWG2)/39)
    diameter2_mm = 0.127 * (92 ** ((36 - gauge_cnt) / 39))
    area2_mm2 = np.pi * (diameter2_mm / 2) ** 2
    area2_cm2 = area2_mm2 / 100

    # Base properties for pure materials
    # Carbon nanotube properties (per unit length)
    cnt_density = 1.3  # g/cm³ (lower than copper)
    cnt_conductivity = 4.6e5  # S/cm (can be higher than copper)
    cnt_breaking_strain = 0.30  # 30% strain before breaking (very flexible)
    cnt_tensile_strength = 63  # GPa (extremely strong)
    
    # Copper properties (per unit length)
    cu_density = 8.96  # g/cm³
    cu_conductivity = 5.96e5  # S/cm
    cu_breaking_strain = 0.20  # 20% strain before breaking
    cu_tensile_strength = 0.22  # GPa
    
    # Calculate CNT wire properties with copper plating
    # Mixing rule: weighted average based on plating percentage
    plating_factor = copper_plating_percent / 100.0
    
    cnt_mixed_density = cnt_density * (1 - plating_factor) + cu_density * plating_factor
    cnt_mixed_conductivity = cnt_conductivity * (1 - plating_factor * 0.3) + cu_conductivity * plating_factor
    # CNT retains most flexibility even with plating
    cnt_mixed_strain = cnt_breaking_strain * (1 - plating_factor * 0.2)
    cnt_mixed_strength = cnt_tensile_strength * (1 - plating_factor * 0.1)
    
    # Weight per 1000 feet (304.8 meters)
    length_m = 304.8  # 1000 feet in meters
    length_cm = length_m * 100
    
    cnt_weight_kg = (area2_cm2 * length_cm * cnt_mixed_density) / 1000
    cu_weight_kg = (area1_cm2 * length_cm * cu_density) / 1000
    
    # Max current rating (amps) - simplified calculation
    # Typical rule: ~700 A per cm² for copper, CNT can handle more
    cnt_max_amps = area2_cm2 * 700 * (cnt_mixed_conductivity / cu_conductivity)
    cu_max_amps = area1_cm2 * 700
    
    # Resistivity and resistance
    cnt_resistivity = 1 / cnt_mixed_conductivity  # ohm-cm
    cu_resistivity = 1 / cu_conductivity
    
    # Resistance per 1000 feet
    cnt_resistance = cnt_resistivity * (length_cm / area2_cm2)
    cu_resistance = cu_resistivity * (length_cm / area1_cm2)
    
    # Bendability score (0-100, higher is better)
    # Based on breaking strain and diameter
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
    """
    Calculate total weight savings for an aircraft
    
    Parameters:
    - cnt_weight: weight per 1000ft of CNT wire
    - cu_weight: weight per 1000ft of copper wire
    - total_wire_length_ft: total wire length in aircraft (default 50,000 ft)
    """
    weight_diff_per_1000ft = cu_weight - cnt_weight
    total_savings_kg = (total_wire_length_ft / 1000) * weight_diff_per_1000ft
    total_savings_lbs = total_savings_kg * 2.20462
    
    savings_percent = (weight_diff_per_1000ft / cu_weight) * 100
    
    return {
        'total_savings_kg': total_savings_kg,
        'total_savings_lbs': total_savings_lbs,
        'savings_percent': savings_percent
    }

# Main application
st.markdown('<h1 class="main-header">⚡ Carbon Nanotube vs Copper Wire Comparison</h1>', unsafe_allow_html=True)

# Sidebar controls
st.sidebar.header("🛠️ Wire Configuration")

gauge_cnt = st.sidebar.slider(
    "CNT Wire Gauge (AWG)",
    min_value=0,
    max_value=40,
    value=12,
    help="Lower numbers = thicker wire (0 = very thick, 40 = very thin)"
)

gauge_cu = st.sidebar.slider(
    "Copper Wire Gauge (AWG)",
    min_value=0,
    max_value=40,
    value=12,
    help="Lower numbers = thicker wire (0 = very thick, 40 = very thin)"
)

copper_plating = st.sidebar.slider(
    "Copper Plating (%)",
    min_value=0,
    max_value=100,
    value=0,
    help="Percentage of copper coating on CNT wire"
)

total_wire_length = st.sidebar.number_input(
    "Total Wire Length (feet)",
    min_value=1000,
    max_value=1000000,
    value=50000,
    step=1000,
    help="Estimated total wire length in aircraft"
)

operating_current = st.sidebar.number_input(
    "Operating Current (A)",
    min_value=0.0,
    max_value=1000.0,
    value=100.0,
    step=10.0,
    help="Current carried by the wire for power loss and voltage drop calculations"
)

supply_voltage = st.sidebar.number_input(
    "Supply Voltage (V)",
    min_value=0.0,
    max_value=1000.0,
    value=115.0,
    step=5.0,
    help="Optional: used to show percent power loss relative to supply power"
)

st.sidebar.header("💲 Cost Inputs (by Weight)")
cost_weight_unit = st.sidebar.selectbox(
    "Cost Basis (by weight)",
    options=["$/kg", "$/lb"],
    index=0,
    help="Enter material cost by weight; cost will scale with wire size"
)

cnt_cost_per_weight = st.sidebar.number_input(
    f"CNT Cost ({cost_weight_unit})",
    min_value=0.0,
    value=400.0,  # example placeholder
    step=10.0
)

cu_cost_per_weight = st.sidebar.number_input(
    f"Copper Cost ({cost_weight_unit})",
    min_value=0.0,
    value=12.0,  # example placeholder
    step=1.0
)

# ---------------- Fuel savings heuristic ----------------
st.sidebar.header("⛽ Fuel Savings Model (Heuristic)")

use_fixed_three_percent = st.sidebar.checkbox(
    "Use fixed 3.0% fuel saved per 1% weight saved",
    value=True,
    help="Uncheck to enter a custom coefficient"
)

fuel_sensitivity_coeff = 3.0 if use_fixed_three_percent else st.sidebar.number_input(
    "Fuel sensitivity (% fuel saved per 1% weight saved)",
    min_value=0.0, max_value=10.0, value=3.0, step=0.1,
    help="Heuristic factor. 3.0 means 3% fuel saved for each 1% weight saved."
)

fuel_per_flight = st.sidebar.number_input(
    "Baseline fuel per flight",
    min_value=0.0, value=8000.0, step=100.0,
    help="Fuel used per typical mission (select unit below)"
)

fuel_per_flight_unit = st.sidebar.selectbox(
    "Baseline fuel per flight unit",
    ["kg", "gal"], index=0
)

flights_per_year = st.sidebar.number_input(
    "Flights per year",
    min_value=0, value=2000, step=50
)

years = st.sidebar.number_input(
    "Years in service (analysis horizon)",
    min_value=1, value=10, step=1
)

fuel_price_basis = st.sidebar.selectbox(
    "Fuel price basis",
    ["$/kg", "$/gal"], index=1
)

fuel_price_input = st.sidebar.number_input(
    f"Fuel price ({fuel_price_basis})",
    min_value=0.0, value=3.00 if fuel_price_basis == "$/gal" else 0.90, step=0.05
)

# Normalization helpers
JET_A_KG_PER_GAL = 3.03  # approximate
if fuel_per_flight_unit == "kg":
    fuel_per_flight_kg = fuel_per_flight
else:
    fuel_per_flight_kg = fuel_per_flight * JET_A_KG_PER_GAL

if fuel_price_basis == "$/kg":
    fuel_price_per_kg = fuel_price_input
else:
    fuel_price_per_kg = fuel_price_input / JET_A_KG_PER_GAL

# Normalize to $/kg internally
lb_to_kg = 0.45359237
if cost_weight_unit == "$/lb":
    cnt_cost_per_kg = cnt_cost_per_weight / lb_to_kg
    cu_cost_per_kg  = cu_cost_per_weight / lb_to_kg
else:
    cnt_cost_per_kg = cnt_cost_per_weight
    cu_cost_per_kg  = cu_cost_per_weight

# Calculate properties for each wire type with separate gauges
props_cnt = get_wire_properties(gauge_cnt, copper_plating)['cnt']
props_cu = get_wire_properties(gauge_cu, copper_plating)['copper']

# Using props_cnt and props_cu from separate gauges
cnt_R_1000ft = props_cnt['resistance_per_1000ft']
cu_R_1000ft  = props_cu['resistance_per_1000ft']

cnt_power_loss_W = (operating_current ** 2) * cnt_R_1000ft
cu_power_loss_W  = (operating_current ** 2) * cu_R_1000ft

cnt_vdrop_V = operating_current * cnt_R_1000ft
cu_vdrop_V  = operating_current * cu_R_1000ft

input_power_W = operating_current * supply_voltage if supply_voltage > 0 else None
cnt_loss_pct = (cnt_power_loss_W / input_power_W * 100) if input_power_W else None
cu_loss_pct  = (cu_power_loss_W / input_power_W * 100) if input_power_W else None

savings = calculate_aircraft_savings(
    props_cnt['weight_kg_per_1000ft'],
    props_cu['weight_kg_per_1000ft'],
    total_wire_length
)

# Weight per 1000 ft from your existing calculations
cnt_w_kg_1000 = props_cnt['weight_kg_per_1000ft']
cu_w_kg_1000  = props_cu['weight_kg_per_1000ft']

# Cost per 1000 ft derived from weight
cnt_cost_per_1000ft = cnt_w_kg_1000 * cnt_cost_per_kg
cu_cost_per_1000ft  = cu_w_kg_1000  * cu_cost_per_kg

# Cost per ft
cnt_cost_per_ft = cnt_cost_per_1000ft / 1000.0
cu_cost_per_ft  = cu_cost_per_1000ft  / 1000.0

# Total program cost (respect separate lengths if you added them; else use total_wire_length)
total_wire_length_cnt = total_wire_length if 'total_wire_length_cnt' not in locals() else total_wire_length_cnt
total_wire_length_cu  = total_wire_length if 'total_wire_length_cu'  not in locals() else total_wire_length_cu

cnt_total_cost = cnt_cost_per_1000ft * (total_wire_length_cnt / 1000.0)
cu_total_cost  = cu_cost_per_1000ft  * (total_wire_length_cu  / 1000.0)

# ---------------- Heuristic fuel and cost savings ----------------
percent_weight_reduction = max(0.0, savings["savings_percent"])
percent_fuel_reduction = fuel_sensitivity_coeff * .01 * percent_weight_reduction

baseline_fuel_kg = fuel_per_flight_kg * flights_per_year * years
fuel_saved_kg = baseline_fuel_kg * (percent_fuel_reduction / 100.0)
fuel_saved_gal = fuel_saved_kg / JET_A_KG_PER_GAL
fuel_cost_saved_total = fuel_saved_kg * fuel_price_per_kg


# Differences
cost_diff_1000  = cu_cost_per_1000ft - cnt_cost_per_1000ft
cost_diff_total = cu_total_cost - cnt_total_cost

# Create two columns for side-by-side comparison
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.markdown("## 🔷 Carbon Nanotube Wire")
    st.markdown(f"**Gauge:** {gauge_cnt} AWG")
    st.markdown(f"**Copper Plating:** {copper_plating}%")
    st.metric("Weight (per 1000ft)", f"{props_cnt['weight_kg_per_1000ft']:.3f} kg")
    st.metric("Max Amperage", f"{props_cnt['max_amperage']:.1f} A")
    st.metric("Conductivity", f"{props_cnt['conductivity']:.2e} S/cm")
    st.metric("Resistance (per 1000ft)", f"{props_cnt['resistance_per_1000ft']:.4f} Ω")
    st.metric("Bendability Score", f"{props_cnt['bendability_score']:.1f}/100")
    st.metric("Breaking Strain", f"{props_cnt['breaking_strain']*100:.1f}%")
    st.metric("Tensile Strength", f"{props_cnt['tensile_strength_gpa']:.2f} GPa")
    st.metric("Power Loss @ Current (per 1000ft)", f"{cnt_power_loss_W:.2f} W")
    st.metric("Voltage Drop @ Current (per 1000ft)", f"{cnt_vdrop_V:.3f} V")
    if cnt_loss_pct is not None:
        st.metric("Percent Power Loss", f"{cnt_loss_pct:.2f}%")
    st.metric("Cost (per 1000ft)", f"${cnt_cost_per_1000ft:,.0f}")
    st.metric("Cost (per ft)", f"${cnt_cost_per_ft:,.2f}")
    st.metric("Total Cost", f"${cnt_total_cost:,.0f}")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="metric-card-copper">', unsafe_allow_html=True)
    st.markdown("## 🔶 Copper Wire")
    st.markdown(f"**Gauge:** {gauge_cu} AWG")
    st.metric("Weight (per 1000ft)", f"{props_cu['weight_kg_per_1000ft']:.3f} kg")
    st.metric("Max Amperage", f"{props_cu['max_amperage']:.1f} A")
    st.metric("Conductivity", f"{props_cu['conductivity']:.2e} S/cm")
    st.metric("Resistance (per 1000ft)", f"{props_cu['resistance_per_1000ft']:.4f} Ω")
    st.metric("Bendability Score", f"{props_cu['bendability_score']:.1f}/100")
    st.metric("Breaking Strain", f"{props_cu['breaking_strain']*100:.1f}%")
    st.metric("Tensile Strength", f"{props_cu['tensile_strength_gpa']:.2f} GPa")
    st.metric("Power Loss @ Current (per 1000ft)", f"{cu_power_loss_W:.2f} W")
    st.metric("Voltage Drop @ Current (per 1000ft)", f"{cu_vdrop_V:.3f} V")
    if cu_loss_pct is not None:
        st.metric("Percent Power Loss", f"{cu_loss_pct:.2f}%")
    st.metric("Cost (per 1000ft)", f"${cu_cost_per_1000ft:,.0f}")
    st.metric("Cost (per ft)", f"${cu_cost_per_ft:,.2f}")
    st.metric("Total Cost", f"${cu_total_cost:,.0f}")
    st.markdown('</div>', unsafe_allow_html=True)

with col3:
    st.markdown("## 📊 Comparison")
    weight_diff = props_cu['weight_kg_per_1000ft'] - props_cnt['weight_kg_per_1000ft']
    weight_diff_percent = (weight_diff / props_cu['weight_kg_per_1000ft']) * 100
    amp_diff = props_cnt['max_amperage'] - props_cu['max_amperage']
    amp_diff_percent = (amp_diff / props_cu['max_amperage']) * 100
    cond_diff_percent = ((props_cnt['conductivity'] - props_cu['conductivity']) / props_cu['conductivity']) * 100
    bend_diff = props_cnt['bendability_score'] - props_cu['bendability_score']
    power_loss_diff_W = cu_power_loss_W - cnt_power_loss_W
    vdrop_diff_V = cu_vdrop_V - cnt_vdrop_V

    st.metric("Weight Difference", f"{weight_diff:.3f} kg/1000ft", f"{weight_diff_percent:.1f}% lighter")
    st.metric("Amperage Difference", f"{amp_diff:.1f} A", f"{amp_diff_percent:.1f}%")
    st.metric("Conductivity Difference", f"{cond_diff_percent:.1f}%", "higher")
    st.metric("Bendability Difference", f"{bend_diff:.1f} points", "higher" if bend_diff > 0 else "lower")
    st.markdown("---")
    st.markdown("### ✈️ Aircraft Weight Savings")
    st.markdown(f'<div class="savings-highlight">{savings["total_savings_kg"]:.1f} kg<br>({savings["total_savings_lbs"]:.1f} lbs)</div>', unsafe_allow_html=True)
    st.markdown(f"**Savings:** {savings['savings_percent']:.1f}% lighter")
    st.metric(
        "Power Loss Difference",
        f"{power_loss_diff_W:.2f} W",
        "higher" if power_loss_diff_W > 0 else "lower"
    )
    st.metric(
        "Voltage Drop Difference",
        f"{vdrop_diff_V:.3f} V",
        "higher" if vdrop_diff_V > 0 else "lower"
    )
    st.metric("Cost Difference (per 1000ft)", f"${cost_diff_1000:,.0f}", "higher" if cost_diff_1000 > 0 else "lower")
    st.metric("Total Cost Difference", f"${cost_diff_total:,.0f}", "higher" if cost_diff_total > 0 else "lower")
    st.markdown("### ⛽ Fuel & Cost Savings (Heuristic)")
    st.metric("Weight Reduction (wiring)", f"{percent_weight_reduction:.1f}%")
    st.metric("Fuel Reduction (assumed)", f"{percent_fuel_reduction:.1f}%")
    st.metric("Fuel Saved (total horizon)", f"{fuel_saved_kg:,.0f} kg         ({fuel_saved_gal:,.0f} gal)")
    st.metric("Fuel Cost Saved (total)", f"${fuel_cost_saved_total:,.0f}")
    incremental_acq_cost = max(0.0, cnt_total_cost - cu_total_cost)  # positive means CNT costs more upfront
    annual_fuel_cost_saved = (fuel_per_flight_kg * flights_per_year) * (percent_fuel_reduction / 100.0) * fuel_price_per_kg
    payback_years = (incremental_acq_cost / annual_fuel_cost_saved) if annual_fuel_cost_saved > 0 else None

    if incremental_acq_cost > 0 and payback_years:
        st.metric("Estimated Payback", f"{payback_years:.1f} years")

# Visualization section (use props_cnt and props_cu)
st.markdown("---")
st.header("📈 Visual Comparison")

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    # Bar chart comparison
    metrics_data = {
        'Metric': ['Weight\n(kg/1000ft)', 'Max Amperage\n(A)', 'Conductivity\n(×10^5 S/cm)', 'Bendability\n(Score)', 'Breaking Strain\n(%)'],
        'CNT Wire': [
            props_cnt['weight_kg_per_1000ft'],
            props_cnt['max_amperage'],
            props_cnt['conductivity'] / 1e5,
            props_cnt['bendability_score'],
            props_cnt['breaking_strain'] * 100
        ],
        'Copper Wire': [
            props_cu['weight_kg_per_1000ft'],
            props_cu['max_amperage'],
            props_cu['conductivity'] / 1e5,
            props_cu['bendability_score'],
            props_cu['breaking_strain'] * 100
        ]
    }
    
df = pd.DataFrame(metrics_data)
df_melted = df.melt(id_vars='Metric', var_name='Wire Type', value_name='Value')
    
fig_bar = px.bar(
	df_melted,
        x='Metric',
        y='Value',
        color='Wire Type',
        barmode='group',
        title='Wire Properties Comparison',
        color_discrete_map={'CNT Wire': '#667eea', 'Copper Wire': '#f5576c'}
)
fig_bar.update_layout(height=400, showlegend=True)
st.plotly_chart(fig_bar, use_container_width=True)

with viz_col2:
    # Radar chart for multiple metrics
    categories = ['Weight\n(lower=better)', 'Amperage', 'Conductivity', 'Bendability', 'Breaking Strain']

    # Normalize values for radar chart (0-100 scale)
    # Weight is inverted (lower is better), others are normalized to the max of the two
    cnt_values = [
        max(0, 100 - (props_cnt['weight_kg_per_1000ft'] / props_cu['weight_kg_per_1000ft']) * 100),  # Weight (inverted)
        min(100, (props_cnt['max_amperage'] / max(props_cnt['max_amperage'], props_cu['max_amperage'])) * 100),
        min(100, (props_cnt['conductivity'] / max(props_cnt['conductivity'], props_cu['conductivity'])) * 100),
        props_cnt['bendability_score'],
        props_cnt['breaking_strain'] * 333
    ]

    cu_values = [
        max(0, 100 - (props_cu['weight_kg_per_1000ft'] / props_cu['weight_kg_per_1000ft']) * 100),  # always 0 here (baseline)
        min(100, (props_cu['max_amperage'] / max(props_cnt['max_amperage'], props_cu['max_amperage'])) * 100),
        min(100, (props_cu['conductivity'] / max(props_cnt['conductivity'], props_cu['conductivity'])) * 100),
        props_cu['bendability_score'],
        props_cu['breaking_strain'] * 333
    ]

    fig_radar = go.Figure()

    fig_radar.add_trace(go.Scatterpolar(
        r=cnt_values,
        theta=categories,
        fill='toself',
        name='CNT Wire',
        line_color='#667eea'
    ))

    fig_radar.add_trace(go.Scatterpolar(
        r=cu_values,
        theta=categories,
        fill='toself',
        name='Copper Wire',
        line_color='#f5576c'
    ))

    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100])
        ),
        showlegend=True,
        title="Normalized Properties Comparison",
        height=400
    )

    st.plotly_chart(fig_radar, use_container_width=True)

# Additional information section
st.markdown("---")
expander = st.expander("ℹ️ About the Calculations")
expander.markdown("""
This tool provides real-time comparison between carbon nanotube (CNT) wiring and traditional copper wiring.

**Key Assumptions:**
- CNT wires have lower density (~1.3 g/cm³) compared to copper (~8.96 g/cm³)
- CNT wires can achieve higher conductivity, especially when pure
- Copper plating affects CNT properties using weighted mixing rules
- Max amperage is calculated based on cross-sectional area and material conductivity
- Bendability is based on breaking strain and wire diameter
- Aircraft calculations assume typical commercial aircraft wire lengths

**Note:** Actual performance may vary based on CNT manufacturing quality, purity, and specific application requirements.
""")

