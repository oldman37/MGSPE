import { useState } from 'react';
import { Header } from '../components/Header';
import { KpiGrid } from '../components/KpiCards';
import { ControlPanel } from '../components/ControlPanel';
import { ProjectionChart } from '../components/ProjectionChart';
import { TriggeredEvents } from '../components/TriggeredEvents';
import { TaxImpactPanel } from '../components/TaxImpactPanel';
import { DataTable } from '../components/DataTable';
import { useProjection } from '../hooks/useProjection';
import type { District, ProjectionAssumptions } from '../types';

// Mock districts for development
const mockDistricts: District[] = [
  {
    id: '1',
    name: 'Sample County',
    state: 'FL',
    total_assessed_property_value: 8500000000,
    current_millage_rate: 7.5,
    bond_rating: 'AA',
  },
  {
    id: '2',
    name: 'Metro District',
    state: 'FL',
    total_assessed_property_value: 12000000000,
    current_millage_rate: 6.8,
    bond_rating: 'AA+',
  },
];

const defaultAssumptions: ProjectionAssumptions = {
  population_growth: 2.0,
  inflation_rate: 3.5,
  revenue_growth: 2.5,
  years_to_project: 15,
};

export function Dashboard() {
  const [selectedDistrict, setSelectedDistrict] = useState<District>(mockDistricts[0]);
  const [assumptions, setAssumptions] = useState<ProjectionAssumptions>(defaultAssumptions);
  const { result, isLoading, runProjection, clearProjection } = useProjection();

  const handleRunProjection = () => {
    runProjection(selectedDistrict.id, assumptions);
  };

  const handleSaveScenario = () => {
    console.log('Save scenario:', { district: selectedDistrict, assumptions });
    alert('Scenario saving will be available soon!');
  };

  const handleReset = () => {
    setAssumptions(defaultAssumptions);
    clearProjection();
  };

  const yearsToDeficit = result?.fiscal_cliff_year 
    ? result.fiscal_cliff_year - new Date().getFullYear()
    : null;

  // Extract Layer C tax calculator data
  const maxRequiredMills = result?.summary?.max_required_mills || null;
  const cumulativeDeficit = result?.summary?.cumulative_deficit || 0;

  return (
    <div className="min-h-screen bg-navy-50">
      <Header
        districts={mockDistricts}
        selectedDistrict={selectedDistrict}
        onDistrictChange={setSelectedDistrict}
      />

      <div className="max-w-[1600px] mx-auto px-6 py-8">
        {/* Page Title */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-navy-900">Fiscal Projection Dashboard</h1>
          <p className="text-navy-500 mt-2 text-lg">Model revenue and expense projections for {selectedDistrict.name}</p>
        </div>

        <div className="grid grid-cols-12 gap-6">
          {/* Left Column - Controls */}
          <div className="col-span-12 lg:col-span-3">
            <ControlPanel
              assumptions={assumptions}
              onAssumptionsChange={setAssumptions}
              onRunProjection={handleRunProjection}
              onSaveScenario={handleSaveScenario}
              onReset={handleReset}
              isLoading={isLoading}
            />
          </div>

          {/* Right Column - Results */}
          <div className="col-span-12 lg:col-span-9 space-y-6">
            {/* KPI Cards */}
            <KpiGrid
              yearsToDeficit={yearsToDeficit}
              totalDeficit={cumulativeDeficit}
              requiredMillageIncrease={maxRequiredMills}
              currentMillage={selectedDistrict.current_millage_rate}
            />

            {/* Chart */}
            <ProjectionChart
              data={result?.projections || []}
              fiscalCliffYear={result?.fiscal_cliff_year || null}
            />

            {/* Bottom Grid */}
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <TriggeredEvents projections={result?.projections || []} />
              <TaxImpactPanel projections={result?.projections || []} />
            </div>

            {/* Data Table - Full Width */}
            <DataTable data={result?.projections || []} />
          </div>
        </div>
      </div>
    </div>
  );
}
