import { DollarSign, AlertCircle, Info } from 'lucide-react';
import type { ProjectionYear } from '../types';
import { Tooltip } from './ui/Tooltip';

/**
 * Tax Impact Panel - Shows Layer C tax calculator results
 * Displays severity levels and required tax increases
 */

interface TaxImpactPanelProps {
  projections: ProjectionYear[];
}

export function TaxImpactPanel({ projections }: TaxImpactPanelProps) {
  if (!projections || projections.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-card border border-gray-100 p-6">
        <div className="flex items-center gap-2 mb-4">
          <div className="w-8 h-8 rounded-lg bg-gold-100 flex items-center justify-center">
            <DollarSign className="w-4 h-4 text-gold-600" />
          </div>
          <h3 className="text-sm font-bold text-navy-900">Tax Impact Analysis</h3>
        </div>
        <p className="text-sm text-navy-500">Run a projection to see tax recommendations</p>
      </div>
    );
  }

  // Find years with deficits
  const deficitYears = projections.filter(p => p.solvency_alert && p.solvency_alert.status !== 'SURPLUS');
  const worstYear = deficitYears.reduce((worst, current) => {
    const worstMills = worst.solvency_alert?.required_additional_mills || 0;
    const currentMills = current.solvency_alert?.required_additional_mills || 0;
    return currentMills > worstMills ? current : worst;
  }, deficitYears[0] || projections[0]);

  const severityStats = {
    'SURPLUS': projections.filter(p => p.solvency_alert?.status === 'SURPLUS').length,
    'AT_RISK': projections.filter(p => p.solvency_alert?.status === 'AT_RISK').length,
    'DEFICIT': projections.filter(p => p.solvency_alert?.status === 'DEFICIT').length,
    'CRITICAL': projections.filter(p => p.solvency_alert?.status === 'CRITICAL').length,
  };

  const worstAlert = worstYear?.solvency_alert;

  return (
    <div className="bg-white rounded-xl shadow-card border border-gray-100 overflow-hidden">
      {/* Header */}
      <div className="px-5 py-4 border-b border-gray-100 bg-gradient-to-r from-gold-50 to-gold-100/50">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gold-500 flex items-center justify-center shadow-sm">
              <DollarSign className="w-4 h-4 text-white" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-navy-900">Tax Impact Analysis</h3>
              <p className="text-xs text-navy-500">Layer C: Solvency Calculator</p>
            </div>
          </div>
          <Tooltip content="Shows required tax increases to maintain fiscal sustainability">
            <Info className="w-4 h-4 text-navy-400" />
          </Tooltip>
        </div>
      </div>

      {/* Severity Breakdown */}
      <div className="px-5 py-4 border-b border-gray-100 bg-navy-50/30">
        <div className="text-xs font-semibold text-navy-600 uppercase tracking-wide mb-3">
          Fiscal Health Over {projections.length} Years
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div className="flex items-center gap-2">
            <span className="text-lg">✅</span>
            <div>
              <div className="text-xs text-navy-500">Surplus</div>
              <div className="text-sm font-bold text-success-600">{severityStats.SURPLUS} years</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-lg">⚠️</span>
            <div>
              <div className="text-xs text-navy-500">At Risk</div>
              <div className="text-sm font-bold text-warning-600">{severityStats.AT_RISK} years</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-lg">🔶</span>
            <div>
              <div className="text-xs text-navy-500">Deficit</div>
              <div className="text-sm font-bold text-error-600">{severityStats.DEFICIT} years</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-lg">🔴</span>
            <div>
              <div className="text-xs text-navy-500">Critical</div>
              <div className="text-sm font-bold text-error-700">{severityStats.CRITICAL} years</div>
            </div>
          </div>
        </div>
      </div>

      {/* Worst Case Scenario */}
      {worstAlert && worstAlert.status !== 'SURPLUS' && (
        <div className="px-5 py-4">
          <div className="flex items-start gap-3 p-4 rounded-lg bg-error-50 border border-error-200">
            <AlertCircle className="w-5 h-5 text-error-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <div className="text-sm font-bold text-error-900 mb-2">
                Worst Year: {worstYear.year}
              </div>
              
              {worstAlert.required_additional_mills && (
                <div className="space-y-2 text-sm">
                  <div className="flex items-baseline justify-between">
                    <span className="text-navy-600">Required Tax Increase:</span>
                    <span className="font-bold text-error-700">
                      +{worstAlert.required_additional_mills.toFixed(2)} mills
                    </span>
                  </div>
                  
                  {worstAlert.tax_impact && (
                    <>
                      <div className="pt-2 border-t border-error-200">
                        <div className="text-xs font-semibold text-navy-500 uppercase mb-2">
                          Impact on $200K Home:
                        </div>
                        <div className="space-y-1 text-xs">
                          <div className="flex justify-between">
                            <span className="text-navy-600">Annual Increase:</span>
                            <span className="font-semibold text-error-700">
                              +${worstAlert.tax_impact.annual_increase.toFixed(2)}/year
                            </span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-navy-600">Monthly Increase:</span>
                            <span className="font-semibold text-error-700">
                              +${worstAlert.tax_impact.monthly_increase.toFixed(2)}/month
                            </span>
                          </div>
                          <div className="flex justify-between pt-1 border-t border-error-200">
                            <span className="text-navy-600">New Annual Tax:</span>
                            <span className="font-bold text-navy-900">
                              ${worstAlert.tax_impact.new_annual_tax.toFixed(2)}
                            </span>
                          </div>
                        </div>
                      </div>
                    </>
                  )}
                  
                  {worstAlert.deficit_percentage && (
                    <div className="flex items-baseline justify-between pt-2 border-t border-error-200">
                      <span className="text-navy-600 text-xs">Deficit to Revenue:</span>
                      <span className="font-bold text-error-700 text-xs">
                        {worstAlert.deficit_percentage.toFixed(1)}%
                      </span>
                    </div>
                  )}
                </div>
              )}
              
              {worstAlert.alert_message && (
                <div className="mt-3 pt-3 border-t border-error-200">
                  <p className="text-xs text-navy-700 italic">
                    {worstAlert.alert_message}
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* All Surplus */}
      {deficitYears.length === 0 && (
        <div className="px-5 py-6">
          <div className="flex items-start gap-3 p-4 rounded-lg bg-success-50 border border-success-200">
            <span className="text-2xl">✅</span>
            <div className="flex-1">
              <div className="text-sm font-bold text-success-900 mb-1">
                Fiscally Sustainable
              </div>
              <p className="text-xs text-success-700">
                No deficits projected over the {projections.length}-year period. 
                No tax increases required.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
