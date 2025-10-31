#!/usr/bin/env python3
"""
Enhanced Batıçim Cement — 2025-2034 Carbon-Cost & Economic Optimizer
Extended decision-support tool including production costs, FOB pricing, and comprehensive economic analysis
"""

import json
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass
import matplotlib.pyplot as plt
import seaborn as sns
from carbon_optimizer import CarbonParameters, CarbonOptimizer

@dataclass
class EnhancedCarbonParameters(CarbonParameters):
    """Enhanced parameters including production costs and FOB pricing"""
    
    # Production cost parameters (USD/tonne cement, based on industry averages)
    raw_material_cost_per_tonne: float = 45.0    # USD/ton cement (limestone, clay, gypsum, additives)
    thermal_energy_cost_per_GJ: float = 5.2      # USD/GJ for fuel (coal/petcoke price)
    electricity_cost_per_kWh: float = 0.13       # USD/kWh (grid electricity)
    other_opex_per_tonne: float = 20.0           # USD/ton (labor, maintenance, admin, etc.)
    
    # FOB pricing parameters
    fob_price_usd_per_tonne: float = 66.0        # USD/ton cement FOB 2024 baseline
    price_escalation_rate: float = 0.03          # 3% annual price increase
    eu_market_price_premium: float = 0.0         # 0% by default (user can adjust)
    
    # Cost escalation rates (annual %)
    raw_material_escalation: float = 0.025       # 2.5% per year
    energy_cost_escalation: float = 0.04         # 4% per year
    opex_escalation: float = 0.035               # 3.5% per year
    
    # Economic analysis parameters
    discount_rate: float = 0.08                  # 8% discount rate for NPV calculations
    capacity_utilization: float = 1.0            # 100% capacity utilization
    
    # Market segmentation (optional for advanced analysis)
    eu_export_share: float = 0.37                # 37% of production exported to EU (subject to CBAM)
    domestic_share: float = 0.63                 # 63% sold domestically
    
    def __post_init__(self):
        super().__post_init__()
        # Validate that market shares sum to 1.0
        if abs(self.eu_export_share + self.domestic_share - 1.0) > 0.01:
            raise ValueError("EU export share and domestic share must sum to 1.0")


class ProductionCostModel:
    """Model for calculating detailed production costs with escalation"""
    
    def __init__(self, params: EnhancedCarbonParameters):
        self.params = params
        self.base_year = 2024
        
    def calculate_raw_material_cost(self, year: int) -> float:
        """Calculate raw material cost per tonne for given year"""
        years_diff = year - self.base_year
        escalated_cost = self.params.raw_material_cost_per_tonne * \
                        (1 + self.params.raw_material_escalation) ** years_diff
        return escalated_cost
    
    def calculate_fuel_cost(self, year: int) -> float:
        """Calculate fuel cost per tonne cement for given year"""
        years_diff = year - self.base_year
        escalated_fuel_price = self.params.thermal_energy_cost_per_GJ * \
                              (1 + self.params.energy_cost_escalation) ** years_diff
        
        # Convert from cost per GJ to cost per tonne cement
        # Using thermal energy intensity and clinker ratio
        fuel_cost_per_tonne = (escalated_fuel_price * 
                              self.params.thermal_energy_MJ / 1000 * 
                              self.params.clinker_ratio)
        return fuel_cost_per_tonne
    
    def calculate_electricity_cost(self, year: int) -> float:
        """Calculate electricity cost per tonne cement for given year"""
        years_diff = year - self.base_year
        escalated_electricity_price = self.params.electricity_cost_per_kWh * \
                                     (1 + self.params.energy_cost_escalation) ** years_diff
        
        # Convert from cost per kWh to cost per tonne cement
        electricity_cost_per_tonne = (escalated_electricity_price * 
                                     self.params.electricity_use_kWh)
        return electricity_cost_per_tonne
    
    def calculate_other_opex(self, year: int) -> float:
        """Calculate other operating expenses per tonne for given year"""
        years_diff = year - self.base_year
        escalated_opex = self.params.other_opex_per_tonne * \
                        (1 + self.params.opex_escalation) ** years_diff
        return escalated_opex
    
    def calculate_total_production_cost(self, year: int) -> Dict[str, float]:
        """Calculate total production cost breakdown for given year"""
        raw_material_cost = self.calculate_raw_material_cost(year)
        fuel_cost = self.calculate_fuel_cost(year)
        electricity_cost = self.calculate_electricity_cost(year)
        other_opex = self.calculate_other_opex(year)
        
        total_cost = raw_material_cost + fuel_cost + electricity_cost + other_opex
        
        return {
            'raw_material_cost': raw_material_cost,
            'fuel_cost': fuel_cost,
            'electricity_cost': electricity_cost,
            'other_opex': other_opex,
            'total_production_cost': total_cost
        }
    
    def calculate_annual_production_cost(self, year: int) -> float:
        """Calculate total annual production cost for the plant"""
        cost_per_tonne = self.calculate_total_production_cost(year)['total_production_cost']
        annual_production = self.params.plant_capacity_tpa * self.params.capacity_utilization
        return cost_per_tonne * annual_production


class FOBPricingModel:
    """Model for calculating FOB pricing with market differentiation"""
    
    def __init__(self, params: EnhancedCarbonParameters):
        self.params = params
        self.base_year = 2024
        
    def calculate_base_fob_price(self, year: int) -> float:
        """Calculate base FOB price for given year with escalation"""
        years_diff = year - self.base_year
        escalated_price = self.params.fob_price_usd_per_tonne * \
                         (1 + self.params.price_escalation_rate) ** years_diff
        return escalated_price
    
    def calculate_eu_market_price(self, year: int) -> float:
        """Calculate EU market price including premium/discount"""
        base_price = self.calculate_base_fob_price(year)
        eu_price = base_price * (1 + self.params.eu_market_price_premium)
        return eu_price
    
    def calculate_cbam_impact(self, year: int, co2_intensity: float) -> float:
        """Calculate CBAM cost impact on EU sales (cost to buyer, affects competitiveness)"""
        if year < 2026:
            return 0.0
        
        # Estimate CBAM cost based on CO2 intensity and carbon price gap
        # This is a simplified calculation - actual CBAM is more complex
        eu_carbon_price = 90 * (1.05 ** (year - 2026))  # Escalating from $90 in 2026
        tr_carbon_price = 9 * (1.05 ** (year - 2026))   # Turkey ETS price
        
        carbon_price_gap = max(0, eu_carbon_price - tr_carbon_price)
        cbam_cost = co2_intensity * carbon_price_gap
        
        return cbam_cost
    
    def calculate_weighted_average_price(self, year: int, co2_intensity: float) -> Dict[str, float]:
        """Calculate weighted average FOB price considering market mix"""
        base_price = self.calculate_base_fob_price(year)
        eu_price = self.calculate_eu_market_price(year)
        cbam_impact = self.calculate_cbam_impact(year, co2_intensity)
        
        # Effective EU price after CBAM impact (assumes some pass-through to seller)
        effective_eu_price = eu_price - (cbam_impact * 0.5)  # 50% pass-through assumption
        
        # Weighted average price
        weighted_price = (self.params.domestic_share * base_price + 
                         self.params.eu_export_share * effective_eu_price)
        
        return {
            'base_fob_price': base_price,
            'eu_market_price': eu_price,
            'cbam_impact': cbam_impact,
            'effective_eu_price': effective_eu_price,
            'weighted_average_price': weighted_price
        }
    
    def calculate_annual_revenue(self, year: int, co2_intensity: float) -> float:
        """Calculate total annual revenue for the plant"""
        pricing = self.calculate_weighted_average_price(year, co2_intensity)
        annual_production = self.params.plant_capacity_tpa * self.params.capacity_utilization
        return pricing['weighted_average_price'] * annual_production


class EconomicAnalyzer:
    """Comprehensive economic analysis engine"""
    
    def __init__(self, params: EnhancedCarbonParameters):
        self.params = params
        self.cost_model = ProductionCostModel(params)
        self.pricing_model = FOBPricingModel(params)
        self.carbon_optimizer = CarbonOptimizer(params)
        
    def analyze_baseline_scenario(self, years: List[int]) -> pd.DataFrame:
        """Analyze baseline scenario with no investments"""
        results = []
        
        for year in years:
            # Calculate emissions
            emissions = self.carbon_optimizer.calculate_co2_emissions(year)
            co2_intensity = emissions['total_co2'] / self.params.plant_capacity_tpa
            
            # Calculate carbon costs
            carbon_costs = self.carbon_optimizer.calculate_annual_costs(year)
            
            # Calculate production costs
            production_costs = self.cost_model.calculate_total_production_cost(year)
            annual_production_cost = self.cost_model.calculate_annual_production_cost(year)
            
            # Calculate revenues
            pricing = self.pricing_model.calculate_weighted_average_price(year, co2_intensity)
            annual_revenue = self.pricing_model.calculate_annual_revenue(year, co2_intensity)
            
            # Calculate profit
            total_carbon_cost = carbon_costs['total_cost_usd']
            gross_profit = annual_revenue - annual_production_cost - total_carbon_cost
            profit_margin = (gross_profit / annual_revenue) * 100 if annual_revenue > 0 else 0
            
            results.append({
                'year': year,
                'annual_production': self.params.plant_capacity_tpa * self.params.capacity_utilization,
                'co2_intensity': co2_intensity,
                'raw_material_cost_per_tonne': production_costs['raw_material_cost'],
                'fuel_cost_per_tonne': production_costs['fuel_cost'],
                'electricity_cost_per_tonne': production_costs['electricity_cost'],
                'other_opex_per_tonne': production_costs['other_opex'],
                'total_production_cost_per_tonne': production_costs['total_production_cost'],
                'annual_production_cost': annual_production_cost,
                'fob_price_per_tonne': pricing['weighted_average_price'],
                'cbam_impact_per_tonne': pricing['cbam_impact'],
                'annual_revenue': annual_revenue,
                'annual_carbon_cost': total_carbon_cost,
                'carbon_cost_per_tonne': total_carbon_cost / (self.params.plant_capacity_tpa * self.params.capacity_utilization),
                'gross_profit': gross_profit,
                'profit_margin_pct': profit_margin,
                'total_cost_per_tonne': production_costs['total_production_cost'] + 
                                       (total_carbon_cost / (self.params.plant_capacity_tpa * self.params.capacity_utilization))
            })
        
        return pd.DataFrame(results)
    
    def calculate_breakeven_analysis(self, year: int) -> Dict[str, float]:
        """Calculate breakeven metrics for a given year"""
        # Calculate costs
        production_costs = self.cost_model.calculate_total_production_cost(year)
        emissions = self.carbon_optimizer.calculate_co2_emissions(year)
        carbon_costs = self.carbon_optimizer.calculate_annual_costs(year)
        
        annual_production = self.params.plant_capacity_tpa * self.params.capacity_utilization
        carbon_cost_per_tonne = carbon_costs['total_cost_usd'] / annual_production
        
        # Breakeven FOB price
        breakeven_fob_price = production_costs['total_production_cost'] + carbon_cost_per_tonne
        
        # Current FOB price
        current_pricing = self.pricing_model.calculate_weighted_average_price(
            year, emissions['total_co2'] / self.params.plant_capacity_tpa
        )
        current_fob_price = current_pricing['weighted_average_price']
        
        # Margin analysis
        margin_per_tonne = current_fob_price - breakeven_fob_price
        margin_pct = (margin_per_tonne / current_fob_price) * 100 if current_fob_price > 0 else 0
        
        return {
            'breakeven_fob_price': breakeven_fob_price,
            'current_fob_price': current_fob_price,
            'margin_per_tonne': margin_per_tonne,
            'margin_pct': margin_pct,
            'production_cost_per_tonne': production_costs['total_production_cost'],
            'carbon_cost_per_tonne': carbon_cost_per_tonne
        }
    
    def calculate_npv(self, cash_flows: List[float], discount_rate: Optional[float] = None) -> float:
        """Calculate Net Present Value of cash flows"""
        if discount_rate is None:
            discount_rate = self.params.discount_rate
        
        npv = 0
        for year, cash_flow in enumerate(cash_flows):
            npv += cash_flow / (1 + discount_rate) ** year
        
        return npv
    
    def calculate_investment_metrics(self, baseline_results: pd.DataFrame, 
                                   optimized_results: pd.DataFrame,
                                   investment_capex: float) -> Dict[str, float]:
        """Calculate investment financial metrics"""
        # Calculate annual savings
        baseline_profits = baseline_results['gross_profit'].values
        optimized_profits = optimized_results['gross_profit'].values
        annual_savings = optimized_profits - baseline_profits
        
        # Calculate payback period
        cumulative_savings = np.cumsum(annual_savings)
        payback_years = np.where(cumulative_savings >= investment_capex)[0]
        payback_period = payback_years[0] + 1 if len(payback_years) > 0 else float('inf')
        
        # Calculate NPV
        cash_flows = [-investment_capex] + annual_savings.tolist()
        npv = self.calculate_npv(cash_flows)
        
        # Calculate IRR (simplified approximation)
        # For more accurate IRR, would need scipy.optimize or numpy_financial
        irr = self.approximate_irr(cash_flows)
        
        return {
            'investment_capex': investment_capex,
            'annual_savings_avg': np.mean(annual_savings),
            'total_savings': np.sum(annual_savings),
            'payback_period': payback_period,
            'npv': npv,
            'irr': irr
        }
    
    def approximate_irr(self, cash_flows: List[float]) -> float:
        """Approximate IRR calculation using bisection method"""
        def npv_at_rate(rate):
            return sum(cf / (1 + rate) ** i for i, cf in enumerate(cash_flows))
        
        # Simple approximation - for production use, implement proper IRR calculation
        if sum(cash_flows[1:]) <= 0:
            return -1.0  # No positive cash flows
        
        # Try different rates
        for rate in np.arange(0.01, 0.50, 0.01):
            if npv_at_rate(rate) <= 0:
                return rate - 0.01
        
        return 0.50  # Cap at 50%


def main():
    """Test the enhanced economic analysis"""
    print("=== Enhanced Batıçim Cement Economic Analysis ===")
    
    # Initialize with enhanced parameters
    params = EnhancedCarbonParameters()
    analyzer = EconomicAnalyzer(params)
    
    # Analyze baseline scenario
    years = list(range(2024, 2035))
    baseline_results = analyzer.analyze_baseline_scenario(years)
    
    print("\n=== Baseline Economic Analysis ===")
    print(f"Total Revenue (2024-2034): ${baseline_results['annual_revenue'].sum():,.0f}")
    print(f"Total Production Cost (2024-2034): ${baseline_results['annual_production_cost'].sum():,.0f}")
    print(f"Total Carbon Cost (2024-2034): ${baseline_results['annual_carbon_cost'].sum():,.0f}")
    print(f"Total Profit (2024-2034): ${baseline_results['gross_profit'].sum():,.0f}")
    print(f"Average Profit Margin: {baseline_results['profit_margin_pct'].mean():.1f}%")
    
    # Breakeven analysis for 2030
    breakeven_2030 = analyzer.calculate_breakeven_analysis(2030)
    print(f"\n=== 2030 Breakeven Analysis ===")
    print(f"Breakeven FOB Price: ${breakeven_2030['breakeven_fob_price']:.2f}/tonne")
    print(f"Current FOB Price: ${breakeven_2030['current_fob_price']:.2f}/tonne")
    print(f"Margin: ${breakeven_2030['margin_per_tonne']:.2f}/tonne ({breakeven_2030['margin_pct']:.1f}%)")
    
    # Save results
    baseline_results.to_csv('enhanced_baseline_analysis.csv', index=False)
    print(f"\nResults saved to enhanced_baseline_analysis.csv")


if __name__ == "__main__":
    main()