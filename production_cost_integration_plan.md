# Plan: Integrate Production Costs and FOB Pricing into Carbon Optimization

## Overview
Transform the carbon-only optimization tool into a comprehensive economic analysis that includes production costs and FOB pricing to provide realistic profitability assessments alongside carbon cost projections.

## 1. Create Production Cost Model (`production_cost_model.py`)

### A. Core Cost Components
- **Raw Materials (40-50% of costs)**: $40-50/tonne
  - Limestone: $40/tonne (primary input)
  - Clay/Shale, Gypsum, Iron ore, Additives
- **Energy Costs (30-40% of costs)**: $30-40/tonne
  - Thermal energy (coal/petcoke): $20/tonne
  - Electricity: $10/tonne
- **Labor Costs (10-20% of costs)**: $10-20/tonne
- **Other Operational Costs (15-25% of costs)**: $15-25/tonne
  - Maintenance, Depreciation, Transportation, Insurance, Administration

### B. Cost Structure Parameters
- Energy intensity factors (thermal energy MJ/tonne, electricity kWh/tonne)
- Regional cost multipliers for Turkey
- Inflation escalators for different cost categories
- Alternative fuel cost benefits

## 2. Create FOB Pricing Model (`fob_pricing_model.py`)

### A. Regional Pricing Structure
- **Turkish FOB Base Price**: $66/tonne (2024 baseline)
- **EU Market Premium/Discount**: Market-specific adjustments
- **Product Type Variations**: Portland cement vs. specialty cements
- **Market Escalation Factors**: Price growth projections

### B. Competitive Positioning
- Regional competitor pricing benchmarks
- Transport cost differentials
- Quality premiums/discounts

## 3. Enhanced Carbon Parameters (`carbon_optimizer.py`)

### A. Add Production Cost Parameters
```python
@dataclass
class EnhancedCarbonParameters(CarbonParameters):
    # Production cost parameters
    raw_material_cost_per_tonne: float = 45.0  # USD/tonne
    thermal_energy_cost_per_GJ: float = 5.2    # USD/GJ
    electricity_cost_per_kWh: float = 0.13     # USD/kWh
    labor_cost_per_tonne: float = 15.0         # USD/tonne
    other_opex_per_tonne: float = 20.0         # USD/tonne
    
    # FOB pricing parameters
    fob_base_price_usd: float = 66.0           # USD/tonne
    eu_market_premium_pct: float = 0.0         # % premium for EU markets
    fob_price_escalation_pct: float = 0.03     # Annual price escalation
    
    # Cost escalation parameters
    raw_material_escalation_pct: float = 0.025  # 2.5% annual
    energy_cost_escalation_pct: float = 0.04    # 4% annual
    labor_cost_escalation_pct: float = 0.035    # 3.5% annual
```

## 4. Comprehensive Economic Analysis (`economic_analyzer.py`)

### A. Profitability Calculations
- **Revenue Calculation**: FOB price × volumes by market
- **Production Cost Calculation**: All cost components with escalation
- **Carbon Cost Integration**: Existing carbon cost calculations
- **Gross Margin Analysis**: Revenue - Total Costs
- **Break-even Analysis**: Minimum pricing for profitability

### B. Scenario Analysis
- **Base Case**: Current cost structure + carbon costs
- **High Carbon Cost**: Accelerated carbon pricing scenarios
- **Cost Optimization**: Impact of efficiency improvements
- **Market Scenarios**: Different FOB price trajectories

## 5. Enhanced Streamlit Interface (`app.py`)

### A. New Parameter Sections
- **Production Cost Parameters**: User-adjustable cost components
- **FOB Pricing Parameters**: Market pricing assumptions
- **Economic Analysis Settings**: Profitability thresholds, discount rates

### B. New Visualization Dashboards
- **Economic Dashboard**: Revenue, costs, margins over time
- **Profitability Waterfall**: Breakdown of cost components
- **Break-even Analysis**: Sensitivity to carbon costs
- **Investment ROI**: Economic impact of decarbonization investments

### C. Enhanced Results Display
- **Financial Summary**: Total economic impact 2024-2034
- **Annual P&L Projections**: Revenue, costs, carbon costs, margins
- **Market Scenarios**: EU vs. domestic market profitability
- **Investment Business Case**: NPV, IRR, payback period

## 6. Integration with Investment Optimization

### A. Economic-Driven Investment Selection
- **Cost-Benefit Analysis**: Production cost savings vs. carbon cost savings
- **ROI Calculations**: Include production cost impacts of investments
- **Risk-Adjusted Returns**: Factor in technology and market risks

### B. Comprehensive Investment Analysis
- **Total Economic Impact**: Production cost + carbon cost + revenue impacts
- **Financing Considerations**: CAPEX financing costs
- **Competitive Positioning**: Impact on cost competitiveness

## 7. Data Sources and Assumptions

### A. Cost Data Sources
- Industry benchmarking reports (cement industry cost studies)
- Turkish cement industry data
- Regional energy price indices
- Labor cost statistics

### B. Market Data Sources
- Cement price databases (CemNet, Global Cement)
- Trade statistics (Turkish Statistical Institute)
- EU market analysis reports
- Regional competitor analysis

## 8. Implementation Priority

### Phase 1: Core Economic Model (Week 1)
- Production cost model
- FOB pricing model
- Enhanced carbon parameters

### Phase 2: Economic Analysis Engine (Week 2)
- Comprehensive economic analyzer
- Scenario analysis capabilities
- Break-even analysis

### Phase 3: Enhanced UI and Visualizations (Week 3)
- Updated Streamlit interface
- Economic dashboards
- Investment business case analysis

### Phase 4: Validation and Refinement (Week 4)
- Industry data validation
- Sensitivity analysis
- User testing and feedback

## Key Assumptions for Implementation

1. **Production Cost Baseline**: $100/tonne total production cost
2. **FOB Pricing**: $66/tonne baseline with 3% annual escalation
3. **Energy Costs**: 30-40% of production costs, 4% annual escalation
4. **Raw Material Costs**: 40-50% of production costs, 2.5% annual escalation
5. **Carbon Cost Impact**: Additional $20-80/tonne depending on scenario
6. **Market Dynamics**: EU market maintains price premium despite CBAM costs

## Research Findings Summary

### Turkish Cement Industry Economics (2024)
- **Current FOB Price**: $66/tonne (down 3.6% from 2023)
- **Production Cost Structure**: $90-110/tonne total
- **Energy Costs**: 30-40% of production costs (80% in Turkey vs. 30-35% global average)
- **Raw Materials**: 40-50% of costs
- **Labor & Other**: 25-30% of costs

### CBAM Impact Analysis
- **Potential Annual Costs**: €138M in 2027 (at €75/tCO2)
- **Could Rise To**: €2.5B by 2032 (at €150/tCO2)
- **Price Impact**: Up to 50% of current cement prices
- **Current Margin Challenge**: EU exports showing negative margins with full cost accounting

### Strategic Implications
- Current FOB pricing ($66/tonne) appears insufficient to cover full production costs ($100/tonne) plus carbon costs
- CBAM implementation creates existential threat to EU export business
- Need for strategic restructuring and investment in decarbonization technologies
- Domestic market may become more attractive than EU exports

This comprehensive approach will transform the tool from a carbon cost calculator into a complete economic decision-support system for cement industry stakeholders.