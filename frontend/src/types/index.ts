// District Types
export interface District {
  id: string;
  name: string;
  state: string;
  total_assessed_property_value: number;
  current_millage_rate: number;
  bond_rating: string;
}

// Projection Types
export interface ProjectionYear {
  year: number;
  revenue: number;
  expenses: number;
  net_position: number;
  population: number;
  solvency_alert: SolvencyAlert;
  triggered_events: string[];
}

export interface TriggeredEvent {
  name: string;
  year: number;
  capital_cost: number;
  annual_operating_cost: number;
}

export interface ProjectionResult {
  district_id: number;
  start_year: number;
  projections: ProjectionYear[];
  fiscal_cliff_year: number | null;
  summary: {
    years_until_critical?: number;
    cumulative_deficit?: number;
    max_required_mills?: number;
    deficit_years_count?: number;
  };
}

// Layer C: Enhanced Solvency Alert with Tax Calculator
export interface SolvencyAlert {
  // Core status
  status: 'SURPLUS' | 'AT_RISK' | 'DEFICIT' | 'CRITICAL';
  severity_level: number; // 0=SURPLUS, 1=AT_RISK, 2=DEFICIT, 3=CRITICAL
  
  // Deficit information
  deficit_amount: number | null;
  deficit_percentage: number | null;
  
  // Tax calculations
  required_additional_mills: number | null;
  required_new_millage_rate: number | null;
  required_tax_hike_percent: number | null;
  
  // Resident impact
  tax_impact: {
    median_home_value: number;
    annual_increase: number;
    monthly_increase: number;
    current_annual_tax: number;
    new_annual_tax: number;
  } | null;
  
  // Alert metadata
  alert_message: string;
  recommendation: string | null;
  
  // Cumulative analysis (populated for final year only)
  cumulative_deficit: number | null;
  deficit_years_count: number | null;
}

// Scenario Types
export interface Scenario {
  id: string;
  name: string;
  district_id: string;
  assumptions: ProjectionAssumptions;
  created_at: string;
  updated_at: string;
}

export interface ProjectionAssumptions {
  population_growth: number;
  inflation_rate: number;
  revenue_growth: number;
  years_to_project: number;
}

// Capital Trigger Types
export interface CapitalTrigger {
  id: string;
  district_id: string;
  name: string;
  trigger_population: number;
  capital_cost: number;
  annual_operating_cost: number;
  is_triggered: boolean;
  triggered_year: number | null;
}

// API Response Types
export interface ApiResponse<T> {
  data: T;
  message?: string;
}

// UI State Types
export interface AppState {
  selectedDistrict: District | null;
  currentScenario: Scenario | null;
  projectionResult: ProjectionResult | null;
  isLoading: boolean;
}
