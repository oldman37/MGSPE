import { AlertCircle, X } from 'lucide-react';
import type { ValidationErrorsTableProps } from '../../types/import';

/**
 * Validation Errors Table Component
 * Displays row-level validation errors in a scannable table format
 */
export function ValidationErrorsTable({
  errors,
  onDismiss,
}: ValidationErrorsTableProps) {
  // Limit display to first 50 errors
  const displayErrors = errors.slice(0, 50);
  const hasMoreErrors = errors.length > 50;
  
  return (
    <div className="bg-red-50 border border-red-200 rounded-xl overflow-hidden shadow-sm">
      {/* Error Summary */}
      <div className="bg-red-100 px-6 py-4 border-b border-red-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-red-600" aria-hidden="true" />
            <div>
              <h3 className="font-bold text-red-900">
                Import Failed - {errors.length} Validation Error{errors.length !== 1 ? 's' : ''}
              </h3>
              <p className="text-sm text-red-700">
                Fix the errors below and try uploading again
              </p>
            </div>
          </div>
          {onDismiss && (
            <button
              onClick={onDismiss}
              className="p-2 hover:bg-red-200 rounded-lg transition-colors"
              aria-label="Dismiss errors"
            >
              <X className="w-5 h-5 text-red-600" aria-hidden="true" />
            </button>
          )}
        </div>
      </div>
      
      {/* Error Details Table */}
      <div className="overflow-x-auto">
        <table className="w-full" aria-label="Import validation errors">
          <caption className="sr-only">
            {errors.length} validation error{errors.length !== 1 ? 's' : ''} found in uploaded file
          </caption>
          <thead className="bg-red-100">
            <tr>
              <th scope="col" className="px-4 py-3 text-left text-sm font-bold text-red-900">
                Row
              </th>
              <th scope="col" className="px-4 py-3 text-left text-sm font-bold text-red-900">
                Field
              </th>
              <th scope="col" className="px-4 py-3 text-left text-sm font-bold text-red-900">
                Error
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-red-200">
            {displayErrors.map((error, idx) => (
              <tr key={idx} className="hover:bg-red-50 transition-colors">
                <td className="px-4 py-3 font-mono text-sm text-navy-900 font-medium">
                  {error.row_number}
                </td>
                <td className="px-4 py-3 text-sm text-navy-700">
                  {error.field || '-'}
                </td>
                <td className="px-4 py-3 text-sm text-red-900">
                  {error.error}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      
      {hasMoreErrors && (
        <div className="px-6 py-3 bg-red-100 border-t border-red-200">
          <p className="text-sm text-red-800 font-medium">
            ...and {errors.length - 50} more error{errors.length - 50 !== 1 ? 's' : ''}
          </p>
        </div>
      )}
      
      {/* Helpful tips */}
      <div className="px-6 py-4 bg-white border-t border-red-200">
        <p className="text-sm text-navy-600">
          <span className="font-medium">💡 Tip:</span> Download the template to ensure correct formatting and required columns.
        </p>
      </div>
    </div>
  );
}
