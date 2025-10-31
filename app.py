import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import traceback

# Page config
st.set_page_config(
    page_title="Azalt: Carbon Optimization Engine - Batıçim",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enterprise-grade styling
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
    
    .stMetric {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        border: none;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        border-left: 4px solid #2a5298;
    }
    
    .css-1d391kg {
        background-color: #f8f9fa;
        border-right: 2px solid #e9ecef;
    }
    
    .chart-container {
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
    
    .investment-card {
        background: white;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #2ecc71;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    
    .risk-low { border-left-color: #2ecc71; }
    .risk-medium { border-left-color: #f39c12; }
    .risk-high { border-left-color: #e74c3c; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def get_investment_data():
    """Get investment data with caching to avoid repeated initialization"""
    try:
        from investment_optimizer import InvestmentDataManager
        return InvestmentDataManager()
    except Exception as e:
        st.error(f"Failed to load investment data: {e}")
        return None

@st.cache_data
def run_baseline_optimization(params):
    """Run baseline optimization with caching"""
    try:
        from carbon_optimizer import CarbonOptimizer
        optimizer = CarbonOptimizer(params)
        return optimizer.run_optimization()
    except Exception as e:
        st.error(f"Failed to run baseline optimization: {e}")
        return None

def main():
    # Main header
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0; padding: 1rem 0;">
        <h1 style="color: #2c3e50; font-family: 'Segoe UI', sans-serif; font-weight: 300; font-size: 2.5rem; margin: 0; letter-spacing: 2px;">
            Azalt: Carbon Optimization Engine - Batıçim
        </h1>
        <p style="color: #7f8c8d; font-size: 1.1rem; margin: 0.5rem 0 0 0; font-weight: 400;">
            AI-powered decarbonization investment optimization for 2024-2034
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar tabs
    st.sidebar.title("OPTIMIZATION CONTROL")
    analysis_mode = st.sidebar.radio(
        "Analysis Mode",
        ["Baseline Projection", "Investment Optimization", "Scenario Comparison"]
    )
    
    # Core production parameters
    with st.sidebar.expander("PRODUCTION PARAMETERS", expanded=True):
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
        
        eu_export_volume = st.number_input(
            "EU Export Volume (t/yr)", 
            min_value=0, 
            max_value=3_000_000, 
            value=650_000,
            step=25_000
        )
    
    # Emissions parameters
    with st.sidebar.expander("EMISSIONS PARAMETERS", expanded=True):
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
        
        alt_fuel_share_pct = st.slider(
            "Alternative Fuel Share (%)", 
            min_value=0, 
            max_value=50, 
            value=0,
            step=1
        )
        alt_fuel_share = alt_fuel_share_pct / 100
        
        renewable_el_share_pct = st.slider(
            "Renewable Electricity Share (%)", 
            min_value=0, 
            max_value=100, 
            value=30,
            step=1
        )
        renewable_el_share = renewable_el_share_pct / 100
        
        electricity_use = st.slider(
            "Electricity Use (kWh/t cement)", 
            min_value=50, 
            max_value=150, 
            value=78,
            step=1
        )
    
    # Carbon pricing parameters
    with st.sidebar.expander("CARBON PRICING", expanded=True):
        cbam_price_2026 = st.slider(
            "CBAM Price 2026 (USD/t CO2)", 
            min_value=50, 
            max_value=200, 
            value=90,
            step=5
        )
        
        tr_ets_price_2026 = st.slider(
            "TR-ETS Price 2026 (USD/t CO2)", 
            min_value=5, 
            max_value=50, 
            value=9,
            step=1
        )
    
    # Create parameters object
    try:
        from carbon_optimizer import CarbonParameters
        params = CarbonParameters(
            plant_capacity_tpa=plant_capacity,
            co2_process_intensity=co2_process_intensity,
            clinker_ratio=clinker_ratio,
            thermal_energy_MJ=thermal_energy,
            alt_fuel_share=alt_fuel_share,
            renewable_el_share=renewable_el_share,
            electricity_use_kWh=electricity_use,
            eu_export_volume=eu_export_volume,
            cbam_price_usd_2026=cbam_price_2026,
            tr_ets_price_usd_2026=tr_ets_price_2026
        )
    except Exception as e:
        st.error(f"Failed to create parameters: {e}")
        return
    
    # Initialize data manager with error handling
    data_manager = get_investment_data()
    if data_manager is None:
        st.error("Failed to initialize investment data manager")
        return
    
    if analysis_mode == "Baseline Projection":
        show_baseline_analysis(params, data_manager)
    elif analysis_mode == "Investment Optimization":
        show_investment_optimization(data_manager, params)
    else:  # Scenario Comparison
        show_scenario_comparison(data_manager, params)

def show_baseline_analysis(params, data_manager):
    """Show baseline carbon cost analysis"""
    
    # Add a button to run baseline analysis
    if st.button("📊 RUN BASELINE ANALYSIS", type="primary"):
        # Run baseline optimization
        with st.spinner("Calculating baseline carbon costs..."):
            baseline_results = run_baseline_optimization(params)
        
        if baseline_results is not None:
            # Store results in session state
            st.session_state.baseline_results = baseline_results
            st.success("Baseline analysis completed successfully!")
        else:
            st.error("Failed to complete baseline analysis")
    
    # Check if results exist in session state
    if 'baseline_results' not in st.session_state:
        st.info("Click 'RUN BASELINE ANALYSIS' to calculate carbon cost projections.")
        return
    
    baseline_results = st.session_state.baseline_results
    
    # Key metrics
    st.markdown('<div class="subheader">BASELINE CARBON COST PROJECTION</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total 11-Year Cost",
            f"${baseline_results['Total_Cost_USD'].sum():,.0f}",
            help="Total carbon-related costs 2024-2034"
        )
    
    with col2:
        st.metric(
            "Average Annual Cost",
            f"${baseline_results['Total_Cost_USD'].mean():,.0f}",
            help="Average annual carbon cost"
        )
    
    with col3:
        st.metric(
            "Peak Annual Cost",
            f"${baseline_results['Total_Cost_USD'].max():,.0f}",
            help=f"Maximum annual cost (Year {baseline_results.loc[baseline_results['Total_Cost_USD'].idxmax(), 'Year']})"
        )
    
    with col4:
        st.metric(
            "Cost per Tonne",
            f"${baseline_results['Cost_per_Tonne_USD'].mean():.2f}",
            help="Average cost per tonne cement produced"
        )
    
    # Cost breakdown chart
    st.markdown('<div class="subheader">ANNUAL COST BREAKDOWN</div>', unsafe_allow_html=True)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=baseline_results['Year'],
        y=baseline_results['CBAM_Cost_USD'],
        mode='lines+markers',
        name='CBAM Cost',
        line=dict(color='#e74c3c', width=3),
        stackgroup='one'
    ))
    
    fig.add_trace(go.Scatter(
        x=baseline_results['Year'],
        y=baseline_results['TR_ETS_Cost_USD'],
        mode='lines+markers',
        name='TR-ETS Cost',
        line=dict(color='#3498db', width=3),
        stackgroup='one'
    ))
    
    fig.add_trace(go.Scatter(
        x=baseline_results['Year'],
        y=baseline_results['Freight_Cost_USD'],
        mode='lines+markers',
        name='Freight ETS Cost',
        line=dict(color='#2ecc71', width=3),
        stackgroup='one'
    ))
    
    fig.update_layout(
        title="Carbon Cost Evolution 2024-2034",
        xaxis_title="Year",
        yaxis_title="Annual Cost (USD)",
        height=500,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Show available investments
    st.markdown('<div class="subheader">AVAILABLE DECARBONIZATION INVESTMENTS</div>', unsafe_allow_html=True)
    
    for inv in data_manager.investment_options:
        risk_class = f"risk-{inv.risks.lower()}"
        st.markdown(f"""
        <div class="investment-card {risk_class}">
            <h4>{inv.name} ({inv.category})</h4>
            <p><strong>CAPEX:</strong> ${inv.capex:,} | <strong>CO2 Reduction:</strong> {inv.co2_reduction_potential:.1f} kg CO2/t</p>
            <p><strong>TRL:</strong> {inv.trl}/9 | <strong>Risk:</strong> {inv.risks} | <strong>Timeline:</strong> {inv.implementation_timeline_months} months</p>
        </div>
        """, unsafe_allow_html=True)

def show_investment_optimization(data_manager, params):
    """Show investment optimization analysis"""
    
    st.markdown('<div class="subheader">INVESTMENT OPTIMIZATION</div>', unsafe_allow_html=True)
    
    # Investment selection
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**Select Investment Categories:**")
        
        categories = set(inv.category for inv in data_manager.investment_options)
        selected_categories = st.multiselect(
            "Investment Categories",
            categories,
            default=["EnergyEfficiency", "AlternativeFuels", "RenewableEnergy"]
        )
        
        # Filter investments by selected categories
        selected_investments = [
            inv for inv in data_manager.investment_options 
            if inv.category in selected_categories
        ]
    
    with col2:
        st.markdown("**Optimization Settings:**")
        
        budget_limit = st.number_input(
            "Budget Limit (USD)",
            min_value=0,
            max_value=500_000_000,
            value=50_000_000,
            step=5_000_000,
            help="Maximum total investment budget"
        )
        
        risk_tolerance = st.selectbox(
            "Risk Tolerance",
            ["Conservative", "Moderate", "Aggressive"],
            index=1
        )
    
    if st.button("🚀 OPTIMIZE INVESTMENTS", type="primary"):
        try:
            # Filter investments by risk tolerance
            if risk_tolerance == "Conservative":
                selected_investments = [inv for inv in selected_investments if inv.risks == "Low" and inv.trl >= 8]
            elif risk_tolerance == "Moderate":
                selected_investments = [inv for inv in selected_investments if inv.risks in ["Low", "Medium"] and inv.trl >= 7]
            # Aggressive uses all selected investments
            
            if not selected_investments:
                st.error("No investments match your criteria. Please adjust your selection.")
                return
            
            # Run optimization
            with st.spinner("Running MIP optimization..."):
                from investment_optimizer import InvestmentOptimizer, ResultsAnalyzer
                
                investment_optimizer = InvestmentOptimizer(params)
                results_analyzer = ResultsAnalyzer(params)
                
                portfolio = investment_optimizer.optimize_investments(
                    selected_investments, 
                    budget_limit if budget_limit > 0 else None
                )
                
                # Analyze results
                analysis = results_analyzer.analyze_portfolio(portfolio)
                
                # Store results in session state
                st.session_state.optimization_results = {
                    'portfolio': portfolio,
                    'analysis': analysis,
                    'selected_investments': selected_investments
                }
                
                st.success("Investment optimization completed successfully!")
                
        except Exception as e:
            st.error(f"Optimization failed: {e}")
            st.code(traceback.format_exc())
            return
    
    # Check if optimization results exist
    if 'optimization_results' not in st.session_state:
        st.info("Select investment categories and click 'OPTIMIZE INVESTMENTS' to find the optimal portfolio.")
        return
    
    # Get results from session state
    portfolio = st.session_state.optimization_results['portfolio']
    analysis = st.session_state.optimization_results['analysis']
    
    # Display results
    st.markdown('<div class="subheader">OPTIMIZATION RESULTS</div>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Selected Investments",
            f"{len(portfolio.investments)}",
            help="Number of investments selected"
        )
    
    with col2:
        st.metric(
            "Total Investment",
            f"${portfolio.total_capex:,.0f}",
            help="Total capital expenditure"
        )
    
    with col3:
        st.metric(
            "CO2 Reduction",
            f"{portfolio.co2_reduction:.1f} kg CO2/t",
            help="Total CO2 reduction per tonne cement"
        )
    
    with col4:
        st.metric(
            "Payback Period",
            f"{portfolio.payback_period:.1f} years",
            help="Investment payback period"
        )
    
    # Selected investments
    if portfolio.investments:
        st.markdown('<div class="subheader">SELECTED INVESTMENTS</div>', unsafe_allow_html=True)
        
        for inv, level in portfolio.investments:
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"**{inv.name}** ({inv.category})")
                st.markdown(f"*{inv.risks} risk, TRL {inv.trl}/9*")
            
            with col2:
                st.metric("Implementation", f"{level:.1%}")
            
            with col3:
                st.metric("CAPEX", f"${inv.capex:,.0f}")
    
    # Recommendations
    st.markdown('<div class="subheader">RECOMMENDATIONS</div>', unsafe_allow_html=True)
    
    for rec in analysis['recommendations']:
        st.markdown(f"• {rec}")

def show_scenario_comparison(data_manager, params):
    """Show scenario comparison analysis"""
    
    st.markdown('<div class="subheader">SCENARIO COMPARISON</div>', unsafe_allow_html=True)
    
    # Define scenarios
    scenarios = {
        "Conservative": {
            "investments": [inv for inv in data_manager.investment_options if inv.risks == "Low" and inv.trl >= 8],
            "description": "Low-risk, proven technologies only"
        },
        "Balanced": {
            "investments": [inv for inv in data_manager.investment_options if inv.risks in ["Low", "Medium"] and inv.trl >= 7],
            "description": "Mix of low and medium risk investments"
        },
        "Aggressive": {
            "investments": data_manager.investment_options,
            "description": "All available investments including high-risk options"
        }
    }
    
    # Run scenarios
    if st.button("🔍 COMPARE SCENARIOS", type="primary"):
        try:
            with st.spinner("Running scenario analysis..."):
                from investment_optimizer import InvestmentOptimizer, ResultsAnalyzer
                
                investment_optimizer = InvestmentOptimizer(params)
                results_analyzer = ResultsAnalyzer(params)
                
                results = {}
                
                for scenario_name, scenario_data in scenarios.items():
                    if scenario_data["investments"]:
                        portfolio = investment_optimizer.optimize_investments(scenario_data["investments"])
                        analysis = results_analyzer.analyze_portfolio(portfolio)
                        
                        results[scenario_name] = {
                            "portfolio": portfolio,
                            "analysis": analysis,
                            "description": scenario_data["description"]
                        }
            
            # Store results in session state
            st.session_state.scenario_results = results
            st.success("Scenario comparison completed successfully!")
            
        except Exception as e:
            st.error(f"Scenario comparison failed: {e}")
            st.code(traceback.format_exc())
            return
    
    # Check if scenario results exist
    if 'scenario_results' not in st.session_state:
        st.info("Click 'COMPARE SCENARIOS' to run scenario analysis.")
        return
    
    results = st.session_state.scenario_results
    
    # Display comparison
    st.markdown('<div class="subheader">SCENARIO COMPARISON RESULTS</div>', unsafe_allow_html=True)
    
    # Create comparison table
    comparison_data = []
    for scenario_name, scenario_results in results.items():
        portfolio = scenario_results["portfolio"]
        analysis = scenario_results["analysis"]
        
        comparison_data.append({
            "Scenario": scenario_name,
            "Description": scenario_results["description"],
            "Investments": len(portfolio.investments),
            "Total CAPEX": f"${portfolio.total_capex:,.0f}",
            "CO2 Reduction": f"{portfolio.co2_reduction:.1f} kg CO2/t",
            "Payback Period": f"{portfolio.payback_period:.1f} years",
            "Risk Level": analysis['risk_assessment']['portfolio_risk_level'],
            "NPV Savings": f"${portfolio.npv_savings:,.0f}"
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    st.dataframe(comparison_df, use_container_width=True)
    
    # Best scenario recommendation
    st.markdown('<div class="subheader">RECOMMENDED SCENARIO</div>', unsafe_allow_html=True)
    
    # Find best scenario based on NPV
    best_scenario = max(results.items(), key=lambda x: x[1]["portfolio"].npv_savings)
    
    st.success(f"""
    **Recommended Scenario: {best_scenario[0]}**
    
    {best_scenario[1]["description"]}
    
    • Total Investment: ${best_scenario[1]["portfolio"].total_capex:,.0f}
    • CO2 Reduction: {best_scenario[1]["portfolio"].co2_reduction:.1f} kg CO2/t
    • Payback Period: {best_scenario[1]["portfolio"].payback_period:.1f} years
    • Risk Level: {best_scenario[1]["analysis"]["risk_assessment"]["portfolio_risk_level"]}
    """)

if __name__ == "__main__":
    main() 