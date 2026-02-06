import * as Dialog from '@radix-ui/react-dialog';
import { CheckCircle2, X } from 'lucide-react';
import type { ImportSuccessDialogProps } from '../../types/import';

/**
 * Import Success Dialog Component
 * Modal confirmation of successful import with statistics
 */
export function ImportSuccessDialog({
  isOpen,
  onClose,
  result,
  districtName,
}: ImportSuccessDialogProps) {
  return (
    <Dialog.Root open={isOpen} onOpenChange={onClose}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 bg-black/50 animate-fade-in z-50" />
        <Dialog.Content
          className="fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-white rounded-xl shadow-2xl max-w-md w-full p-6 animate-scale-in z-50 focus:outline-none"
        >
          {/* Success Icon */}
          <div className="flex justify-center mb-4">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center">
              <CheckCircle2 className="w-10 h-10 text-green-600" aria-hidden="true" />
            </div>
          </div>
          
          {/* Title */}
          <Dialog.Title className="text-2xl font-bold text-center text-navy-900 mb-2">
            Import Successful!
          </Dialog.Title>
          
          {/* Description */}
          <Dialog.Description className="text-center text-navy-600 mb-6">
            {districtName
              ? `Fiscal data imported for ${districtName}`
              : 'Fiscal data imported successfully'}
          </Dialog.Description>
          
          {/* Statistics */}
          <div className="bg-navy-50 rounded-lg p-4 space-y-3 mb-6">
            <div className="flex justify-between items-center">
              <span className="text-navy-600">Rows Processed:</span>
              <span className="font-bold text-navy-900">{result.rows_processed}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-navy-600">Rows Imported:</span>
              <span className="font-bold text-green-600">{result.rows_imported}</span>
            </div>
            {result.rows_skipped > 0 && (
              <div className="flex justify-between items-center">
                <span className="text-navy-600">Rows Skipped:</span>
                <span className="font-bold text-amber-600">{result.rows_skipped}</span>
              </div>
            )}
            <div className="flex justify-between items-center pt-3 border-t border-navy-200">
              <span className="text-navy-600">Years Imported:</span>
              <span className="font-bold text-navy-900">
                {result.imported_years.length > 0
                  ? result.imported_years.join(', ')
                  : 'None'}
              </span>
            </div>
          </div>
          
          {/* Action Buttons */}
          <div className="flex gap-3">
            <button
              onClick={onClose}
              className="flex-1 px-4 py-2.5 bg-navy-900 text-white rounded-lg hover:bg-navy-800 font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-navy-500 focus:ring-offset-2"
            >
              Close
            </button>
            <button
              onClick={() => {
                onClose();
                // Navigate to home/dashboard page
                window.location.href = '/';
              }}
              className="flex-1 px-4 py-2.5 bg-gold-500 text-navy-900 rounded-lg hover:bg-gold-600 font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-gold-500 focus:ring-offset-2"
            >
              View Projections
            </button>
          </div>
          
          {/* Close button */}
          <Dialog.Close asChild>
            <button
              className="absolute top-4 right-4 text-navy-400 hover:text-navy-600 transition-colors p-1 rounded-lg hover:bg-navy-100 focus:outline-none focus:ring-2 focus:ring-gold-500 focus:ring-offset-2"
              aria-label="Close dialog"
            >
              <X className="w-5 h-5" aria-hidden="true" />
            </button>
          </Dialog.Close>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
