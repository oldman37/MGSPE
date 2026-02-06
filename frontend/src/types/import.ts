/**
 * Import-related type definitions for MGSPE Data Import UI
 */

// ============================================
// API Request/Response Types
// ============================================

/** Request parameters for fiscal data import */
export interface FiscalDataImportRequest {
  file: File;
  district_id: string;
  overwrite_existing: boolean;
  mark_as_actual: boolean;
  user_id?: string;
}

/** Validation error for a specific row */
export interface ImportValidationError {
  row_number: number;
  field?: string;
  error: string;
}

/** Response from fiscal data import API */
export interface FiscalDataImportResponse {
  success: boolean;
  rows_processed: number;
  rows_imported: number;
  rows_skipped: number;
  errors: ImportValidationError[];
  message: string;
  imported_years: number[];
}

// ============================================
// UI State Types
// ============================================

/** Upload progress state */
export interface UploadProgress {
  isUploading: boolean;
  progress: number; // 0-100
  bytesUploaded?: number;
  totalBytes?: number;
}

/** File validation result */
export interface FileValidation {
  isValid: boolean;
  errors: string[];
  warnings?: string[];
}

/** Import configuration options */
export interface ImportOptions {
  overwrite_existing: boolean;
  mark_as_actual: boolean;
}

/** Complete import state */
export interface ImportState {
  selectedFile: File | null;
  fileValidation: FileValidation | null;
  options: ImportOptions;
  uploadProgress: UploadProgress;
  importResult: FiscalDataImportResponse | null;
  error: string | null;
}

// ============================================
// Component Prop Types
// ============================================

/** Props for FileUploadZone component */
export interface FileUploadZoneProps {
  onFileSelect: (file: File) => void;
  selectedFile: File | null;
  isUploading: boolean;
  accept?: string;
  maxSizeBytes?: number;
}

/** Props for ImportOptionsPanel component */
export interface ImportOptionsPanelProps {
  options: ImportOptions;
  onOptionsChange: (options: Partial<ImportOptions>) => void;
  onImport: () => void;
  isUploading: boolean;
  disabled?: boolean;
}

/** Props for ValidationErrorsTable component */
export interface ValidationErrorsTableProps {
  errors: ImportValidationError[];
  totalRows: number;
  onDismiss?: () => void;
}

/** Props for ImportSuccessDialog component */
export interface ImportSuccessDialogProps {
  isOpen: boolean;
  onClose: () => void;
  result: FiscalDataImportResponse;
  districtName?: string;
}

/** Props for DownloadTemplateButton component */
export interface DownloadTemplateButtonProps {
  variant?: 'primary' | 'secondary';
  size?: 'sm' | 'md' | 'lg';
}
