#!/usr/bin/env python3
"""
Investment Optimization Engine for Carbon Tax Copilot
Mixed Integer Programming approach for decarbonization investment decisions
"""

import pulp
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from carbon_optimizer import CarbonOptimizer, CarbonParameters
import copy

@dataclass
class InvestmentOption:
    """Represents a single decarbonization investment option"""
    name: str
    category: str  # AlternativeFuels, RenewableEnergy, ClinkerSubstitution, etc.
    capex: float  # Capital cost in USD
    opex_impact: float  # Annual operating cost impact (negative = savings)
    max_impact: float  # Maximum achievable impact (0-1 for ratios, absolute for others)
    param_affected: str  # Which CarbonParameters field this affects
    implementation_timeline_months: int
    co2_reduction_potential: float  # kg CO2 reduction per unit
    trl: int  # Technology Readiness Level (1-9)
    risks: str  # Risk description
    confidence: str  # Confidence level (Low/Medium/High)
    supply_constraints: Optional[Dict] = None  # Supply limits by year
    energy_penalty: Optional[Dict] = None  # Energy consumption changes
    mutually_exclusive_group: Optional[str] = None  # Group of mutually exclusive options

@dataclass
class InvestmentPortfolio:
    """Represents an optimized portfolio of investments"""
    investments: List[Tuple[InvestmentOption, float]]  # (investment, implementation_level)
    implementation_schedule: Dict[int, List[str]]  # Year -> list of investment names
    total_capex: float
    total_opex_impact: float
    co2_reduction: float
    npv_savings: float
    payback_period: float

class InvestmentDataManager:
    """Manages investment data based on research"""
    
    def __init__(self):
        self.investment_options = self._create_investment_options()
    
    def _create_investment_options(self) -> List[InvestmentOption]:
        """Create investment options from research data"""
        return [
            # Energy Efficiency (High TRL, good ROI)
            InvestmentOption(
                name="VRM_Grinding",
                category="EnergyEfficiency",
                capex=4_000_000,
                opex_impact=-200_000,  # Annual savings
                max_impact=10.0,  # 10 kWh/t reduction
                param_affected="electricity_use_kWh",
                implementation_timeline_months=12,
                co2_reduction_potential=4.0,  # kg CO2/t cement
                trl=9,
                risks="Low",
                confidence="High"
            ),
            
            InvestmentOption(
                name="Kiln_Optimization",
                category="EnergyEfficiency", 
                capex=10_000_000,
                opex_impact=-500_000,  # Annual savings
                max_impact=150.0,  # 150 MJ/t reduction
                param_affected="thermal_energy_MJ",
                implementation_timeline_months=6,
                co2_reduction_potential=11.0,  # kg CO2/t cement
                trl=9,
                risks="Low",
                confidence="High"
            ),
            
            # Alternative Fuels (High TRL, significant CO2 reduction)
            InvestmentOption(
                name="Biomass_RDF",
                category="AlternativeFuels",
                capex=4_400_000,  # $2.5/t cement capacity
                opex_impact=-1_759_584,  # Fuel cost savings
                max_impact=0.5,  # 50% max thermal share
                param_affected="alt_fuel_share", 
                implementation_timeline_months=18,
                co2_reduction_potential=120.0,  # kg CO2/t cement at 50%
                trl=9,
                risks="Medium",
                confidence="Medium"
            ),
            
            InvestmentOption(
                name="Waste_Heat_Recovery",
                category="AlternativeFuels",
                capex=14_076_672,  # $8/t cement capacity
                opex_impact=-1_759_584,  # Electricity cost savings
                max_impact=25.0,  # 25 kWh/t generation
                param_affected="electricity_use_kWh",
                implementation_timeline_months=24,
                co2_reduction_potential=10.0,  # kg CO2/t cement
                trl=9,
                risks="Medium", 
                confidence="Medium"
            ),
            
            # Renewable Energy (High TRL, moderate impact)
            InvestmentOption(
                name="Solar_PV",
                category="RenewableEnergy",
                capex=18_475_600,  # $700/kW * 26.4 MW
                opex_impact=0,
                max_impact=0.15,  # 15% max electricity share
                param_affected="renewable_el_share",
                implementation_timeline_months=9,
                co2_reduction_potential=3.0,  # kg CO2/t cement
                trl=9,
                risks="Low",
                confidence="High"
            ),
            
            InvestmentOption(
                name="Wind_PPA",
                category="RenewableEnergy",
                capex=0,  # PPA model
                opex_impact=440_000,  # $0.05/kWh premium
                max_impact=0.5,  # 50% max electricity share
                param_affected="renewable_el_share",
                implementation_timeline_months=24,
                co2_reduction_potential=10.0,  # kg CO2/t cement
                trl=9,
                risks="Medium",
                confidence="Medium"
            ),
            
            # Clinker Substitution (Medium-High TRL)
            InvestmentOption(
                name="LC3_Calcined_Clay",
                category="ClinkerSubstitution",
                capex=14_076_672,  # $8/t cement capacity
                opex_impact=0,
                max_impact=0.5,  # 50% max replacement
                param_affected="clinker_ratio",
                implementation_timeline_months=30,
                co2_reduction_potential=452.0,  # kg CO2/t cement at 50%
                trl=7,
                risks="Medium",
                confidence="Medium"
            ),
            
            InvestmentOption(
                name="GGBS_Slag",
                category="ClinkerSubstitution",
                capex=0,  # Supply contract
                opex_impact=52_788_000,  # $30/t delivered
                max_impact=0.3,  # 30% max replacement
                param_affected="clinker_ratio",
                implementation_timeline_months=6,
                co2_reduction_potential=271.0,  # kg CO2/t cement at 30%
                trl=9,
                risks="Medium",
                confidence="Medium",
                supply_constraints={year: 100_000 for year in range(2024, 2035)}  # 0.1 Mt/year
            ),
            
            # Carbon Capture (Lower TRL, high cost)
            InvestmentOption(
                name="Post_Combustion_CC",
                category="CarbonCapture",
                capex=211_146_000,  # $120/tCO2/yr * 1.76 MtCO2/yr
                opex_impact=35_000_000,  # High operating costs
                max_impact=0.9,  # 90% capture rate
                param_affected="co2_process_intensity",
                implementation_timeline_months=48,
                co2_reduction_potential=814.0,  # kg CO2/t cement at 90%
                trl=6,
                risks="High",
                confidence="Low"
            )
        ]
    
    def get_investment_by_name(self, name: str) -> Optional[InvestmentOption]:
        """Get investment option by name"""
        for inv in self.investment_options:
            if inv.name == name:
                return inv
        return None
    
    def get_investments_by_category(self, category: str) -> List[InvestmentOption]:
        """Get all investments in a category"""
        return [inv for inv in self.investment_options if inv.category == category]
    
    def get_high_priority_investments(self) -> List[InvestmentOption]:
        """Get high TRL, cost-effective investments"""
        return [inv for inv in self.investment_options if inv.trl >= 8 and inv.confidence == "High"]

class ConstraintManager:
    """Manages optimization constraints"""
    
    def __init__(self, params: CarbonParameters):
        self.params = params
        self.years = list(range(2024, 2035))
    
    def apply_technical_constraints(self, prob: pulp.LpProblem, invest_vars: Dict, 
                                   level_vars: Dict, investments: List[InvestmentOption]):
        """Apply technical constraints to the optimization problem"""
        
        # Maximum implementation level constraints
        for inv in investments:
            if inv.param_affected in ["alt_fuel_share", "renewable_el_share", "clinker_ratio"]:
                # Ratio constraints (0-1)
                prob += level_vars[inv.name] <= inv.max_impact
            else:
                # Absolute constraints
                prob += level_vars[inv.name] <= inv.max_impact * invest_vars[inv.name]
        
        # Supply constraints
        for inv in investments:
            if inv.supply_constraints:
                for year, limit in inv.supply_constraints.items():
                    # Add supply constraint for each year
                    prob += level_vars[inv.name] * self.params.plant_capacity_tpa <= limit
        
        # Mutually exclusive constraints
        exclusive_groups = {}
        for inv in investments:
            if inv.mutually_exclusive_group:
                if inv.mutually_exclusive_group not in exclusive_groups:
                    exclusive_groups[inv.mutually_exclusive_group] = []
                exclusive_groups[inv.mutually_exclusive_group].append(inv.name)
        
        for group, inv_names in exclusive_groups.items():
            prob += pulp.lpSum([invest_vars[name] for name in inv_names]) <= 1
    
    def apply_timing_constraints(self, prob: pulp.LpProblem, timing_vars: Dict, 
                               investments: List[InvestmentOption]):
        """Apply implementation timing constraints"""
        
        for inv in investments:
            earliest_year = 2024 + (inv.implementation_timeline_months // 12)
            for year in self.years:
                if year < earliest_year:
                    prob += timing_vars[inv.name, year] == 0
    
    def apply_budget_constraints(self, prob: pulp.LpProblem, invest_vars: Dict, 
                               investments: List[InvestmentOption], annual_budget: Optional[float] = None):
        """Apply budget constraints if specified"""
        
        if annual_budget:
            for year in self.years:
                # Annual capex constraint
                annual_capex = pulp.lpSum([
                    invest_vars[inv.name] * inv.capex / 3  # Spread capex over 3 years
                    for inv in investments
                ])
                prob += annual_capex <= annual_budget

class InvestmentOptimizer:
    """Main MIP optimization engine for investment decisions"""
    
    def __init__(self, base_params: CarbonParameters):
        self.base_params = base_params
        self.data_manager = InvestmentDataManager()
        self.constraint_manager = ConstraintManager(base_params)
        self.years = list(range(2024, 2035))
    
    def calculate_investment_impact(self, investment: InvestmentOption, 
                                  level: float) -> CarbonParameters:
        """Calculate the impact of an investment on carbon parameters"""
        
        # Create a copy of base parameters
        modified_params = copy.deepcopy(self.base_params)
        
        # Apply investment impact based on the parameter affected
        if investment.param_affected == "alt_fuel_share":
            modified_params.alt_fuel_share = min(1.0, 
                modified_params.alt_fuel_share + level)
        elif investment.param_affected == "renewable_el_share":
            modified_params.renewable_el_share = min(1.0, 
                modified_params.renewable_el_share + level)
        elif investment.param_affected == "clinker_ratio":
            modified_params.clinker_ratio = max(0.6, 
                modified_params.clinker_ratio - level)
        elif investment.param_affected == "electricity_use_kWh":
            modified_params.electricity_use_kWh = max(50, 
                modified_params.electricity_use_kWh - level)
        elif investment.param_affected == "thermal_energy_MJ":
            modified_params.thermal_energy_MJ = max(3000, 
                modified_params.thermal_energy_MJ - level)
        elif investment.param_affected == "co2_process_intensity":
            modified_params.co2_process_intensity = max(700, 
                modified_params.co2_process_intensity * (1 - level))
        
        return modified_params
    
    def optimize_investments(self, investments: List[InvestmentOption], 
                           budget_limit: Optional[float] = None) -> InvestmentPortfolio:
        """Run MIP optimization to find optimal investment portfolio"""
        
        # Create optimization problem
        prob = pulp.LpProblem("Carbon_Investment_Optimization", pulp.LpMinimize)
        
        # Decision variables
        invest_vars = {}  # Binary: invest in option i
        level_vars = {}   # Continuous: implementation level for option i
        timing_vars = {}  # Binary: implement in year t
        
        for inv in investments:
            invest_vars[inv.name] = pulp.LpVariable(f"invest_{inv.name}", cat='Binary')
            level_vars[inv.name] = pulp.LpVariable(f"level_{inv.name}", 
                                                 lowBound=0, upBound=1, cat='Continuous')
            
            for year in self.years:
                timing_vars[inv.name, year] = pulp.LpVariable(f"timing_{inv.name}_{year}", 
                                                            cat='Binary')
        
        # Calculate baseline carbon costs
        baseline_optimizer = CarbonOptimizer(self.base_params)
        baseline_results = baseline_optimizer.run_optimization()
        baseline_total_cost = baseline_results['Total_Cost_USD'].sum()
        
        # Objective function: Minimize total cost (carbon costs + investment costs)
        total_capex = pulp.lpSum([invest_vars[inv.name] * inv.capex for inv in investments])
        total_opex = pulp.lpSum([level_vars[inv.name] * inv.opex_impact for inv in investments])
        
        # Simplified carbon cost reduction (linear approximation)
        carbon_cost_reduction = 0
        for inv in investments:
            reduction_per_unit = inv.co2_reduction_potential * 50  # Approximate USD/tCO2
            carbon_cost_reduction += level_vars[inv.name] * reduction_per_unit * self.base_params.plant_capacity_tpa
        
        # Total cost over 11 years
        prob += baseline_total_cost + total_capex + (total_opex * 11) - (carbon_cost_reduction * 11)
        
        # Apply constraints
        self.constraint_manager.apply_technical_constraints(prob, invest_vars, level_vars, investments)
        self.constraint_manager.apply_timing_constraints(prob, timing_vars, investments)
        
        if budget_limit:
            self.constraint_manager.apply_budget_constraints(prob, invest_vars, investments, budget_limit)
        
        # Link investment and level variables
        for inv in investments:
            prob += level_vars[inv.name] <= invest_vars[inv.name]
        
        # Solve optimization with timeout and better solver settings
        solver = pulp.PULP_CBC_CMD(msg=0, timeLimit=60, gapRel=0.01)
        prob.solve(solver)
        
        # Extract results
        selected_investments = []
        implementation_schedule = {year: [] for year in self.years}
        total_capex_result = 0
        total_opex_result = 0
        
        for inv in investments:
            if invest_vars[inv.name].value() and invest_vars[inv.name].value() > 0.5:
                level = level_vars[inv.name].value() if level_vars[inv.name].value() else 0
                selected_investments.append((inv, level))
                total_capex_result += inv.capex
                total_opex_result += inv.opex_impact * level
                
                # Add to implementation schedule (simplified - earliest possible year)
                earliest_year = 2024 + (inv.implementation_timeline_months // 12)
                implementation_schedule[earliest_year].append(inv.name)
        
        # Calculate portfolio metrics
        co2_reduction = sum([inv.co2_reduction_potential * level 
                           for inv, level in selected_investments])
        
        # Calculate NPV savings (simplified)
        annual_savings = -total_opex_result + (co2_reduction * 50)  # Assume $50/tCO2 value
        npv_savings = annual_savings * 11 - total_capex_result  # Simplified NPV
        
        payback_period = total_capex_result / max(annual_savings, 1) if annual_savings > 0 else float('inf')
        
        return InvestmentPortfolio(
            investments=selected_investments,
            implementation_schedule=implementation_schedule,
            total_capex=total_capex_result,
            total_opex_impact=total_opex_result,
            co2_reduction=co2_reduction,
            npv_savings=npv_savings,
            payback_period=payback_period
        )
    
    def run_scenario_analysis(self, scenarios: Dict[str, List[InvestmentOption]]) -> Dict[str, InvestmentPortfolio]:
        """Run optimization for multiple scenarios"""
        
        results = {}
        for scenario_name, investments in scenarios.items():
            results[scenario_name] = self.optimize_investments(investments)
        
        return results

class ResultsAnalyzer:
    """Analyzes and presents optimization results"""
    
    def __init__(self, base_params: CarbonParameters):
        self.base_params = base_params
    
    def analyze_portfolio(self, portfolio: InvestmentPortfolio) -> Dict[str, Any]:
        """Analyze investment portfolio and generate insights"""
        
        analysis = {
            'investment_summary': {
                'total_investments': len(portfolio.investments),
                'total_capex': portfolio.total_capex,
                'total_opex_impact': portfolio.total_opex_impact,
                'co2_reduction': portfolio.co2_reduction,
                'npv_savings': portfolio.npv_savings,
                'payback_period': portfolio.payback_period
            },
            'category_breakdown': self._analyze_by_category(portfolio),
            'risk_assessment': self._assess_risks(portfolio),
            'implementation_timeline': portfolio.implementation_schedule,
            'recommendations': self._generate_recommendations(portfolio)
        }
        
        return analysis
    
    def _analyze_by_category(self, portfolio: InvestmentPortfolio) -> Dict[str, Dict]:
        """Analyze investments by category"""
        
        categories = {}
        for inv, level in portfolio.investments:
            if inv.category not in categories:
                categories[inv.category] = {
                    'investments': [],
                    'total_capex': 0,
                    'total_co2_reduction': 0,
                    'avg_trl': 0
                }
            
            categories[inv.category]['investments'].append(inv.name)
            categories[inv.category]['total_capex'] += inv.capex
            categories[inv.category]['total_co2_reduction'] += inv.co2_reduction_potential * level
        
        # Calculate average TRL
        for category, data in categories.items():
            trls = [inv.trl for inv, level in portfolio.investments if inv.category == category]
            data['avg_trl'] = sum(trls) / len(trls) if trls else 0
        
        return categories
    
    def _assess_risks(self, portfolio: InvestmentPortfolio) -> Dict[str, Any]:
        """Assess portfolio risks"""
        
        risk_levels = {'Low': 0, 'Medium': 1, 'High': 2}
        total_risk_score = 0
        high_risk_investments = []
        
        for inv, level in portfolio.investments:
            risk_score = risk_levels.get(inv.risks, 1)
            total_risk_score += risk_score
            
            if inv.risks == 'High' or inv.trl < 7:
                high_risk_investments.append(inv.name)
        
        avg_risk_score = total_risk_score / len(portfolio.investments) if portfolio.investments else 0
        
        return {
            'average_risk_score': avg_risk_score,
            'high_risk_investments': high_risk_investments,
            'portfolio_risk_level': 'Low' if avg_risk_score < 0.5 else 'Medium' if avg_risk_score < 1.5 else 'High'
        }
    
    def _generate_recommendations(self, portfolio: InvestmentPortfolio) -> List[str]:
        """Generate investment recommendations"""
        
        recommendations = []
        
        if portfolio.payback_period < 5:
            recommendations.append("Excellent ROI: Portfolio pays back in under 5 years")
        elif portfolio.payback_period < 10:
            recommendations.append("Good ROI: Portfolio pays back within 10 years")
        else:
            recommendations.append("Consider phased implementation to improve cash flow")
        
        if portfolio.co2_reduction > 100:
            recommendations.append("Significant CO2 reduction: Excellent environmental impact")
        
        high_capex_investments = [inv.name for inv, level in portfolio.investments if inv.capex > 10_000_000]
        if high_capex_investments:
            recommendations.append(f"High capex investments require careful financing: {', '.join(high_capex_investments)}")
        
        return recommendations