import { Play, Save, RotateCcw, ArrowRight, HelpCircle } from 'lucide-react';
import type { ProjectionAssumptions } from '../types';
import { cn } from '../lib/utils';
import { Tooltip } from './ui/Tooltip';

/**
 * Modern Control Panel Component - 2026 Design
 * Features:
 * - Enhanced slider design with better visual feedback
 * - Contextual tooltips for all assumptions
 * - Loading states and validation
 * - Improved keyboard accessibility
 * - Responsive design
 */

interface ControlPanelProps {
  assumptions: ProjectionAssumptions;
  onAssumptionsChange: (assumptions: ProjectionAssumptions) => void;
  onRunProjection: () => void;
  onSaveScenario: () => void;
  onReset: () => void;
  isLoading: boolean;
}

interface SliderFieldProps {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  unit: string;
  onChange: (value: number) => void;
  tooltip?: string;
}

/**
 * Enhanced Slider Field with visual feedback and tooltip
 */
function SliderField({ label, value, min, max, step, unit, onChange, tooltip }: SliderFieldProps) {
  const percentage = ((value - min) / (max - min)) * 100;
  
  return (
    <div className="space-y-2">
      <div className="flex justify-between items-center">
        <div className="flex items-center gap-1.5">
          <label 
            htmlFor={`slider-${label.toLowerCase().replace(/\s+/g, '-')}`}
            className="text-sm font-medium text-navy-700"
          >
            {label}
          </label>
          {tooltip && (
            <Tooltip content={tooltip} side="right">
              <HelpCircle 
                className="w-3.5 h-3.5 text-navy-400 hover:text-navy-600 cursor-help transition-colors" 
                aria-label={`Help for ${label}`}
              />
            </Tooltip>
          )}
        </div>
        <span 
          className="text-sm font-bold text-gold-600 bg-gold-50 px-2.5 py-1 rounded-md"
          aria-live="polite"
        >
          {value.toFixed(1)}{unit}
        </span>
      </div>
      <div className="relative">
        <div 
          className="absolute top-1/2 -translate-y-1/2 h-1.5 bg-gradient-to-r from-navy-500 via-navy-400 to-gold-500 rounded-l pointer-events-none transition-all duration-300"
          style={{ width: `${percentage}%` }}
          aria-hidden="true"
        />
        <input
          id={`slider-${label.toLowerCase().replace(/\s+/g, '-')}`}
          type="range"
          min={min}
          max={max}
          step={step}
          value={value}
          onChange={(e) => onChange(parseFloat(e.target.value))}
          className="w-full relative z-10"
          aria-valuemin={min}
          aria-valuemax={max}
          aria-valuenow={value}
          aria-label={`${label} (${value.toFixed(1)}${unit})`}
        />
      </div>
      <div className="flex justify-between text-xs text-navy-400">
        <span>{min}{unit}</span>
        <span>{max}{unit}</span>
      </div>
    </div>
  );
}

export function ControlPanel({
  assumptions,
  onAssumptionsChange,
  onRunProjection,
  onSaveScenario,
  onReset,
  isLoading,
}: ControlPanelProps) {
  const updateAssumption = <K extends keyof ProjectionAssumptions>(
    key: K,
    value: ProjectionAssumptions[K]
  ) => {
    onAssumptionsChange({ ...assumptions, [key]: value });
  };

  return (
    <aside 
      className="bg-white rounded-xl shadow-card border border-gray-100 overflow-hidden sticky top-24"
      aria-label="Projection assumptions and controls"
    >
      {/* Header Section */}
      <div className="bg-navy-900 px-5 py-4">
        <h2 className="text-base font-bold text-white">Projection Assumptions</h2>
        <p className="text-sm text-navy-300 mt-0.5">Adjust growth parameters</p>
      </div>

      <div className="p-5 space-y-6">
        <div className="space-y-6" role="group" aria-label="Assumption parameters">
          <SliderField
            label="Population Growth"
            value={assumptions.population_growth}
            min={0}
            max={5}
            step={0.1}
            unit="%"
            onChange={(v) => updateAssumption('population_growth', v)}
            tooltip="Annual rate of population change affecting service demand and revenue"
          />

          <SliderField
            label="Expense Inflation"
            value={assumptions.inflation_rate}
            min={0}
            max={10}
            step={0.1}
            unit="%"
            onChange={(v) => updateAssumption('inflation_rate', v)}
            tooltip="Annual increase rate for operating expenses (salaries, benefits, supplies)"
          />

          <SliderField
            label="Revenue Growth"
            value={assumptions.revenue_growth}
            min={0}
            max={5}
            step={0.1}
            unit="%"
            onChange={(v) => updateAssumption('revenue_growth', v)}
            tooltip="Annual growth rate for tax and non-tax revenues"
          />

          <div className="space-y-2">
            <div className="flex items-center gap-1.5">
              <label 
                htmlFor="projection-period"
                className="text-sm font-medium text-navy-700"
              >
                Projection Period
              </label>
              <Tooltip content="Number of years to project into the future" side="right">
                <HelpCircle 
                  className="w-3.5 h-3.5 text-navy-400 hover:text-navy-600 cursor-help transition-colors"
                  aria-label="Help for Projection Period"
                />
              </Tooltip>
            </div>
            <select
              id="projection-period"
              value={assumptions.years_to_project}
              onChange={(e) => updateAssumption('years_to_project', parseInt(e.target.value))}
              className={cn(
                "w-full px-3 py-2.5 bg-navy-50 border border-navy-200 rounded-lg",
                "text-sm text-navy-900 font-medium",
                "focus:outline-none focus:ring-2 focus:ring-gold-500 focus:border-transparent",
                "hover:bg-navy-100 transition-colors cursor-pointer"
              )}
              aria-label="Projection period in years"
            >
              <option value={5}>5 Years</option>
              <option value={10}>10 Years</option>
              <option value={15}>15 Years</option>
              <option value={20}>20 Years</option>
              <option value={30}>30 Years</option>
            </select>
          </div>
        </div>

        <div className="pt-4 border-t border-gray-200 space-y-3">
          {/* Primary Action - Run Projection */}
          <button
            onClick={onRunProjection}
            disabled={isLoading}
            className={cn(
              "w-full flex items-center justify-center gap-2 px-4 py-3",
              "bg-gold-500 text-navy-900 text-sm font-bold rounded-lg",
              "hover:bg-gold-400 hover:shadow-lg",
              "focus:outline-none focus:ring-2 focus:ring-gold-500 focus:ring-offset-2",
              "disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:shadow-md",
              "transition-all shadow-md group"
            )}
            aria-label={isLoading ? "Running projection" : "Run projection"}
            aria-busy={isLoading}
          >
            {isLoading ? (
              <div 
                className="w-4 h-4 border-2 border-navy-900 border-t-transparent rounded-full animate-spin" 
                role="status"
                aria-label="Loading"
              />
            ) : (
              <Play className="w-4 h-4" aria-hidden="true" />
            )}
            {isLoading ? 'Running...' : 'Run Projection'}
            {!isLoading && (
              <ArrowRight 
                className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" 
                aria-hidden="true"
              />
            )}
          </button>

          {/* Secondary Actions */}
          <div className="grid grid-cols-2 gap-2">
            <Tooltip content="Save current assumptions as a scenario">
              <button
                onClick={onSaveScenario}
                className={cn(
                  "flex items-center justify-center gap-1.5 px-3 py-2.5",
                  "text-sm font-medium text-navy-700 bg-navy-100 rounded-lg",
                  "hover:bg-navy-200 hover:text-navy-900",
                  "focus:outline-none focus:ring-2 focus:ring-navy-500 focus:ring-offset-2",
                  "transition-colors"
                )}
                aria-label="Save scenario"
              >
                <Save className="w-4 h-4" aria-hidden="true" />
                Save
              </button>
            </Tooltip>
            
            <Tooltip content="Reset all assumptions to default values">
              <button
                onClick={onReset}
                className={cn(
                  "flex items-center justify-center gap-1.5 px-3 py-2.5",
                  "text-sm font-medium text-navy-700 bg-navy-100 rounded-lg",
                  "hover:bg-navy-200 hover:text-navy-900",
                  "focus:outline-none focus:ring-2 focus:ring-navy-500 focus:ring-offset-2",
                  "transition-colors"
                )}
                aria-label="Reset assumptions"
              >
                <RotateCcw className="w-4 h-4" aria-hidden="true" />
                Reset
              </button>
            </Tooltip>
          </div>
        </div>
      </div>
    </aside>
  );
}

