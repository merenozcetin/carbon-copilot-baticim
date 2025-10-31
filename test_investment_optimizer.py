#!/usr/bin/env python3
"""
Test suite for Investment Optimization Engine
"""

import unittest
import numpy as np
import pandas as pd
from carbon_optimizer import CarbonOptimizer, CarbonParameters
from investment_optimizer import (
    InvestmentOption, InvestmentPortfolio, InvestmentDataManager,
    ConstraintManager, InvestmentOptimizer, ResultsAnalyzer
)

class TestInvestmentDataManager(unittest.TestCase):
    """Test InvestmentDataManager class"""
    
    def setUp(self):
        self.data_manager = InvestmentDataManager()
    
    def test_investment_options_loaded(self):
        """Test that investment options are loaded correctly"""
        investments = self.data_manager.investment_options
        self.assertGreater(len(investments), 0)
        self.assertIsInstance(investments[0], InvestmentOption)
    
    def test_get_investment_by_name(self):
        """Test getting investment by name"""
        vrm_grinding = self.data_manager.get_investment_by_name("VRM_Grinding")
        self.assertIsNotNone(vrm_grinding)
        self.assertEqual(vrm_grinding.name, "VRM_Grinding")
        
        # Test non-existent investment
        non_existent = self.data_manager.get_investment_by_name("NonExistent")
        self.assertIsNone(non_existent)
    
    def test_get_investments_by_category(self):
        """Test getting investments by category"""
        energy_investments = self.data_manager.get_investments_by_category("EnergyEfficiency")
        self.assertGreater(len(energy_investments), 0)
        
        for inv in energy_investments:
            self.assertEqual(inv.category, "EnergyEfficiency")
    
    def test_get_high_priority_investments(self):
        """Test getting high priority investments"""
        high_priority = self.data_manager.get_high_priority_investments()
        
        for inv in high_priority:
            self.assertGreaterEqual(inv.trl, 8)
            self.assertEqual(inv.confidence, "High")
    
    def test_investment_data_validation(self):
        """Test that investment data is valid"""
        for inv in self.data_manager.investment_options:
            self.assertIsInstance(inv.capex, (int, float))
            self.assertGreaterEqual(inv.capex, 0)
            self.assertIsInstance(inv.trl, int)
            self.assertGreaterEqual(inv.trl, 1)
            self.assertLessEqual(inv.trl, 9)
            self.assertIn(inv.confidence, ["Low", "Medium", "High"])
            self.assertIn(inv.risks, ["Low", "Medium", "High"])

class TestConstraintManager(unittest.TestCase):
    """Test ConstraintManager class"""
    
    def setUp(self):
        self.params = CarbonParameters()
        self.constraint_manager = ConstraintManager(self.params)
        self.data_manager = InvestmentDataManager()
    
    def test_initialization(self):
        """Test ConstraintManager initialization"""
        self.assertEqual(len(self.constraint_manager.years), 11)
        self.assertEqual(self.constraint_manager.years[0], 2024)
        self.assertEqual(self.constraint_manager.years[-1], 2034)
    
    def test_constraint_methods_exist(self):
        """Test that constraint methods exist and are callable"""
        self.assertTrue(hasattr(self.constraint_manager, 'apply_technical_constraints'))
        self.assertTrue(hasattr(self.constraint_manager, 'apply_timing_constraints'))
        self.assertTrue(hasattr(self.constraint_manager, 'apply_budget_constraints'))

class TestInvestmentOptimizer(unittest.TestCase):
    """Test InvestmentOptimizer class"""
    
    def setUp(self):
        self.params = CarbonParameters()
        self.optimizer = InvestmentOptimizer(self.params)
        self.data_manager = InvestmentDataManager()
    
    def test_initialization(self):
        """Test InvestmentOptimizer initialization"""
        self.assertIsInstance(self.optimizer.base_params, CarbonParameters)
        self.assertIsInstance(self.optimizer.data_manager, InvestmentDataManager)
        self.assertIsInstance(self.optimizer.constraint_manager, ConstraintManager)
    
    def test_calculate_investment_impact(self):
        """Test investment impact calculation"""
        # Test alternative fuel impact
        biomass_inv = self.data_manager.get_investment_by_name("Biomass_RDF")
        modified_params = self.optimizer.calculate_investment_impact(biomass_inv, 0.3)
        
        # Should increase alternative fuel share
        self.assertGreater(modified_params.alt_fuel_share, self.params.alt_fuel_share)
        
        # Test renewable energy impact
        solar_inv = self.data_manager.get_investment_by_name("Solar_PV")
        modified_params = self.optimizer.calculate_investment_impact(solar_inv, 0.1)
        
        # Should increase renewable electricity share
        self.assertGreater(modified_params.renewable_el_share, self.params.renewable_el_share)
    
    def test_optimize_investments_simple(self):
        """Test optimization with simple investment portfolio"""
        # Test with just VRM Grinding (simple, high TRL investment)
        vrm_grinding = self.data_manager.get_investment_by_name("VRM_Grinding")
        investments = [vrm_grinding]
        
        portfolio = self.optimizer.optimize_investments(investments)
        
        self.assertIsInstance(portfolio, InvestmentPortfolio)
        self.assertGreaterEqual(len(portfolio.investments), 0)
        self.assertGreaterEqual(portfolio.total_capex, 0)
        self.assertIsInstance(portfolio.implementation_schedule, dict)
    
    def test_optimize_investments_multiple(self):
        """Test optimization with multiple investments"""
        # Test with high-priority investments
        high_priority = self.data_manager.get_high_priority_investments()
        
        if high_priority:
            portfolio = self.optimizer.optimize_investments(high_priority)
            
            self.assertIsInstance(portfolio, InvestmentPortfolio)
            self.assertGreaterEqual(portfolio.total_capex, 0)
            self.assertGreaterEqual(portfolio.co2_reduction, 0)
    
    def test_run_scenario_analysis(self):
        """Test scenario analysis"""
        scenarios = {
            "energy_efficiency": self.data_manager.get_investments_by_category("EnergyEfficiency"),
            "renewable_energy": self.data_manager.get_investments_by_category("RenewableEnergy")
        }
        
        results = self.optimizer.run_scenario_analysis(scenarios)
        
        self.assertIsInstance(results, dict)
        self.assertEqual(len(results), len(scenarios))
        
        for scenario_name, portfolio in results.items():
            self.assertIsInstance(portfolio, InvestmentPortfolio)

class TestResultsAnalyzer(unittest.TestCase):
    """Test ResultsAnalyzer class"""
    
    def setUp(self):
        self.params = CarbonParameters()
        self.analyzer = ResultsAnalyzer(self.params)
        self.data_manager = InvestmentDataManager()
    
    def test_initialization(self):
        """Test ResultsAnalyzer initialization"""
        self.assertIsInstance(self.analyzer.base_params, CarbonParameters)
    
    def test_analyze_portfolio(self):
        """Test portfolio analysis"""
        # Create a simple portfolio for testing
        vrm_grinding = self.data_manager.get_investment_by_name("VRM_Grinding")
        test_portfolio = InvestmentPortfolio(
            investments=[(vrm_grinding, 1.0)],
            implementation_schedule={2024: ["VRM_Grinding"]},
            total_capex=4_000_000,
            total_opex_impact=-200_000,
            co2_reduction=4.0,
            npv_savings=1_000_000,
            payback_period=5.0
        )
        
        analysis = self.analyzer.analyze_portfolio(test_portfolio)
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('investment_summary', analysis)
        self.assertIn('category_breakdown', analysis)
        self.assertIn('risk_assessment', analysis)
        self.assertIn('implementation_timeline', analysis)
        self.assertIn('recommendations', analysis)
    
    def test_category_breakdown(self):
        """Test category breakdown analysis"""
        vrm_grinding = self.data_manager.get_investment_by_name("VRM_Grinding")
        kiln_opt = self.data_manager.get_investment_by_name("Kiln_Optimization")
        
        test_portfolio = InvestmentPortfolio(
            investments=[(vrm_grinding, 1.0), (kiln_opt, 0.8)],
            implementation_schedule={2024: ["VRM_Grinding", "Kiln_Optimization"]},
            total_capex=14_000_000,
            total_opex_impact=-700_000,
            co2_reduction=15.0,
            npv_savings=5_000_000,
            payback_period=4.0
        )
        
        categories = self.analyzer._analyze_by_category(test_portfolio)
        
        self.assertIsInstance(categories, dict)
        self.assertIn("EnergyEfficiency", categories)
        self.assertEqual(len(categories["EnergyEfficiency"]["investments"]), 2)
    
    def test_risk_assessment(self):
        """Test risk assessment"""
        vrm_grinding = self.data_manager.get_investment_by_name("VRM_Grinding")
        
        test_portfolio = InvestmentPortfolio(
            investments=[(vrm_grinding, 1.0)],
            implementation_schedule={2024: ["VRM_Grinding"]},
            total_capex=4_000_000,
            total_opex_impact=-200_000,
            co2_reduction=4.0,
            npv_savings=1_000_000,
            payback_period=5.0
        )
        
        risk_assessment = self.analyzer._assess_risks(test_portfolio)
        
        self.assertIsInstance(risk_assessment, dict)
        self.assertIn('average_risk_score', risk_assessment)
        self.assertIn('high_risk_investments', risk_assessment)
        self.assertIn('portfolio_risk_level', risk_assessment)
    
    def test_recommendations_generation(self):
        """Test recommendations generation"""
        vrm_grinding = self.data_manager.get_investment_by_name("VRM_Grinding")
        
        # Test good ROI portfolio
        good_roi_portfolio = InvestmentPortfolio(
            investments=[(vrm_grinding, 1.0)],
            implementation_schedule={2024: ["VRM_Grinding"]},
            total_capex=4_000_000,
            total_opex_impact=-200_000,
            co2_reduction=4.0,
            npv_savings=1_000_000,
            payback_period=3.0  # Good payback
        )
        
        recommendations = self.analyzer._generate_recommendations(good_roi_portfolio)
        
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)
        
        # Check that excellent ROI is recognized
        self.assertTrue(any("Excellent ROI" in rec for rec in recommendations))

class TestIntegrationScenarios(unittest.TestCase):
    """Integration tests for complete optimization workflows"""
    
    def setUp(self):
        self.params = CarbonParameters()
        self.optimizer = InvestmentOptimizer(self.params)
        self.data_manager = InvestmentDataManager()
        self.analyzer = ResultsAnalyzer(self.params)
    
    def test_complete_optimization_workflow(self):
        """Test complete optimization workflow"""
        # 1. Get high-priority investments
        high_priority = self.data_manager.get_high_priority_investments()
        
        if not high_priority:
            self.skipTest("No high-priority investments available")
        
        # 2. Run optimization
        portfolio = self.optimizer.optimize_investments(high_priority)
        
        # 3. Analyze results
        analysis = self.analyzer.analyze_portfolio(portfolio)
        
        # 4. Validate results
        self.assertIsInstance(portfolio, InvestmentPortfolio)
        self.assertIsInstance(analysis, dict)
        self.assertGreaterEqual(portfolio.total_capex, 0)
        self.assertGreaterEqual(portfolio.co2_reduction, 0)
        
        # 5. Check that analysis contains expected sections
        required_sections = ['investment_summary', 'category_breakdown', 
                           'risk_assessment', 'implementation_timeline', 'recommendations']
        for section in required_sections:
            self.assertIn(section, analysis)
    
    def test_cost_benefit_validation(self):
        """Test that cost-benefit calculations are reasonable"""
        # Test with VRM Grinding (known good investment)
        vrm_grinding = self.data_manager.get_investment_by_name("VRM_Grinding")
        
        if vrm_grinding:
            portfolio = self.optimizer.optimize_investments([vrm_grinding])
            
            # Check that payback period is reasonable
            if portfolio.investments:
                self.assertGreater(portfolio.payback_period, 0)
                self.assertLess(portfolio.payback_period, 50)  # Should be under 50 years
    
    def test_parameter_impact_validation(self):
        """Test that investments actually impact carbon parameters"""
        # Test with biomass investment
        biomass = self.data_manager.get_investment_by_name("Biomass_RDF")
        
        if biomass:
            # Calculate impact
            modified_params = self.optimizer.calculate_investment_impact(biomass, 0.3)
            
            # Should increase alternative fuel share
            self.assertGreater(modified_params.alt_fuel_share, self.params.alt_fuel_share)
            
            # Calculate emissions with modified parameters
            base_optimizer = CarbonOptimizer(self.params)
            modified_optimizer = CarbonOptimizer(modified_params)
            
            base_emissions = base_optimizer.calculate_co2_emissions(2024)
            modified_emissions = modified_optimizer.calculate_co2_emissions(2024)
            
            # Should reduce total emissions
            self.assertLess(modified_emissions['total_co2'], base_emissions['total_co2'])

class TestBusinessLogicValidation(unittest.TestCase):
    """Test business logic and constraints"""
    
    def setUp(self):
        self.data_manager = InvestmentDataManager()
    
    def test_investment_constraints_logic(self):
        """Test that investment constraints make business sense"""
        for inv in self.data_manager.investment_options:
            # CAPEX should be reasonable
            self.assertGreaterEqual(inv.capex, 0)
            self.assertLessEqual(inv.capex, 1_000_000_000)  # Under $1B
            
            # TRL should be in valid range
            self.assertGreaterEqual(inv.trl, 1)
            self.assertLessEqual(inv.trl, 9)
            
            # Implementation timeline should be reasonable
            self.assertGreaterEqual(inv.implementation_timeline_months, 1)
            self.assertLessEqual(inv.implementation_timeline_months, 120)  # Under 10 years
            
            # CO2 reduction should be non-negative
            self.assertGreaterEqual(inv.co2_reduction_potential, 0)
    
    def test_mutually_exclusive_constraints(self):
        """Test mutually exclusive investment logic"""
        # Add some mutually exclusive investments for testing
        test_investments = [
            InvestmentOption(
                name="Test_Option_A",
                category="Test",
                capex=1_000_000,
                opex_impact=0,
                max_impact=0.5,
                param_affected="alt_fuel_share",
                implementation_timeline_months=12,
                co2_reduction_potential=10,
                trl=8,
                risks="Low",
                confidence="High",
                mutually_exclusive_group="TestGroup"
            ),
            InvestmentOption(
                name="Test_Option_B",
                category="Test",
                capex=2_000_000,
                opex_impact=0,
                max_impact=0.3,
                param_affected="alt_fuel_share",
                implementation_timeline_months=18,
                co2_reduction_potential=8,
                trl=7,
                risks="Medium",
                confidence="Medium",
                mutually_exclusive_group="TestGroup"
            )
        ]
        
        # Both should be valid individually
        for inv in test_investments:
            self.assertIsInstance(inv, InvestmentOption)
            self.assertEqual(inv.mutually_exclusive_group, "TestGroup")

if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2)