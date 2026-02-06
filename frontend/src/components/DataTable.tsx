import { Table2, ArrowUpDown, Download } from 'lucide-react';
import { useState } from 'react';
import type { ProjectionYear } from '../types';
import { cn } from '../lib/utils';

/**
 * Modern Data Table Component - 2026 Design
 * Features:
 * - Sortable columns
 * - Responsive design with mobile card layout
 * - Hover effects and visual feedback
 * - Better accessibility with ARIA labels
 * - Semantic color coding for deficits
 */

interface DataTableProps {
  data: ProjectionYear[];
}

type SortField = 'year' | 'population' | 'revenue' | 'expenses' | 'net_position';
type SortDirection = 'asc' | 'desc';

const formatCurrency = (value: number) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value);
};

const formatNumber = (value: number) => {
  return new Intl.NumberFormat('en-US').format(Math.round(value));
};

export function DataTable({ data }: DataTableProps) {
  const [sortField, setSortField] = useState<SortField>('year');
  const [sortDirection, setSortDirection] = useState<SortDirection>('asc');

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('asc');
    }
  };

  const sortedData = [...(data || [])].sort((a, b) => {
    const multiplier = sortDirection === 'asc' ? 1 : -1;
    return (a[sortField] - b[sortField]) * multiplier;
  });

  if (!data || data.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-card border border-gray-100 p-8 text-center">
        <div className="w-12 h-12 bg-navy-100 rounded-xl flex items-center justify-center mx-auto mb-4">
          <Table2 className="w-6 h-6 text-navy-500" aria-hidden="true" />
        </div>
        <p className="text-navy-600 font-medium">No data to display</p>
        <p className="text-navy-400 text-sm mt-1">Run a projection to see detailed results</p>
      </div>
    );
  }

  return (
    <div 
      className="bg-white rounded-xl shadow-card border border-gray-100 overflow-hidden"
      role="region"
      aria-label="Yearly financial breakdown table"
    >
      {/* Table Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100 bg-navy-900">
        <div>
          <h3 className="text-base font-bold text-white">Yearly Financial Breakdown</h3>
          <p className="text-xs text-navy-300 mt-0.5">{sortedData.length} years projected</p>
        </div>
        <button
          className={cn(
            "hidden sm:flex items-center gap-1.5 px-3 py-1.5",
            "text-xs font-medium text-navy-300 hover:text-white",
            "hover:bg-navy-800 rounded-lg transition-colors"
          )}
          aria-label="Export table data"
          title="Export table (coming soon)"
        >
          <Download className="w-3.5 h-3.5" aria-hidden="true" />
          <span>Export</span>
        </button>
      </div>
      
      {/* Desktop Table View */}
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full" role="table">
          <thead>
            <tr className="bg-navy-50">
              {[
                { field: 'year' as SortField, label: 'Year' },
                { field: 'population' as SortField, label: 'Population' },
                { field: 'revenue' as SortField, label: 'Revenue' },
                { field: 'expenses' as SortField, label: 'Expenses' },
                { field: 'net_position' as SortField, label: 'Net Position' },
                { field: 'net_position' as SortField, label: 'Status' },
              ].map(({ field, label }) => (
                <th key={field + label} className="px-4 py-3" scope="col">
                  <button
                    onClick={() => label !== 'Status' && handleSort(field)}
                    className={cn(
                      "flex items-center gap-1.5 text-xs font-bold text-navy-600 uppercase tracking-wider",
                      "hover:text-navy-900 transition-colors",
                      field !== 'year' && 'ml-auto'
                    )}
                    aria-label={`Sort by ${label}`}
                    disabled={label === 'Status'}
                  >
                    <span>{label}</span>
                    {label !== 'Status' && (
                      <ArrowUpDown 
                        className={cn(
                          "w-3.5 h-3.5",
                          sortField === field ? "text-gold-500" : "text-navy-400"
                        )} 
                        aria-hidden="true"
                      />
                    )}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {sortedData.map((row, index) => {
              const isDeficit = row.net_position < 0;
              const alert = row.solvency_alert;
              const severityConfig = {
                'SURPLUS': { emoji: '✅', color: 'text-success-600', bg: 'bg-success-50' },
                'AT_RISK': { emoji: '⚠️', color: 'text-warning-600', bg: 'bg-warning-50' },
                'DEFICIT': { emoji: '🔶', color: 'text-error-600', bg: 'bg-error-50' },
                'CRITICAL': { emoji: '🔴', color: 'text-error-700', bg: 'bg-error-100' },
              };
              const severity = alert ? severityConfig[alert.status as keyof typeof severityConfig] : severityConfig['SURPLUS'];
              
              return (
                <tr 
                  key={row.year}
                  className={cn(
                    "transition-all hover:shadow-inner",
                    alert?.status === 'CRITICAL' 
                      ? "bg-error-50 hover:bg-error-100" 
                      : alert?.status === 'DEFICIT'
                        ? "bg-warning-50/50 hover:bg-warning-100/50"
                        : alert?.status === 'AT_RISK'
                          ? "bg-warning-50/30 hover:bg-warning-50/50"
                          : index % 2 === 0 
                            ? "bg-white hover:bg-navy-50" 
                            : "bg-gray-50/50 hover:bg-navy-50"
                  )}
                  role="row"
                >
                  <td className="px-4 py-3.5 text-sm font-bold text-navy-900" role="cell">
                    {row.year}
                  </td>
                  <td className="px-4 py-3.5 text-sm text-navy-600 text-right font-medium tabular-nums" role="cell">
                    {formatNumber(row.population)}
                  </td>
                  <td className="px-4 py-3.5 text-sm text-success-600 text-right font-semibold tabular-nums" role="cell">
                    {formatCurrency(row.revenue)}
                  </td>
                  <td className="px-4 py-3.5 text-sm text-navy-600 text-right font-semibold tabular-nums" role="cell">
                    {formatCurrency(row.expenses)}
                  </td>
                  <td 
                    className={cn(
                      "px-4 py-3.5 text-sm text-right font-bold tabular-nums",
                      isDeficit ? "text-error-600" : "text-success-600"
                    )} 
                    role="cell"
                  >
                    {formatCurrency(row.net_position)}
                  </td>
                  <td className="px-4 py-3.5 text-right" role="cell">
                    <span className={cn(
                      "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold",
                      severity.bg, severity.color
                    )}>
                      <span aria-hidden="true">{severity.emoji}</span>
                      {alert?.status || 'SURPLUS'}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Mobile Card View */}
      <div className="md:hidden divide-y divide-gray-100">
        {sortedData.map((row) => {
          const isDeficit = row.net_position < 0;
          const alert = row.solvency_alert;
          const severityConfig = {
            'SURPLUS': { emoji: '✅', color: 'text-success-600', bg: 'bg-success-50' },
            'AT_RISK': { emoji: '⚠️', color: 'text-warning-600', bg: 'bg-warning-50' },
            'DEFICIT': { emoji: '🔶', color: 'text-error-600', bg: 'bg-error-50' },
            'CRITICAL': { emoji: '🔴', color: 'text-error-700', bg: 'bg-error-100' },
          };
          const severity = alert ? severityConfig[alert.status as keyof typeof severityConfig] : severityConfig['SURPLUS'];
          
          return (
            <div 
              key={row.year}
              className={cn(
                "p-4 transition-colors",
                alert?.status === 'CRITICAL' ? "bg-error-50" :
                alert?.status === 'DEFICIT' ? "bg-warning-50/50" :
                alert?.status === 'AT_RISK' ? "bg-warning-50/30" :
                "bg-white hover:bg-navy-50"
              )}
            >
              <div className="flex items-center justify-between mb-3">
                <span className="text-base font-bold text-navy-900">Year {row.year}</span>
                <span className={cn(
                  "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold",
                  severity.bg, severity.color
                )}>
                  <span aria-hidden="true">{severity.emoji}</span>
                  {alert?.status || 'SURPLUS'}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-3 text-sm">
                <div>
                  <p className="text-xs text-navy-500 font-medium mb-1">Population</p>
                  <p className="font-semibold text-navy-900 tabular-nums">{formatNumber(row.population)}</p>
                </div>
                <div>
                  <p className="text-xs text-navy-500 font-medium mb-1">Revenue</p>
                  <p className="font-semibold text-success-600 tabular-nums">{formatCurrency(row.revenue)}</p>
                </div>
                <div>
                  <p className="text-xs text-navy-500 font-medium mb-1">Expenses</p>
                  <p className="font-semibold text-navy-900 tabular-nums">{formatCurrency(row.expenses)}</p>
                </div>
                <div>
                  <p className="text-xs text-navy-500 font-medium mb-1">Net Position</p>
                  <p className={cn(
                    "font-semibold tabular-nums",
                    isDeficit ? "text-error-600" : "text-success-600"
                  )}>
                    {formatCurrency(row.net_position)}
                  </p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

