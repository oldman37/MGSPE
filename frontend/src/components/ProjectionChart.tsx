import {
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
  Area,
  ComposedChart,
  Line,
} from 'recharts';
import { TrendingUp, Download } from 'lucide-react';
import type { ProjectionYear } from '../types';
import { cn, formatCurrency } from '../lib/utils';

/**
 * Modern ProjectionChart Component - 2026 Design
 * Features:
 * - Enhanced tooltip design with better formatting
 * - Improved color scheme with semantic colors
 * - Better accessibility with ARIA labels
 * - Responsive sizing with smooth animations
 * - Empty state with helpful messaging
 * - Export functionality placeholder
 */

interface ProjectionChartProps {
  data: ProjectionYear[];
  fiscalCliffYear: number | null;
}

/**
 * Enhanced Custom Tooltip with modern design
 * Shows revenue, expenses, and net position with visual indicators
 */
const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload || !payload.length) return null;
  const data = payload[0]?.payload as ProjectionYear;
  
  const netDelta = data.revenue - data.expenses;
  const percentDelta = ((netDelta / data.revenue) * 100);
  
  return (
    <div className="bg-white rounded-xl shadow-xl border border-navy-200 p-4 text-sm min-w-[240px] animate-fade-in">
      <div className="flex items-center justify-between border-b border-navy-100 pb-2 mb-3">
        <p className="font-bold text-navy-900">Year {label}</p>
        <span className={cn(
          "text-xs font-semibold px-2 py-0.5 rounded-full",
          netDelta >= 0 ? "bg-success-100 text-success-700" : "bg-error-100 text-error-700"
        )}>
          {netDelta >= 0 ? "Surplus" : "Deficit"}
        </span>
      </div>
      <div className="space-y-2.5">
        <div className="flex items-center justify-between gap-4">
          <span className="flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-success-500" aria-hidden="true" />
            <span className="text-navy-600 font-medium">Revenue</span>
          </span>
          <span className="font-bold text-navy-900 tabular-nums">{formatCurrency(data.revenue)}</span>
        </div>
        <div className="flex items-center justify-between gap-4">
          <span className="flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-error-500" aria-hidden="true" />
            <span className="text-navy-600 font-medium">Expenses</span>
          </span>
          <span className="font-bold text-navy-900 tabular-nums">{formatCurrency(data.expenses)}</span>
        </div>
        <div className="pt-2 mt-2 border-t border-navy-100 flex items-center justify-between gap-4">
          <span className="text-navy-700 font-semibold">Net Position</span>
          <span className={cn(
            "font-bold tabular-nums",
            netDelta >= 0 ? "text-success-600" : "text-error-600"
          )}>
            {formatCurrency(netDelta)}
          </span>
        </div>
        <div className="text-xs text-navy-500 text-center pt-1">
          {percentDelta >= 0 ? '+' : ''}{percentDelta.toFixed(1)}% of revenue
        </div>
      </div>
    </div>
  );
};

/**
 * Empty State Component
 * Shown when no projection data is available
 */
function EmptyState() {
  return (
    <div className="bg-white rounded-xl shadow-card border border-gray-100 p-8 flex flex-col items-center justify-center h-96">
      <div className="w-16 h-16 bg-navy-100 rounded-2xl flex items-center justify-center mb-4">
        <TrendingUp className="w-8 h-8 text-navy-500" aria-hidden="true" />
      </div>
      <p className="text-navy-900 font-bold text-lg">No projection data</p>
      <p className="text-navy-500 text-sm mt-2 text-center max-w-xs">
        Adjust the assumptions and click "Run Projection" to see financial forecasts
      </p>
    </div>
  );
}

export function ProjectionChart({ data, fiscalCliffYear }: ProjectionChartProps) {
  if (!data || data.length === 0) {
    return <EmptyState />;
  }

  return (
    <div 
      className="bg-white rounded-xl shadow-card border border-gray-100 overflow-hidden"
      role="region"
      aria-label="Revenue vs Expenses projection chart"
    >
      {/* Chart Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between px-6 py-4 bg-navy-900 gap-3">
        <div>
          <h3 className="text-base font-bold text-white">Revenue vs Expenses Projection</h3>
          <p className="text-sm text-navy-300 mt-0.5">
            {fiscalCliffYear 
              ? `⚠️ Fiscal cliff projected in year ${fiscalCliffYear}`
              : '✓ No deficit projected in this timeframe'
            }
          </p>
        </div>
        <div className="flex items-center gap-2">
          {fiscalCliffYear && (
            <span className="text-xs font-bold text-navy-900 bg-warning-400 px-3 py-1.5 rounded-full shadow-sm whitespace-nowrap">
              Deficit: Year {fiscalCliffYear}
            </span>
          )}
          {/* Export button placeholder */}
          <button
            className={cn(
              "hidden sm:flex items-center gap-1.5 px-3 py-1.5",
              "text-xs font-medium text-navy-300 hover:text-white",
              "hover:bg-navy-800 rounded-lg transition-colors"
            )}
            aria-label="Export chart"
            title="Export chart (coming soon)"
          >
            <Download className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Export</span>
          </button>
        </div>
      </div>

      {/* Chart Area */}
      <div className="p-6">
        <div className="h-80" role="img" aria-label="Financial projection chart showing revenue and expenses over time">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart 
              data={data} 
              margin={{ top: 10, right: 20, left: 10, bottom: 5 }}
            >
              <defs>
                <linearGradient id="revenueGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#22c55e" stopOpacity={0.15}/>
                  <stop offset="95%" stopColor="#22c55e" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="expenseGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#ef4444" stopOpacity={0.15}/>
                  <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                </linearGradient>
              </defs>
              
              <CartesianGrid 
                strokeDasharray="3 3" 
                stroke="#e2e8f0" 
                vertical={false}
                opacity={0.6}
              />
              
              <XAxis 
                dataKey="year" 
                tick={{ fontSize: 12, fill: '#64748b', fontWeight: 500 }}
                tickLine={false}
                axisLine={{ stroke: '#cbd5e1', strokeWidth: 1 }}
                label={{ 
                  value: 'Fiscal Year', 
                  position: 'insideBottom', 
                  offset: -5,
                  style: { fontSize: 12, fill: '#475569', fontWeight: 600 }
                }}
              />
              
              <YAxis 
                tickFormatter={formatCurrency}
                tick={{ fontSize: 12, fill: '#64748b', fontWeight: 500 }}
                tickLine={false}
                axisLine={false}
                width={80}
                label={{ 
                  value: 'Amount ($)', 
                  angle: -90, 
                  position: 'insideLeft',
                  style: { fontSize: 12, fill: '#475569', fontWeight: 600 }
                }}
              />
              
              <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(148, 163, 184, 0.1)' }} />
              
              <Legend 
                wrapperStyle={{ paddingTop: '20px' }}
                formatter={(value) => (
                  <span className="text-sm text-navy-600 font-medium">{value}</span>
                )}
                iconType="circle"
              />
              
              {/* Fiscal cliff reference line */}
              {fiscalCliffYear && (
                <ReferenceLine
                  x={fiscalCliffYear}
                  stroke="#f59e0b"
                  strokeWidth={2}
                  strokeDasharray="5 5"
                  label={{ 
                    value: 'Deficit', 
                    position: 'top',
                    fill: '#f59e0b',
                    fontSize: 11,
                    fontWeight: 600
                  }}
                />
              )}
              
              {/* Area fills for visual appeal */}
              <Area
                type="monotone"
                dataKey="revenue"
                stroke="transparent"
                fill="url(#revenueGradient)"
                isAnimationActive={true}
                animationDuration={800}
              />
              <Area
                type="monotone"
                dataKey="expenses"
                stroke="transparent"
                fill="url(#expenseGradient)"
                isAnimationActive={true}
                animationDuration={800}
              />
              
              {/* Revenue line */}
              <Line
                type="monotone"
                dataKey="revenue"
                name="Revenue"
                stroke="#22c55e"
                strokeWidth={3}
                dot={false}
                activeDot={{ 
                  r: 5, 
                  fill: '#22c55e', 
                  stroke: '#fff', 
                  strokeWidth: 2,
                  style: { filter: 'drop-shadow(0 2px 4px rgba(34, 197, 94, 0.3))' }
                }}
                isAnimationActive={true}
                animationDuration={1000}
              />
              
              {/* Expenses line */}
              <Line
                type="monotone"
                dataKey="expenses"
                name="Expenses"
                stroke="#ef4444"
                strokeWidth={3}
                dot={false}
                activeDot={{ 
                  r: 5, 
                  fill: '#ef4444', 
                  stroke: '#fff', 
                  strokeWidth: 2,
                  style: { filter: 'drop-shadow(0 2px 4px rgba(239, 68, 68, 0.3))' }
                }}
                isAnimationActive={true}
                animationDuration={1000}
              />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
        
        {/* Chart Legend Helper */}
        <div className="mt-4 pt-4 border-t border-navy-100 flex flex-wrap items-center justify-center gap-4 text-xs text-navy-500">
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-success-500" aria-hidden="true"></span>
            <span>Higher is better</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-error-500" aria-hidden="true"></span>
            <span>Lower is better</span>
          </div>
          {fiscalCliffYear && (
            <div className="flex items-center gap-1.5">
              <span className="w-3 h-0.5 bg-warning-500" style={{ width: '16px' }} aria-hidden="true"></span>
              <span>Deficit threshold</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

