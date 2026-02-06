import { cn } from '../../lib/utils';
import type { ImportOptionsPanelProps } from '../../types/import';

/**
 * Import Options Panel Component
 * Provides configuration checkboxes and import trigger button
 */
export function ImportOptionsPanel({
  options,
  onOptionsChange,
  onImport,
  isUploading,
  disabled = false,
}: ImportOptionsPanelProps) {
  return (
    <div className="bg-white rounded-xl border border-navy-200 p-6 shadow-sm">
      <h3 className="text-lg font-bold text-navy-900 mb-4">Import Options</h3>
      
      <div className="space-y-4">
        {/* Overwrite checkbox */}
        <label className="flex items-start gap-3 cursor-pointer group">
          <input
            type="checkbox"
            checked={options.overwrite_existing}
            onChange={(e) =>
              onOptionsChange({ overwrite_existing: e.target.checked })
            }
            disabled={disabled || isUploading}
            className="mt-1 w-4 h-4 rounded border-navy-300 text-gold-500 focus:ring-2 focus:ring-gold-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
          />
          <div className="flex-1">
            <span className="font-medium text-navy-900 group-hover:text-navy-700">
              Overwrite existing data
            </span>
            <p className="text-sm text-navy-500 mt-0.5">
              Replace fiscal years that already exist in the database. If unchecked, duplicate years will be skipped.
            </p>
          </div>
        </label>
        
        {/* Mark as actual checkbox */}
        <label className="flex items-start gap-3 cursor-pointer group">
          <input
            type="checkbox"
            checked={options.mark_as_actual}
            onChange={(e) =>
              onOptionsChange({ mark_as_actual: e.target.checked })
            }
            disabled={disabled || isUploading}
            className="mt-1 w-4 h-4 rounded border-navy-300 text-gold-500 focus:ring-2 focus:ring-gold-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
          />
          <div className="flex-1">
            <span className="font-medium text-navy-900 group-hover:text-navy-700">
              Mark as historical data
            </span>
            <p className="text-sm text-navy-500 mt-0.5">
              Flag this data as actual historical values (recommended for past years).
            </p>
          </div>
        </label>
      </div>
      
      <button
        onClick={onImport}
        disabled={disabled || isUploading}
        className={cn(
          'w-full mt-6 px-4 py-3 rounded-lg font-medium transition-all',
          'bg-gold-500 text-navy-900 hover:bg-gold-600 active:bg-gold-700',
          'focus:outline-none focus:ring-2 focus:ring-gold-500 focus:ring-offset-2',
          'disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:bg-gold-500',
          'flex items-center justify-center gap-2'
        )}
      >
        {isUploading ? (
          <>
            <div className="w-5 h-5 border-2 border-navy-900 border-t-transparent rounded-full animate-spin" />
            <span>Importing...</span>
          </>
        ) : (
          <span>Import Data</span>
        )}
      </button>
    </div>
  );
}
