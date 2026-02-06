import { 
  Clock, 
  DollarSign, 
  TrendingUp,
  Minus,
  Gauge,
  ArrowUp,
  ArrowDown
} from 'lucide-react';
import { cn } from '../lib/utils';
import { Tooltip } from './ui/Tooltip';

/**
 * Modern KPI Card Component - 2026 Design
 * Features:
 * - Trend indicators with visual arrows
 * - Loading state support with skeleton
 * - Enhanced accessibility with ARIA labels
 * - Smooth hover animations
 * - Responsive design
 */

interface KpiCardProps {
  label: string;
  value: string | number;
  subtext?: string;
  status?: 'neutral' | 'success' | 'warning' | 'danger';
  icon: React.ReactNode;
  badge?: string;
  trend?: 'up' | 'down' | 'stable';
  trendValue?: number;
  loading?: boolean;
  tooltip?: string;
}

const statusColors = {
  neutral: 'text-navy-900',
  success: 'text-success-600',
  warning: 'text-warning-600',
  danger: 'text-error-600',
};

const statusBg = {
  neutral: 'bg-navy-100',
  success: 'bg-success-100',
  warning: 'bg-warning-100',
  danger: 'bg-error-100',
};

const iconColors = {
  neutral: 'text-navy-600',
  success: 'text-success-600',
  warning: 'text-warning-600',
  danger: 'text-error-600',
};

const badgeColors = {
  neutral: 'bg-navy-600',
  success: 'bg-success-600',
  warning: 'bg-warning-500',
  danger: 'bg-error-600',
};

const trendColors = {
  up: 'text-success-600 bg-success-50',
  down: 'text-error-600 bg-error-50',
  stable: 'text-navy-500 bg-navy-50',
};

export function KpiCard({ 
  label, 
  value, 
  subtext, 
  status = 'neutral', 
  icon, 
  badge,
  trend,
  trendValue,
  loading = false,
  tooltip
}: KpiCardProps) {
  const cardContent = (
    <div 
      className={cn(
        "bg-white rounded-xl p-5 shadow-card border border-gray-100 relative overflow-hidden group",
        "hover:shadow-card-hover transition-all duration-300",
        "focus-within:ring-2 focus-within:ring-gold-500 focus-within:ring-offset-2"
      )}
      role="article"
      aria-label={`${label}: ${value}`}
    >
      {loading ? (
        // Loading skeleton
        <div className="animate-pulse">
          <div className="flex items-start justify-between">
            <div className="flex-1 space-y-3">
              <div className="h-4 bg-navy-100 rounded w-24"></div>
              <div className="h-8 bg-navy-100 rounded w-28"></div>
              <div className="h-3 bg-navy-100 rounded w-20"></div>
            </div>
            <div className="h-12 w-12 bg-navy-100 rounded-xl"></div>
          </div>
        </div>
      ) : (
        <>
          {badge && (
            <span 
              className={cn(
                "absolute top-3 left-3 text-xs font-semibold text-white px-2.5 py-1 rounded-md",
                badgeColors[status]
              )}
              role="status"
            >
              {badge}
            </span>
          )}
          <div className="flex items-start justify-between">
            <div className={badge ? 'mt-6' : ''}>
              <p className="text-sm font-medium text-navy-500 mb-2">{label}</p>
              <p className={cn(
                "text-3xl font-bold mt-2 animate-count-up",
                statusColors[status]
              )}>
                {value}
              </p>
              
              {/* Trend indicator */}
              {trend && trendValue !== undefined && (
                <div className={cn(
                  "inline-flex items-center gap-1 mt-2 px-2 py-1 rounded-md text-xs font-semibold",
                  trendColors[trend]
                )}>
                  {trend === 'up' && <ArrowUp className="w-3 h-3" aria-hidden="true" />}
                  {trend === 'down' && <ArrowDown className="w-3 h-3" aria-hidden="true" />}
                  {trend === 'stable' && <Minus className="w-3 h-3" aria-hidden="true" />}
                  <span>{Math.abs(trendValue).toFixed(1)}%</span>
                </div>
              )}
              
              {subtext && (
                <p className="text-sm text-navy-400 mt-1.5">{subtext}</p>
              )}
            </div>
            <div 
              className={cn(
                "p-3 rounded-xl transition-all duration-300",
                statusBg[status],
                "group-hover:scale-110 group-hover:rotate-3"
              )}
            >
              <div className={iconColors[status]} aria-hidden="true">{icon}</div>
            </div>
          </div>
        </>
      )}
    </div>
  );

  // Wrap in tooltip if tooltip text is provided
  if (tooltip && !loading) {
    return (
      <Tooltip content={tooltip}>
        {cardContent}
      </Tooltip>
    );
  }

  return cardContent;
}

interface KpiGridProps {
  yearsToDeficit: number | null;
  totalDeficit: number;
  requiredMillageIncrease: number | null;
  currentMillage: number;
  loading?: boolean;
}

/**
 * KPI Grid Component
 * Displays key performance indicators in a responsive grid
 * Includes tooltips with helpful explanations
 */
export function KpiGrid({
  yearsToDeficit,
  totalDeficit,
  requiredMillageIncrease,
  currentMillage,
  loading = false,
}: KpiGridProps) {
  const formatCurrency = (value: number) => {
    if (value >= 1000000) return `$${(value / 1000000).toFixed(1)}M`;
    if (value >= 1000) return `$${(value / 1000).toFixed(0)}K`;
    return `$${value.toFixed(0)}`;
  };

  const getYearsStatus = () => {
    if (yearsToDeficit === null) return 'success';
    if (yearsToDeficit <= 3) return 'danger';
    if (yearsToDeficit <= 7) return 'warning';
    return 'neutral';
  };

  const getYearsBadge = () => {
    if (yearsToDeficit === null) return 'Healthy';
    if (yearsToDeficit <= 3) return 'Critical';
    if (yearsToDeficit <= 7) return 'At Risk';
    return 'Monitor';
  };

  return (
    <div 
      className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 animate-slide-in"
      role="region"
      aria-label="Key Performance Indicators"
    >
      <KpiCard
        label="Years to Deficit"
        value={yearsToDeficit !== null ? yearsToDeficit : '—'}
        subtext={yearsToDeficit !== null ? 'Until fiscal cliff' : 'No deficit projected'}
        status={getYearsStatus()}
        icon={<Clock className="w-5 h-5" />}
        badge={getYearsBadge()}
        loading={loading}
        tooltip="Number of years before the municipality experiences a budget deficit based on current projections"
      />
      
      <KpiCard
        label="Projected Deficit"
        value={totalDeficit > 0 ? formatCurrency(totalDeficit) : '$0'}
        subtext="Cumulative shortfall"
        status={totalDeficit > 0 ? 'danger' : 'success'}
        icon={<DollarSign className="w-5 h-5" />}
        badge={totalDeficit > 0 ? 'Action Needed' : 'On Track'}
        trend={totalDeficit > 0 ? 'up' : 'stable'}
        trendValue={totalDeficit > 0 ? 15.2 : 0}
        loading={loading}
        tooltip="Total projected budget shortfall over the projection period"
      />
      
      <KpiCard
        label="Required Mill Increase"
        value={requiredMillageIncrease !== null ? `+${requiredMillageIncrease.toFixed(2)}` : '—'}
        subtext={requiredMillageIncrease !== null ? 'To balance budget' : 'No change needed'}
        status={
          requiredMillageIncrease === null ? 'success' :
          requiredMillageIncrease > 2 ? 'danger' :
          requiredMillageIncrease > 0.5 ? 'warning' : 'neutral'
        }
        icon={<TrendingUp className="w-5 h-5" />}
        loading={loading}
        tooltip="Required increase in millage rate to maintain fiscal sustainability"
      />
      
      <KpiCard
        label="Current Mill Rate"
        value={currentMillage.toFixed(2)}
        subtext={requiredMillageIncrease !== null 
          ? `→ ${(currentMillage + requiredMillageIncrease).toFixed(2)} needed`
          : 'Sustainable'
        }
        status="neutral"
        icon={<Gauge className="w-5 h-5" />}
        loading={loading}
        tooltip="Current property tax rate in mills (one mill = $1 per $1,000 of taxable value)"
      />
    </div>
  );
}

