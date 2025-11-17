# Wire Comparison GUI

A real-time interactive GUI application for comparing carbon nanotube (CNT) wiring to traditional copper wiring, designed to demonstrate potential weight savings in aircraft applications.

## Features

- **Real-time Comparison**: Side-by-side metrics for CNT and copper wires
- **Interactive Controls**: 
  - Wire gauge slider (AWG 0-40)
  - Copper plating percentage slider (0-100%)
  - Total wire length input for aircraft calculations
- **Comprehensive Metrics**:
  - Weight per 1000 feet
  - Maximum rated amperage
  - Conductivity
  - Electrical resistance
  - Bendability score
  - Breaking strain
  - Tensile strength
- **Visual Comparisons**:
  - Bar charts for property comparison
  - Radar charts for normalized multi-property view
- **Aircraft Weight Savings**: Calculate total weight reduction for entire aircraft wire systems

## Installation

1. Install Python 3.8 or higher
2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

Run the application with:
```bash
streamlit run wire_comparison_app.py
```

The application will open in your default web browser.

## How It Works

1. Adjust the wire gauge (AWG) to select wire thickness
2. Adjust the copper plating percentage to see how plating affects CNT properties
3. Enter the total wire length for your aircraft application
4. View real-time comparisons of:
   - Individual properties
   - Side-by-side metrics
   - Visual charts and graphs
   - Total weight savings calculations

## Technology

- **Python 3.8+**
- **Streamlit** - Modern web-based GUI framework
- **Plotly** - Interactive charts and visualizations
- **NumPy & Pandas** - Data calculations

## Notes

The calculations use industry-standard formulas and material properties. Actual performance may vary based on:
- CNT manufacturing quality
- Wire construction methods
- Application-specific requirements
- Environmental conditions

