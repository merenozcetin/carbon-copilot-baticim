#!/usr/bin/env python3
"""
Demo script for Investment Optimization Engine
Shows the system in action with sample scenarios
"""

import pandas as pd
from carbon_optimizer import CarbonOptimizer, CarbonParameters
from investment_optimizer import (
    InvestmentDataManager, InvestmentOptimizer, ResultsAnalyzer
)

def demo_investment_optimization():
    """Demonstrate the investment optimization engine"""
    
    print("=== CARBON TAX COPILOT: INVESTMENT OPTIMIZATION ENGINE ===\n")
    
    # 1. Initialize with Batıçim parameters
    print("1. INITIALIZING WITH BATÇIM PARAMETERS")
    params = CarbonParameters()
    print(f"   Plant capacity: {params.plant_capacity_tpa:,} t/yr")
    print(f"   Current CO2 intensity: {params.co2_process_intensity} kg CO2/t clinker")
    print(f"   EU export volume: {params.eu_export_volume:,} t/yr")
    print(f"   Current alt fuel share: {params.alt_fuel_share:.1%}")
    print(f"   Current renewable share: {params.renewable_el_share:.1%}")
    
    # 2. Calculate baseline carbon costs
    print("\n2. CALCULATING BASELINE CARBON COSTS")
    baseline_optimizer = CarbonOptimizer(params)
    baseline_results = baseline_optimizer.run_optimization()
    baseline_total = baseline_results['Total_Cost_USD'].sum()
    print(f"   Total 11-year baseline cost: ${baseline_total:,.0f}")
    print(f"   Average annual cost: ${baseline_total/11:,.0f}")
    print(f"   Peak annual cost: ${baseline_results['Total_Cost_USD'].max():,.0f}")
    
    # 3. Load investment options
    print("\n3. LOADING INVESTMENT OPTIONS")
    data_manager = InvestmentDataManager()
    all_investments = data_manager.investment_options
    high_priority = data_manager.get_high_priority_investments()
    
    print(f"   Total investment options: {len(all_investments)}")
    print(f"   High-priority options: {len(high_priority)}")
    
    # Print investment options
    print("\n   AVAILABLE INVESTMENTS:")
    for inv in all_investments:
        print(f"   • {inv.name} ({inv.category})")
        print(f"     - CAPEX: ${inv.capex:,}")
        print(f"     - CO2 reduction: {inv.co2_reduction_potential:.1f} kg CO2/t")
        print(f"     - TRL: {inv.trl}/9, Risk: {inv.risks}")
    
    # 4. Run optimization scenarios
    print("\n4. RUNNING OPTIMIZATION SCENARIOS")
    optimizer = InvestmentOptimizer(params)
    
    # Scenario 1: High-priority investments only
    print("\n   SCENARIO 1: HIGH-PRIORITY INVESTMENTS")
    if high_priority:
        portfolio_1 = optimizer.optimize_investments(high_priority)
        print(f"   • Selected investments: {len(portfolio_1.investments)}")
        print(f"   • Total CAPEX: ${portfolio_1.total_capex:,.0f}")
        print(f"   • CO2 reduction: {portfolio_1.co2_reduction:.1f} kg CO2/t")
        print(f"   • Payback period: {portfolio_1.payback_period:.1f} years")
        
        if portfolio_1.investments:
            print("   • Selected investments:")
            for inv, level in portfolio_1.investments:
                print(f"     - {inv.name}: {level:.1%} implementation")
    
    # Scenario 2: Energy efficiency focus
    print("\n   SCENARIO 2: ENERGY EFFICIENCY FOCUS")
    energy_investments = data_manager.get_investments_by_category("EnergyEfficiency")
    portfolio_2 = optimizer.optimize_investments(energy_investments)
    print(f"   • Selected investments: {len(portfolio_2.investments)}")
    print(f"   • Total CAPEX: ${portfolio_2.total_capex:,.0f}")
    print(f"   • CO2 reduction: {portfolio_2.co2_reduction:.1f} kg CO2/t")
    print(f"   • Payback period: {portfolio_2.payback_period:.1f} years")
    
    # Scenario 3: Alternative fuels focus
    print("\n   SCENARIO 3: ALTERNATIVE FUELS FOCUS")
    alt_fuel_investments = data_manager.get_investments_by_category("AlternativeFuels")
    portfolio_3 = optimizer.optimize_investments(alt_fuel_investments)
    print(f"   • Selected investments: {len(portfolio_3.investments)}")
    print(f"   • Total CAPEX: ${portfolio_3.total_capex:,.0f}")
    print(f"   • CO2 reduction: {portfolio_3.co2_reduction:.1f} kg CO2/t")
    print(f"   • Payback period: {portfolio_3.payback_period:.1f} years")
    
    # 5. Analyze best portfolio
    print("\n5. ANALYZING BEST PORTFOLIO")
    
    # Choose the portfolio with best NPV
    portfolios = [
        ("High Priority", portfolio_1 if high_priority else portfolio_2),
        ("Energy Efficiency", portfolio_2),
        ("Alternative Fuels", portfolio_3)
    ]
    
    best_portfolio = max(portfolios, key=lambda x: x[1].npv_savings)
    print(f"   Best portfolio: {best_portfolio[0]}")
    
    # Detailed analysis
    analyzer = ResultsAnalyzer(params)
    analysis = analyzer.analyze_portfolio(best_portfolio[1])
    
    print("\n   DETAILED ANALYSIS:")
    print(f"   • Total investments: {analysis['investment_summary']['total_investments']}")
    print(f"   • Total CAPEX: ${analysis['investment_summary']['total_capex']:,.0f}")
    print(f"   • NPV savings: ${analysis['investment_summary']['npv_savings']:,.0f}")
    print(f"   • CO2 reduction: {analysis['investment_summary']['co2_reduction']:.1f} kg CO2/t")
    
    # Category breakdown
    print("\n   CATEGORY BREAKDOWN:")
    for category, data in analysis['category_breakdown'].items():
        print(f"   • {category}:")
        print(f"     - Investments: {', '.join(data['investments'])}")
        print(f"     - CAPEX: ${data['total_capex']:,.0f}")
        print(f"     - CO2 reduction: {data['total_co2_reduction']:.1f} kg CO2/t")
    
    # Risk assessment
    print(f"\n   RISK ASSESSMENT:")
    print(f"   • Portfolio risk level: {analysis['risk_assessment']['portfolio_risk_level']}")
    print(f"   • High-risk investments: {analysis['risk_assessment']['high_risk_investments']}")
    
    # Recommendations
    print("\n   RECOMMENDATIONS:")
    for rec in analysis['recommendations']:
        print(f"   • {rec}")
    
    # 6. Calculate carbon cost savings
    print("\n6. CALCULATING CARBON COST SAVINGS")
    
    # Apply best portfolio to parameters
    modified_params = params
    for inv, level in best_portfolio[1].investments:
        modified_params = optimizer.calculate_investment_impact(inv, level)
    
    # Calculate new carbon costs
    modified_optimizer = CarbonOptimizer(modified_params)
    modified_results = modified_optimizer.run_optimization()
    modified_total = modified_results['Total_Cost_USD'].sum()
    
    carbon_savings = baseline_total - modified_total
    total_cost_including_investments = modified_total + best_portfolio[1].total_capex
    net_savings = baseline_total - total_cost_including_investments
    
    print(f"   • Baseline carbon costs: ${baseline_total:,.0f}")
    print(f"   • Modified carbon costs: ${modified_total:,.0f}")
    print(f"   • Carbon cost savings: ${carbon_savings:,.0f}")
    print(f"   • Investment costs: ${best_portfolio[1].total_capex:,.0f}")
    print(f"   • Net savings: ${net_savings:,.0f}")
    print(f"   • ROI: {(carbon_savings / best_portfolio[1].total_capex * 100):.1f}%")
    
    # 7. Implementation timeline
    print("\n7. IMPLEMENTATION TIMELINE")
    for year, investments in best_portfolio[1].implementation_schedule.items():
        if investments:
            print(f"   • {year}: {', '.join(investments)}")
    
    print("\n=== OPTIMIZATION COMPLETE ===")

if __name__ == "__main__":
    demo_investment_optimization()