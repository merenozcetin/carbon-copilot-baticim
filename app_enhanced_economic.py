#!/usr/bin/env python3
"""
Enhanced Streamlit App for Batıçim Cement Economic & Carbon Optimization
Includes production costs, FOB pricing, and comprehensive economic analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import traceback
from enhanced_carbon_optimizer import EnhancedCarbonParameters, EconomicAnalyzer
from investment_optimizer import InvestmentDataManager, InvestmentOptimizer, ResultsAnalyzer

# Page config
st.set_page_config(
    page_title="Azalt: Enhanced Carbon & Economic Optimization - Batıçim",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced styling
st.markdown("""
<style>
    .main > div {
        padding-top: 1rem;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
    }
    
    .economic-metric {
        background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        text-align: center;
    }
    
    .profit-positive {
        background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
    }
    
    .profit-negative {
        background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
    }
    
    .cost-breakdown {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 15px rgba(0,0,0,0.05);
        border: 1px solid #e9ecef;
    }
    
    .subheader {
        color: #2c3e50;
        font-weight: 600;
        margin: 1.5rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #3498db;
    }
    
    .economic-insight {
        background: #f8f9fa;
        border-left: 4px solid #3498db;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def get_investment_data():
    """Get investment data with caching"""
    try:
        return InvestmentDataManager()
    except Exception as e:
        st.error(f"Failed to load investment data: {e}")
        return None

@st.cache_data
def run_baseline_economic_analysis(params_dict):
    """Run baseline economic analysis with caching"""
    try:
        params = EnhancedCarbonParameters(**params_dict)
        analyzer = EconomicAnalyzer(params)
        years = list(range(2024, 2035))
        return analyzer.analyze_baseline_scenario(years)
    except Exception as e:
        st.error(f"Failed to run baseline analysis: {e}")
        return None

def main():
    # Main header
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0; padding: 1rem 0;">
        <h1 style="color: #2c3e50; font-family: 'Segoe UI', sans-serif; font-weight: 300; font-size: 2.5rem; margin: 0; letter-spacing: 2px;">
            💰 Azalt: Enhanced Economic & Carbon Optimization - Batıçim
        </h1>
        <p style="color: #7f8c8d; font-size: 1.1rem; margin: 0.5rem 0 0 0; font-weight: 400;">
            Comprehensive economic analysis with production costs, FOB pricing, and investment ROI
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar configuration
    st.sidebar.title("⚙️ OPTIMIZATION CONTROL")
    analysis_mode = st.sidebar.radio(
        "Analysis Mode",
        ["Economic Baseline", "Investment Optimization", "Scenario Comparison"]
    )
    
    # Core production parameters
    with st.sidebar.expander("🏭 PRODUCTION PARAMETERS", expanded=True):
        plant_capacity = st.number_input(
            "Plant Capacity (t cement/yr)", 
            min_value=500_000, 
            max_value=3_000_000, 
            value=1_759_584,
            step=50_000
        )
        
        clinker_ratio = st.slider(
            "Clinker-to-Cement Ratio", 
            min_value=0.60, 
            max_value=0.90, 
            value=0.80,
            step=0.01,
            format="%.2f"
        )
        
        capacity_utilization = st.slider(
            "Capacity Utilization (%)", 
            min_value=50, 
            max_value=100, 
            value=100,
            step=1
        ) / 100
        
        eu_export_volume = st.number_input(
            "EU Export Volume (t/yr)", 
            min_value=0, 
            max_value=3_000_000, 
            value=650_000,
            step=25_000
        )
    
    # Production cost parameters
    with st.sidebar.expander("💰 PRODUCTION COST PARAMETERS", expanded=True):
        raw_material_cost = st.number_input(
            "Raw Material Cost (USD/t)", 
            min_value=0.0, 
            max_value=100.0, 
            value=45.0,
            step=1.0,
            help="Cost of limestone, clay, gypsum, and other raw materials"
        )
        
        thermal_energy_cost = st.number_input(
            "Thermal Energy Cost (USD/GJ)", 
            min_value=0.0, 
            max_value=20.0, 
            value=5.2,
            step=0.1,
            help="Cost of fuel for kiln (coal, petcoke, etc.)"
        )
        
        electricity_cost = st.number_input(
            "Electricity Cost (USD/kWh)", 
            min_value=0.0, 
            max_value=1.0, 
            value=0.13,
            step=0.01,
            help="Cost of grid electricity"
        )
        
        other_opex = st.number_input(
            "Other OPEX (USD/t)", 
            min_value=0.0, 
            max_value=100.0, 
            value=20.0,
            step=1.0,
            help="Labor, maintenance, admin, and other operating expenses"
        )
    
    # FOB pricing parameters
    with st.sidebar.expander("🚢 FOB PRICING PARAMETERS", expanded=True):
        fob_base_price = st.number_input(
            "FOB Base Price (USD/t)", 
            min_value=0.0, 
            max_value=200.0, 
            value=66.0,
            step=1.0,
            help="2024 baseline FOB price for cement"
        )
        
        price_escalation = st.slider(
            "Price Escalation Rate (%/year)", 
            min_value=-5.0, 
            max_value=10.0, 
            value=3.0,
            step=0.1,
            help="Annual price growth rate"
        ) / 100
        
        eu_market_premium = st.slider(
            "EU Market Premium (%)", 
            min_value=-20.0, 
            max_value=20.0, 
            value=0.0,
            step=1.0,
            help="Price premium/discount for EU market"
        ) / 100
    
    # Cost escalation parameters
    with st.sidebar.expander("📈 COST ESCALATION RATES", expanded=True):
        raw_material_escalation = st.slider(
            "Raw Material Escalation (%/year)", 
            min_value=0.0, 
            max_value=10.0, 
            value=2.5,
            step=0.1
        ) / 100
        
        energy_cost_escalation = st.slider(
            "Energy Cost Escalation (%/year)", 
            min_value=0.0, 
            max_value=15.0, 
            value=4.0,
            step=0.1
        ) / 100
        
        opex_escalation = st.slider(
            "OPEX Escalation (%/year)", 
            min_value=0.0, 
            max_value=10.0, 
            value=3.5,
            step=0.1
        ) / 100
    
    # Market segmentation
    with st.sidebar.expander("🌍 MARKET SEGMENTATION", expanded=False):
        eu_export_share = st.slider(
            "EU Export Share (%)", 
            min_value=0.0, 
            max_value=100.0, 
            value=37.0,
            step=1.0,
            help="Percentage of production exported to EU (subject to CBAM)"
        ) / 100
        
        domestic_share = 1.0 - eu_export_share
        st.write(f"Domestic Share: {domestic_share:.1%}")
    
    # Emissions parameters (simplified from original)
    with st.sidebar.expander("🌱 EMISSIONS PARAMETERS", expanded=False):
        co2_process_intensity = st.slider(
            "CO2 Process Intensity (kg CO2/t clinker)", 
            min_value=700, 
            max_value=950, 
            value=905,
            step=5
        )
        
        thermal_energy = st.slider(
            "Thermal Energy (MJ/t clinker)", 
            min_value=3000, 
            max_value=4500, 
            value=3825,
            step=25
        )
        
        electricity_use = st.slider(
            "Electricity Use (kWh/t cement)", 
            min_value=50, 
            max_value=150, 
            value=78,
            step=1
        )
    
    # Create enhanced parameters object
    try:
        params = EnhancedCarbonParameters(
            plant_capacity_tpa=plant_capacity,
            capacity_utilization=capacity_utilization,
            co2_process_intensity=co2_process_intensity,
            clinker_ratio=clinker_ratio,
            thermal_energy_MJ=thermal_energy,
            electricity_use_kWh=electricity_use,
            eu_export_volume=eu_export_volume,
            raw_material_cost_per_tonne=raw_material_cost,
            thermal_energy_cost_per_GJ=thermal_energy_cost,
            electricity_cost_per_kWh=electricity_cost,
            other_opex_per_tonne=other_opex,
            fob_price_usd_per_tonne=fob_base_price,
            price_escalation_rate=price_escalation,
            eu_market_price_premium=eu_market_premium,
            raw_material_escalation=raw_material_escalation,
            energy_cost_escalation=energy_cost_escalation,
            opex_escalation=opex_escalation,
            eu_export_share=eu_export_share,
            domestic_share=domestic_share
        )
    except Exception as e:
        st.error(f"Failed to create parameters: {e}")
        return
    
    # Initialize data manager
    data_manager = get_investment_data()
    if data_manager is None:
        st.error("Failed to initialize investment data manager")
        return
    
    # Route to appropriate analysis mode
    if analysis_mode == "Economic Baseline":
        show_economic_baseline(params)
    elif analysis_mode == "Investment Optimization":
        show_investment_optimization(params, data_manager)
    else:  # Scenario Comparison
        show_scenario_comparison(params, data_manager)

def show_economic_baseline(params):
    """Show comprehensive economic baseline analysis"""
    
    st.markdown('<div class="subheader">📊 ECONOMIC BASELINE ANALYSIS</div>', unsafe_allow_html=True)
    
    if st.button("🚀 RUN ECONOMIC ANALYSIS", type="primary"):
        with st.spinner("Calculating comprehensive economic analysis..."):
            # Convert params to dict for caching
            params_dict = params.__dict__
            baseline_results = run_baseline_economic_analysis(params_dict)
        
        if baseline_results is not None:
            st.session_state.baseline_results = baseline_results
            st.success("Economic analysis completed successfully!")
        else:
            st.error("Failed to complete economic analysis")
    
    if 'baseline_results' not in st.session_state:
        st.info("Click 'RUN ECONOMIC ANALYSIS' to calculate comprehensive economic projections.")
        return
    
    baseline_results = st.session_state.baseline_results
    
    # Key economic metrics
    st.markdown('<div class="subheader">💰 KEY ECONOMIC METRICS (2024-2034)</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_revenue = baseline_results['annual_revenue'].sum()
    total_costs = baseline_results['annual_production_cost'].sum()
    total_carbon_costs = baseline_results['annual_carbon_cost'].sum()
    total_profit = baseline_results['gross_profit'].sum()
    avg_margin = baseline_results['profit_margin_pct'].mean()
    
    with col1:
        st.metric(
            "Total Revenue",
            f"${total_revenue:,.0f}",
            help="Total revenue from cement sales 2024-2034"
        )
    
    with col2:
        st.metric(
            "Total Production Cost",
            f"${total_costs:,.0f}",
            help="Total production costs (raw materials, energy, labor)"
        )
    
    with col3:
        st.metric(
            "Total Carbon Cost",
            f"${total_carbon_costs:,.0f}",
            help="Total carbon-related costs (CBAM, TR-ETS, freight)"
        )
    
    with col4:
        profit_color = "profit-positive" if total_profit > 0 else "profit-negative"
        st.markdown(f"""
        <div class="economic-metric {profit_color}">
            <h3>Total Profit</h3>
            <h2>${total_profit:,.0f}</h2>
            <p>Avg Margin: {avg_margin:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Annual economic trends
    st.markdown('<div class="subheader">📈 ANNUAL ECONOMIC TRENDS</div>', unsafe_allow_html=True)
    
    # Create comprehensive economic chart
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Revenue vs Costs", "Profit Margin", "Cost Breakdown per Tonne", "CBAM Impact"),
        specs=[[{"secondary_y": True}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Revenue vs Costs
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['annual_revenue'],
            mode='lines+markers',
            name='Revenue',
            line=dict(color='#2ecc71', width=3)
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['annual_production_cost'],
            mode='lines+markers',
            name='Production Cost',
            line=dict(color='#e74c3c', width=3)
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['annual_carbon_cost'],
            mode='lines+markers',
            name='Carbon Cost',
            line=dict(color='#f39c12', width=3)
        ),
        row=1, col=1
    )
    
    # Profit margin
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['profit_margin_pct'],
            mode='lines+markers',
            name='Profit Margin %',
            line=dict(color='#3498db', width=3),
            fill='tozeroy',
            fillcolor='rgba(52, 152, 219, 0.1)'
        ),
        row=1, col=2
    )
    
    # Cost breakdown per tonne (stacked area)
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['raw_material_cost_per_tonne'],
            mode='lines',
            name='Raw Materials',
            stackgroup='one',
            line=dict(color='#9b59b6')
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['fuel_cost_per_tonne'],
            mode='lines',
            name='Fuel',
            stackgroup='one',
            line=dict(color='#e67e22')
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['electricity_cost_per_tonne'],
            mode='lines',
            name='Electricity',
            stackgroup='one',
            line=dict(color='#f1c40f')
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['other_opex_per_tonne'],
            mode='lines',
            name='Other OPEX',
            stackgroup='one',
            line=dict(color='#95a5a6')
        ),
        row=2, col=1
    )
    
    # CBAM impact
    fig.add_trace(
        go.Scatter(
            x=baseline_results['year'],
            y=baseline_results['cbam_impact_per_tonne'],
            mode='lines+markers',
            name='CBAM Impact',
            line=dict(color='#e74c3c', width=3),
            fill='tozeroy',
            fillcolor='rgba(231, 76, 60, 0.1)'
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        height=800,
        showlegend=True,
        title_text="Comprehensive Economic Analysis 2024-2034"
    )
    
    fig.update_xaxes(title_text="Year")
    fig.update_yaxes(title_text="USD", row=1, col=1)
    fig.update_yaxes(title_text="Margin %", row=1, col=2)
    fig.update_yaxes(title_text="USD/tonne", row=2, col=1)
    fig.update_yaxes(title_text="USD/tonne", row=2, col=2)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Breakeven analysis
    st.markdown('<div class="subheader">⚖️ BREAKEVEN ANALYSIS</div>', unsafe_allow_html=True)
    
    analyzer = EconomicAnalyzer(params)
    breakeven_2030 = analyzer.calculate_breakeven_analysis(2030)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Breakeven FOB Price (2030)",
            f"${breakeven_2030['breakeven_fob_price']:.2f}/tonne",
            help="Required FOB price to break even in 2030"
        )
    
    with col2:
        st.metric(
            "Current FOB Price (2030)",
            f"${breakeven_2030['current_fob_price']:.2f}/tonne",
            help="Projected FOB price in 2030"
        )
    
    with col3:
        margin_color = "🟢" if breakeven_2030['margin_per_tonne'] > 0 else "🔴"
        st.metric(
            f"{margin_color} Margin (2030)",
            f"${breakeven_2030['margin_per_tonne']:.2f}/tonne",
            f"{breakeven_2030['margin_pct']:.1f}%"
        )
    
    # Economic insights
    st.markdown('<div class="subheader">💡 ECONOMIC INSIGHTS</div>', unsafe_allow_html=True)
    
    insights = []
    
    if total_profit < 0:
        insights.append(f"⚠️ **Negative Cumulative Profit**: The plant is projected to lose ${abs(total_profit):,.0f} over 2024-2034 under current assumptions.")
    else:
        insights.append(f"✅ **Positive Cumulative Profit**: The plant is projected to generate ${total_profit:,.0f} profit over 2024-2034.")
    
    if breakeven_2030['margin_per_tonne'] < 0:
        insights.append(f"📉 **Below Breakeven**: In 2030, the plant needs ${abs(breakeven_2030['margin_per_tonne']):.2f}/tonne higher FOB price to break even.")
    
    carbon_share = (total_carbon_costs / total_costs) * 100
    insights.append(f"🌱 **Carbon Cost Impact**: Carbon costs represent {carbon_share:.1f}% of total production costs.")
    
    cbam_impact_2030 = baseline_results[baseline_results['year'] == 2030]['cbam_impact_per_tonne'].iloc[0]
    if cbam_impact_2030 > 0:
        insights.append(f"🇪🇺 **CBAM Impact**: By 2030, CBAM adds ${cbam_impact_2030:.2f}/tonne cost burden for EU exports.")
    
    for insight in insights:
        st.markdown(f'<div class="economic-insight">{insight}</div>', unsafe_allow_html=True)

def show_investment_optimization(params, data_manager):
    """Show investment optimization with economic analysis"""
    
    st.markdown('<div class="subheader">🚀 INVESTMENT OPTIMIZATION WITH ECONOMIC ANALYSIS</div>', unsafe_allow_html=True)
    
    # Investment selection (simplified for now)
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**Select Investment Strategy:**")
        
        strategy = st.selectbox(
            "Optimization Strategy",
            ["Carbon Cost Minimization", "Economic Profit Maximization", "Balanced Approach"],
            help="Choose optimization objective"
        )
        
        budget_limit = st.number_input(
            "Budget Limit (USD)",
            min_value=0,
            max_value=500_000_000,
            value=50_000_000,
            step=5_000_000
        )
    
    with col2:
        st.markdown("**Strategy Impact:**")
        if strategy == "Carbon Cost Minimization":
            st.info("Minimizes carbon compliance costs")
        elif strategy == "Economic Profit Maximization":
            st.info("Maximizes overall profitability")
        else:
            st.info("Balances carbon and economic objectives")
    
    if st.button("🎯 OPTIMIZE INVESTMENTS", type="primary"):
        st.info("Investment optimization with economic analysis is in development. This will integrate the MIP optimization with comprehensive economic evaluation.")
        
        # Placeholder for future implementation
        st.write("**Planned Features:**")
        st.write("- Integration with existing MIP optimization")
        st.write("- Economic impact assessment of selected investments")
        st.write("- ROI calculations with payback periods")
        st.write("- NPV and IRR analysis")
        st.write("- Comparison of optimized vs baseline scenarios")

def show_scenario_comparison(params, data_manager):
    """Show scenario comparison with economic analysis"""
    
    st.markdown('<div class="subheader">🔍 SCENARIO COMPARISON</div>', unsafe_allow_html=True)
    
    st.info("Scenario comparison with economic analysis is in development.")
    
    # Placeholder for future implementation
    st.write("**Planned Features:**")
    st.write("- Compare multiple economic scenarios")
    st.write("- Sensitivity analysis on key parameters")
    st.write("- Carbon price scenario analysis")
    st.write("- Market condition variations")
    st.write("- Investment portfolio comparisons")

if __name__ == "__main__":
    main()