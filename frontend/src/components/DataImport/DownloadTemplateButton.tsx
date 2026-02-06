import { Download } from 'lucide-react';
import { useState } from 'react';
import { importApi } from '../../services/api';
import { cn } from '../../lib/utils';
import type { DownloadTemplateButtonProps } from '../../types/import';

/**
 * Download Template Button Component
 * Allows users to download a CSV template for fiscal data import
 */
export function DownloadTemplateButton({
  variant = 'secondary',
  size = 'md',
}: DownloadTemplateButtonProps) {
  const [isDownloading, setIsDownloading] = useState(false);
  
  const handleDownload = async () => {
    setIsDownloading(true);
    try {
      await importApi.downloadTemplate();
    } catch (error) {
      console.error('Template download failed:', error);
      alert('Failed to download template. Please try again.');
    } finally {
      setIsDownloading(false);
    }
  };
  
  return (
    <button
      onClick={handleDownload}
      disabled={isDownloading}
      className={cn(
        'inline-flex items-center gap-2 rounded-lg font-medium transition-all',
        variant === 'primary' && 'bg-gold-500 text-navy-900 hover:bg-gold-600',
        variant === 'secondary' && 'bg-navy-100 text-navy-700 hover:bg-navy-200',
        size === 'sm' && 'px-3 py-1.5 text-sm',
        size === 'md' && 'px-4 py-2.5 text-base',
        size === 'lg' && 'px-6 py-3 text-lg',
        isDownloading && 'opacity-50 cursor-not-allowed'
      )}
      aria-label="Download CSV template"
    >
      <Download
        className={cn(
          size === 'sm' && 'w-4 h-4',
          size === 'md' && 'w-5 h-5',
          size === 'lg' && 'w-6 h-6'
        )}
        aria-hidden="true"
      />
      <span>{isDownloading ? 'Downloading...' : 'Download Template'}</span>
    </button>
  );
}
