import { useState, useCallback } from 'react';
import type { ProjectionResult, ProjectionAssumptions } from '../types';
import { projectionApi } from '../services/api';

// Mock data for development/demo
const generateMockProjection = (
  districtId: string,
  assumptions: ProjectionAssumptions
): ProjectionResult => {
  const startYear = new Date().getFullYear();
  const projections = [];
  
  let revenue = 45000000; // $45M starting revenue
  let expenses = 42000000; // $42M starting expenses
  let population = 125000;
  let fiscalCliffYear: number | null = null;
  let cumulativeDeficit = 0;
  const assessedValue = 8500000000; // $8.5B assessed value
  const currentMillage = 7.5;

  for (let i = 0; i < assumptions.years_to_project; i++) {
    const year = startYear + i;
    
    // Apply growth rates
    revenue *= 1 + assumptions.revenue_growth / 100;
    expenses *= 1 + assumptions.inflation_rate / 100;
    population *= 1 + assumptions.population_growth / 100;

    // Check for triggered events
    const triggeredEvents: string[] = [];
    if (Math.floor(population) >= 135000 && i > 0 && projections[i - 1]?.population < 135000) {
      triggeredEvents.push('New Fire Station');
      expenses += 4200000 + 380000;
    }
    if (Math.floor(population) >= 150000 && projections.length > 0) {
      const prevPop = projections[projections.length - 1]?.population || 0;
      if (prevPop < 150000) {
        triggeredEvents.push('School Expansion');
        expenses += 12000000 + 1100000;
      }
    }

    const netPosition = revenue - expenses;
    
    if (netPosition < 0 && fiscalCliffYear === null) {
      fiscalCliffYear = year;
    }
    
    if (netPosition < 0) {
      cumulativeDeficit += Math.abs(netPosition);
    }

    // Generate Layer C solvency alert for this year
    const deficitAmount = netPosition < 0 ? Math.abs(netPosition) : 0;
    const deficitPercentage = netPosition < 0 ? (deficitAmount / revenue) * 100 : 0;
    
    let status: 'SURPLUS' | 'AT_RISK' | 'DEFICIT' | 'CRITICAL' = 'SURPLUS';
    let severityLevel = 0;
    
    if (netPosition < 0) {
      if (deficitPercentage > 15) {
        status = 'CRITICAL';
        severityLevel = 3;
      } else if (deficitPercentage > 5) {
        status = 'DEFICIT';
        severityLevel = 2;
      } else {
        status = 'AT_RISK';
        severityLevel = 1;
      }
    }
    
    const valuePerMill = assessedValue / 1000;
    const requiredMills = deficitAmount > 0 ? deficitAmount / valuePerMill : null;
    const newMillage = requiredMills ? currentMillage + requiredMills : null;
    
    let taxImpact = null;
    if (requiredMills && requiredMills > 0) {
      const medianHomeValue = 200000;
      const annualIncrease = (medianHomeValue * requiredMills) / 1000;
      const currentAnnualTax = (medianHomeValue * currentMillage) / 1000;
      
      taxImpact = {
        median_home_value: medianHomeValue,
        annual_increase: Math.round(annualIncrease * 100) / 100,
        monthly_increase: Math.round((annualIncrease / 12) * 100) / 100,
        current_annual_tax: Math.round(currentAnnualTax * 100) / 100,
        new_annual_tax: Math.round((currentAnnualTax + annualIncrease) * 100) / 100,
      };
    }

    projections.push({
      year,
      revenue: Math.round(revenue),
      expenses: Math.round(expenses),
      net_position: Math.round(netPosition),
      population: Math.round(population),
      triggered_events: triggeredEvents,
      solvency_alert: {
        status,
        severity_level: severityLevel,
        deficit_amount: deficitAmount > 0 ? deficitAmount : null,
        deficit_percentage: deficitPercentage > 0 ? deficitPercentage : null,
        required_additional_mills: requiredMills,
        required_new_millage_rate: newMillage,
        required_tax_hike_percent: requiredMills && currentMillage > 0 
          ? (requiredMills / currentMillage) * 100 
          : null,
        tax_impact: taxImpact,
        alert_message: netPosition < 0 
          ? `${status}: Deficit of $${Math.round(deficitAmount).toLocaleString()} (${deficitPercentage.toFixed(1)}% of revenue)`
          : 'Budget is in surplus',
        recommendation: status === 'CRITICAL' 
          ? 'Immediate action required to address severe fiscal stress'
          : status === 'DEFICIT'
          ? 'Develop multi-year plan to restore fiscal balance'
          : status === 'AT_RISK'
          ? 'Monitor closely and consider preventive measures'
          : null,
        cumulative_deficit: null,
        deficit_years_count: null,
      },
    });
  }

  // Calculate summary metrics
  const deficitYears = projections.filter(p => p.net_position < 0);
  const criticalYears = projections.filter(p => p.solvency_alert.status === 'CRITICAL');
  const maxRequiredMills = Math.max(...projections.map(p => p.solvency_alert.required_additional_mills || 0));
  
  return {
    district_id: parseInt(districtId),
    start_year: startYear,
    projections,
    fiscal_cliff_year: fiscalCliffYear,
    summary: {
      years_until_critical: criticalYears.length > 0 ? criticalYears[0].year - startYear : undefined,
      cumulative_deficit: cumulativeDeficit,
      max_required_mills: maxRequiredMills > 0 ? maxRequiredMills : undefined,
      deficit_years_count: deficitYears.length,
    },
  };
};

export function useProjection() {
  const [result, setResult] = useState<ProjectionResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runProjection = useCallback(
    async (districtId: string, assumptions: ProjectionAssumptions) => {
      setIsLoading(true);
      setError(null);

      try {
        // Try to call the real API first
        const data = await projectionApi.runProjection(districtId, assumptions);
        setResult(data);
      } catch (err) {
        // Fall back to mock data for development
        console.warn('API unavailable, using mock data:', err);
        const mockData = generateMockProjection(districtId, assumptions);
        setResult(mockData);
      } finally {
        setIsLoading(false);
      }
    },
    []
  );

  const clearProjection = useCallback(() => {
    setResult(null);
    setError(null);
  }, []);

  return {
    result,
    isLoading,
    error,
    runProjection,
    clearProjection,
  };
}
