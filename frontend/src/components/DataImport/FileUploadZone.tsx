import { Upload, X, FileText, AlertCircle } from 'lucide-react';
import { useState, useRef } from 'react';
import { cn } from '../../lib/utils';
import type { FileUploadZoneProps } from '../../types/import';

/**
 * File Upload Zone Component
 * Provides drag-and-drop file upload with fallback to traditional file picker
 */
export function FileUploadZone({
  onFileSelect,
  selectedFile,
  isUploading,
  accept = '.csv',
  maxSizeBytes = 5 * 1024 * 1024, // 5MB default
}: FileUploadZoneProps) {
  const [isDragActive, setIsDragActive] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const validateAndSelectFile = (file: File) => {
    // Validate file type
    if (!file.name.endsWith('.csv')) {
      setValidationError('Only CSV files are accepted');
      return;
    }
    
    // Validate file size
    if (maxSizeBytes && file.size > maxSizeBytes) {
      setValidationError(
        `File size exceeds ${(maxSizeBytes / 1024 / 1024).toFixed(1)}MB limit`
      );
      return;
    }
    
    setValidationError(null);
    onFileSelect(file);
  };
  
  const handleDragEnter = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(true);
  };
  
  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(false);
  };
  
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  };
  
  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(false);
    
    const file = e.dataTransfer.files[0];
    if (file) {
      validateAndSelectFile(file);
    }
  };
  
  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      validateAndSelectFile(file);
    }
  };
  
  const handleRemoveFile = () => {
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
    onFileSelect(null as any);
    setValidationError(null);
  };
  
  const handleClick = () => {
    if (!isUploading && !selectedFile) {
      fileInputRef.current?.click();
    }
  };
  
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if ((e.key === 'Enter' || e.key === ' ') && !isUploading && !selectedFile) {
      e.preventDefault();
      fileInputRef.current?.click();
    }
  };
  
  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };
  
  return (
    <div className="space-y-2">
      <div
        className={cn(
          'border-2 border-dashed rounded-xl p-8 transition-all cursor-pointer',
          isDragActive
            ? 'border-gold-500 bg-gold-50 border-solid'
            : 'border-navy-300 hover:border-navy-400',
          validationError && 'border-red-500 bg-red-50',
          selectedFile && 'border-green-500 bg-green-50',
          (isUploading || selectedFile) && 'cursor-default'
        )}
        onDragEnter={handleDragEnter}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={handleClick}
        onKeyDown={handleKeyDown}
        role="button"
        tabIndex={isUploading ? -1 : 0}
        aria-label="Upload CSV file. Click to browse or drag and drop"
        aria-describedby="upload-instructions"
      >
        <input
          ref={fileInputRef}
          type="file"
          accept={accept}
          onChange={handleFileInput}
          className="hidden"
          disabled={isUploading}
          aria-label="File input"
        />
        
        {!selectedFile && !validationError && (
          <div className="flex flex-col items-center text-center">
            <Upload
              className={cn(
                'w-12 h-12 mb-4',
                isDragActive ? 'text-gold-500' : 'text-navy-400'
              )}
              aria-hidden="true"
            />
            <p className="text-lg font-medium text-navy-900 mb-1">
              {isDragActive ? 'Drop file here' : 'Drag and drop or click to upload'}
            </p>
            <p className="text-sm text-navy-500" id="upload-instructions">
              CSV files only, maximum {(maxSizeBytes / 1024 / 1024).toFixed(0)}MB
            </p>
          </div>
        )}
        
        {selectedFile && !validationError && (
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <FileText className="w-8 h-8 text-green-600" aria-hidden="true" />
              <div>
                <p className="font-medium text-navy-900">{selectedFile.name}</p>
                <p className="text-sm text-navy-500">{formatFileSize(selectedFile.size)}</p>
              </div>
            </div>
            {!isUploading && (
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  handleRemoveFile();
                }}
                className="p-2 hover:bg-red-100 rounded-lg transition-colors"
                aria-label="Remove file"
              >
                <X className="w-5 h-5 text-red-600" aria-hidden="true" />
              </button>
            )}
          </div>
        )}
        
        {validationError && (
          <div className="flex items-center gap-3 text-red-700">
            <AlertCircle className="w-8 h-8" aria-hidden="true" />
            <div>
              <p className="font-medium">Upload Error</p>
              <p className="text-sm">{validationError}</p>
            </div>
          </div>
        )}
        
        {isUploading && (
          <div className="flex flex-col items-center">
            <div className="w-full bg-navy-200 rounded-full h-2 mb-3">
              <div
                className="bg-gold-500 h-2 rounded-full transition-all duration-300"
                style={{ width: '100%' }}
                role="progressbar"
                aria-valuenow={100}
                aria-valuemin={0}
                aria-valuemax={100}
              />
            </div>
            <p className="text-sm text-navy-600">Uploading...</p>
          </div>
        )}
      </div>
      
      {/* Screen reader status announcements */}
      <div role="status" aria-live="polite" aria-atomic="true" className="sr-only">
        {selectedFile && `File selected: ${selectedFile.name}`}
        {validationError && `Error: ${validationError}`}
        {isUploading && 'Uploading file'}
      </div>
    </div>
  );
}
