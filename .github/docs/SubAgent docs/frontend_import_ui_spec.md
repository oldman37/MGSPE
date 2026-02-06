# Frontend Data Import UI Specification
**MGSPE - Municipal Growth & Sustainability Projection Engine**  
*Specification Date: February 6, 2026*  
*Version: 1.0*

---

## Executive Summary

This specification defines a modern, accessible, and user-friendly data import interface for the MGSPE application. The feature will enable county staff to upload historical fiscal data via CSV files through an intuitive web interface, replacing the current requirement to use API tools directly.

### Key Architectural Decisions

1. **Integration Point**: New "Data Management" page accessible from main navigation
2. **Component Architecture**: Modular, reusable components following existing patterns
3. **State Management**: React hooks (useState, useReducer) with custom hooks for API integration
4. **File Upload Pattern**: Drag-and-drop with fallback to traditional file picker
5. **Error Display**: Expandable table showing row-level validation errors
6. **Technology Stack**: React 19, TypeScript, Radix UI, TailwindCSS (existing stack)
7. **No New Dependencies**: All features built with existing packages

### Business Value

- **Reduced Training**: County staff can import data without API knowledge
- **Error Prevention**: Real-time validation and clear error reporting
- **Efficiency**: Bulk import reduces data entry time from hours to minutes
- **Audit Trail**: Upload history provides accountability and rollback capability
- **Accessibility**: WCAG 2.2 AA compliant for government requirements

---

## Research Findings

### Sources Consulted

1. **MDN Web Docs - File API & Drag-and-Drop Events** (2024-2026)
   - Modern browser file handling APIs
   - Security considerations for file uploads
   - Accessibility guidelines for drag-and-drop interfaces

2. **React Hook Form Documentation** (2025-2026)
   - Not needed - using controlled components with existing patterns
   - Existing codebase uses direct state management

3. **Radix UI Documentation - Dialog Component** (2026)
   - Modal patterns for import confirmation/success
   - Accessible dialog implementation
   - Already available in package.json

4. **WCAG 2.2 Guidelines - File Upload Accessibility**
   - Keyboard-only navigation requirements
   - Screen reader compatibility for drag-and-drop
   - Focus management and ARIA labels

5. **Modern CSV Parsers & Validators** (2025-2026)
   - Client-side CSV preview capabilities
   - Row/column validation patterns
   - Memory-efficient large file handling

6. **Government Web Design System (USWDS)** - File Upload Components
   - Best practices for government applications
   - Error reporting patterns for non-technical users
   - Progress indicator designs

7. **React Best Practices - Error Boundaries & Loading States** (2024-2026)
   - Async operation error handling
   - User feedback during network requests
   - Graceful degradation patterns

8. **TailwindCSS - File Input Styling** (2026)
   - Modern file input designs
   - Drag-and-drop visual feedback
   - Responsive upload interfaces

### Key Insights

1. **Progressive Enhancement**: Start with basic file input, enhance with drag-and-drop
2. **Optimistic UI**: Show immediate feedback, handle errors gracefully
3. **Clear Visual Hierarchy**: Use color coding (navy for neutral, gold for actions, red for errors)
4. **Row-Level Errors**: Table format is most scannable for validation errors
5. **Multi-Step Process**: Separate upload → validate → confirm → import steps
6. **Template First**: Prominent download template button reduces format errors
7. **Mobile Considerations**: Responsive design for tablet use in field offices

---

## Component Architecture

### Component Hierarchy

```
DataManagementPage (New)
├── Header (Existing - Modified)
│   └── Navigation Item: "Data Management"
│
├── DataImportSection
│   ├── PageHeader
│   │   ├── Title & Description
│   │   └── DownloadTemplateButton
│   │
│   ├── DistrictSelector (if multiple districts)
│   │
│   ├── FileUploadZone
│   │   ├── DragDropArea
│   │   ├── FileInputTrigger
│   │   ├── UploadProgressBar (conditional)
│   │   └── SelectedFileInfo (conditional)
│   │
│   ├── ImportOptionsPanel (conditional - shown after file selected)
│   │   ├── OverwriteCheckbox
│   │   ├── MarkAsActualCheckbox
│   │   └── ImportButton
│   │
│   ├── ValidationErrorsTable (conditional - shown if errors)
│   │   ├── ErrorSummary
│   │   └── ErrorDetailsTable
│   │       ├── TableHeader
│   │       └── ErrorRow[]
│   │
│   └── ImportSuccessDialog (conditional - shown on success)
│       ├── SuccessIcon
│       ├── ImportStatistics
│       └── ActionButtons
│
└── ImportHistorySection (Future Enhancement)
    ├── HistoryTable
    └── RollbackButton[]
```

### Data Flow

```
User Action Flow:
┌──────────────┐
│ User selects │
│ district     │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Downloads template   │ ← Optional but recommended
└──────────────────────┘
       │
       ▼
┌──────────────────────┐
│ Prepares CSV file    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐    ┌─────────────────┐
│ Drags file or clicks │────▶│ File validated  │
│ upload button        │    │ (size, type)    │
└──────────────────────┘    └────┬────────────┘
       │                          │
       │ ◄────────────────────────┘
       │ (validation passed)
       ▼
┌──────────────────────┐
│ Configures options:  │
│ • Overwrite mode     │
│ • Mark as actual     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Clicks "Import Data" │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐    ┌─────────────────┐
│ API call initiated   │────▶│ Loading spinner │
│ Progress shown       │    │ displayed       │
└──────────────────────┘    └─────────────────┘
       │
       ├───────────────────┐
       │                   │
       ▼                   ▼
┌──────────────┐    ┌──────────────────┐
│ Success!     │    │ Validation       │
│              │    │ Errors           │
└──────┬───────┘    └──────┬───────────┘
       │                   │
       ▼                   ▼
┌──────────────┐    ┌──────────────────┐
│ Success      │    │ Error table      │
│ dialog shown │    │ with row details │
└──────────────┘    └──────────────────┘
```

---

## TypeScript Interface Definitions

```typescript
// File: frontend/src/types/import.ts

/**
 * Import-related type definitions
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
  onOptionsChange: (options: ImportOptions) => void;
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
```

---

## Detailed Component Specifications

### 1. DataManagementPage (New Page)

**File**: `frontend/src/pages/DataManagement.tsx`

**Purpose**: Main container page for all data import and management features

**State Management**:
```typescript
const [selectedDistrict, setSelectedDistrict] = useState<District | null>(null);
const [importState, setImportState] = useReducer(importReducer, initialImportState);
```

**Responsibilities**:
- Fetch and display district list
- Coordinate between sub-components
- Handle top-level error boundaries
- Manage page layout and navigation

**Props**: None (top-level page component)

**Behavior**:
- On mount: Fetch districts from API
- On district change: Reset import state
- On successful import: Show success dialog, optionally refresh projection data

---

### 2. FileUploadZone Component

**File**: `frontend/src/components/import/FileUploadZone.tsx`

**Purpose**: Drag-and-drop file upload area with fallback file input

**Props**:
```typescript
interface FileUploadZoneProps {
  onFileSelect: (file: File) => void;
  selectedFile: File | null;
  isUploading: boolean;
  accept?: string; // Default: ".csv"
  maxSizeBytes?: number; // Default: 5MB
}
```

**State**:
```typescript
const [isDragActive, setIsDragActive] = useState(false);
const [validationError, setValidationError] = useState<string | null>(null);
```

**Visual States**:
1. **Empty State**: Dashed border, upload icon, "Drag and drop or click to upload"
2. **Drag Active**: Solid gold border, highlight background, "Drop file here"
3. **File Selected**: File name, size, remove button, checkmark icon
4. **Uploading**: Progress bar, "Uploading..." text, percentage
5. **Error State**: Red border, error icon, error message

**Event Handlers**:
```typescript
const handleDragEnter = (e: React.DragEvent) => {
  e.preventDefault();
  setIsDragActive(true);
};

const handleDragLeave = (e: React.DragEvent) => {
  e.preventDefault();
  setIsDragActive(false);
};

const handleDrop = (e: React.DragEvent) => {
  e.preventDefault();
  setIsDragActive(false);
  
  const file = e.dataTransfer.files[0];
  validateAndSelectFile(file);
};

const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
  const file = e.target.files?.[0];
  if (file) validateAndSelectFile(file);
};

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
```

**Accessibility**:
- Hidden `<input type="file">` with proper labels
- Keyboard activation via Enter/Space on trigger button
- ARIA labels: `aria-label="Upload CSV file"`
- Screen reader announcements: `aria-live="polite"` for status updates
- Focus management: Focus on "Remove" button after file selection

**Styling** (TailwindCSS):
```tsx
<div
  className={cn(
    "border-2 border-dashed rounded-xl p-8 transition-all",
    isDragActive 
      ? "border-gold-500 bg-gold-50 border-solid" 
      : "border-navy-300 hover:border-navy-400",
    validationError && "border-red-500 bg-red-50"
  )}
  onDragEnter={handleDragEnter}
  onDragOver={(e) => e.preventDefault()}
  onDragLeave={handleDragLeave}
  onDrop={handleDrop}
>
  {/* Content */}
</div>
```

---

### 3. ImportOptionsPanel Component

**File**: `frontend/src/components/import/ImportOptionsPanel.tsx`

**Purpose**: Configuration checkboxes and import trigger button

**Props**:
```typescript
interface ImportOptionsPanelProps {
  options: ImportOptions;
  onOptionsChange: (options: ImportOptions) => void;
  onImport: () => void;
  isUploading: boolean;
  disabled?: boolean;
}
```

**Visual Structure**:
```tsx
<div className="bg-white rounded-xl border border-navy-200 p-6">
  <h3>Import Options</h3>
  
  <div className="space-y-4 mt-4">
    {/* Overwrite checkbox */}
    <label className="flex items-start gap-3">
      <input type="checkbox" ... />
      <div>
        <span>Overwrite existing data</span>
        <p className="text-sm text-navy-500">
          Replace fiscal years that already exist in the database
        </p>
      </div>
    </label>
    
    {/* Mark as actual checkbox */}
    <label className="flex items-start gap-3">
      <input type="checkbox" ... />
      <div>
        <span>Mark as historical data</span>
        <p className="text-sm text-navy-500">
          Flag this data as actual (vs. projected)
        </p>
      </div>
    </label>
  </div>
  
  <button
    onClick={onImport}
    disabled={disabled || isUploading}
    className="w-full mt-6 bg-gold-500 hover:bg-gold-600 ..."
  >
    {isUploading ? 'Importing...' : 'Import Data'}
  </button>
</div>
```

**Default Values**:
- `overwrite_existing`: `false`
- `mark_as_actual`: `true`

**Behavior**:
- Button disabled if no file selected or upload in progress
- Show loading spinner on button during upload
- Tooltips on checkbox labels for clarity

---

### 4. ValidationErrorsTable Component

**File**: `frontend/src/components/import/ValidationErrorsTable.tsx`

**Purpose**: Display row-level validation errors in scannable table format

**Props**:
```typescript
interface ValidationErrorsTableProps {
  errors: ImportValidationError[];
  totalRows: number;
  onDismiss?: () => void;
}
```

**Visual Structure**:
```tsx
<div className="bg-red-50 border border-red-200 rounded-xl overflow-hidden">
  {/* Error Summary */}
  <div className="bg-red-100 px-6 py-4 border-b border-red-200">
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-3">
        <AlertCircle className="w-5 h-5 text-red-600" />
        <div>
          <h3 className="font-bold text-red-900">
            Import Failed - {errors.length} Validation Error(s)
          </h3>
          <p className="text-sm text-red-700">
            Fix the errors below and try uploading again
          </p>
        </div>
      </div>
      {onDismiss && (
        <button onClick={onDismiss} aria-label="Dismiss errors">
          <X className="w-5 h-5" />
        </button>
      )}
    </div>
  </div>
  
  {/* Error Details Table */}
  <div className="overflow-x-auto">
    <table className="w-full">
      <thead className="bg-red-100">
        <tr>
          <th className="px-4 py-3 text-left">Row</th>
          <th className="px-4 py-3 text-left">Field</th>
          <th className="px-4 py-3 text-left">Error</th>
        </tr>
      </thead>
      <tbody>
        {errors.map((error, idx) => (
          <tr key={idx} className="border-t border-red-200">
            <td className="px-4 py-3 font-mono text-sm">
              {error.row_number}
            </td>
            <td className="px-4 py-3 text-sm">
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
  
  {/* Helpful tips */}
  <div className="px-6 py-4 bg-white border-t border-red-200">
    <p className="text-sm text-navy-600">
      💡 <strong>Tip:</strong> Download the template to ensure correct formatting
    </p>
  </div>
</div>
```

**Features**:
- Sortable columns (row number, field)- Row number in monospace font for scannability
- Limit display to first 50 errors (with "and X more..." message)
- Export errors to CSV option
- Color coding: Red for errors, consistent with design system

**Accessibility**:
- Proper table semantics (`<table>`, `<thead>`, `<tbody>`)
- Row/column headers with `scope` attributes
- Screen reader announcement of error count

---

### 5. ImportSuccessDialog Component

**File**: `frontend/src/components/import/ImportSuccessDialog.tsx`

**Purpose**: Modal confirmation of successful import with statistics

**Props**:
```typescript
interface ImportSuccessDialogProps {
  isOpen: boolean;
  onClose: () => void;
  result: FiscalDataImportResponse;
  districtName?: string;
}
```

**Implementation** (using Radix UI Dialog):
```tsx
import * as Dialog from '@radix-ui/react-dialog';
import { CheckCircle2, X } from 'lucide-react';

export function ImportSuccessDialog({ 
  isOpen, 
  onClose, 
  result,
  districtName 
}: ImportSuccessDialogProps) {
  return (
    <Dialog.Root open={isOpen} onOpenChange={onClose}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 bg-black/50 animate-fade-in" />
        <Dialog.Content 
          className="fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-white rounded-xl shadow-2xl max-w-md w-full p-6 animate-scale-in"
        >
          {/* Success Icon */}
          <div className="flex justify-center mb-4">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center">
              <CheckCircle2 className="w-10 h-10 text-green-600" />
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
              : 'Fiscal data imported successfully'
            }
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
                {result.imported_years.join(', ')}
              </span>
            </div>
          </div>
          
          {/* Action Buttons */}
          <div className="flex gap-3">
            <button
              onClick={onClose}
              className="flex-1 px-4 py-2.5 bg-navy-900 text-white rounded-lg hover:bg-navy-800 font-medium transition-colors"
            >
              Close
            </button>
            <button
              onClick={() => {
                onClose();
                // Navigate to projection page or refresh data
                window.location.href = '/';
              }}
              className="flex-1 px-4 py-2.5 bg-gold-500 text-navy-900 rounded-lg hover:bg-gold-600 font-medium transition-colors"
            >
              View Projections
            </button>
          </div>
          
          {/* Close button */}
          <Dialog.Close asChild>
            <button
              className="absolute top-4 right-4 text-navy-400 hover:text-navy-600 transition-colors"
              aria-label="Close dialog"
            >
              <X className="w-5 h-5" />
            </button>
          </Dialog.Close>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
```

**Accessibility**:
- Focus trap within dialog
- Escape key closes dialog
- Focus returns to trigger element on close
- ARIA labels for all interactive elements

---

### 6. DownloadTemplateButton Component

**File**: `frontend/src/components/import/DownloadTemplateButton.tsx`

**Purpose**: Button to download CSV template from backend

**Props**:
```typescript
interface DownloadTemplateButtonProps {
  variant?: 'primary' | 'secondary';
  size?: 'sm' | 'md' | 'lg';
}
```

**Implementation**:
```tsx
import { Download } from 'lucide-react';
import { useState } from 'react';
import { importApi } from '../../services/api';
import { cn } from '../../lib/utils';

export function DownloadTemplateButton({ 
  variant = 'secondary',
  size = 'md' 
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
        "inline-flex items-center gap-2 rounded-lg font-medium transition-all",
        variant === 'primary' && "bg-gold-500 text-navy-900 hover:bg-gold-600",
        variant === 'secondary' && "bg-navy-100 text-navy-700 hover:bg-navy-200",
        size === 'sm' && "px-3 py-1.5 text-sm",
        size === 'md' && "px-4 py-2.5 text-base",
        size === 'lg' && "px-6 py-3 text-lg",
        isDownloading && "opacity-50 cursor-not-allowed"
      )}
    >
      <Download className={cn(
        size === 'sm' && "w-4 h-4",
        size === 'md' && "w-5 h-5",
        size === 'lg' && "w-6 h-6"
      )} />
      <span>{isDownloading ? 'Downloading...' : 'Download Template'}</span>
    </button>
  );
}
```

---

## API Integration Requirements

### Service Layer Extension

**File**: `frontend/src/services/api.ts` (extend existing)

**New API Methods**:
```typescript
// Add to existing api.ts file

export const importApi = {
  /**
   * Upload CSV file for fiscal data import
   */
  uploadFiscalData: async (
    file: File,
    districtId: string,
    options: ImportOptions
  ): Promise<FiscalDataImportResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('district_id', districtId);
    formData.append('overwrite_existing', options.overwrite_existing.toString());
    formData.append('mark_as_actual', options.mark_as_actual.toString());
    formData.append('user_id', 'web_user'); // TODO: Get from auth context
    
    const response = await api.post<FiscalDataImportResponse>(
      '/api/v1/import/fiscal-data',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          // Optional: Track upload progress
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / (progressEvent.total || 1)
          );
          console.log(`Upload progress: ${percentCompleted}%`);
        },
      }
    );
    
    return response.data;
  },
  
  /**
   * Download CSV template
   */
  downloadTemplate: async (): Promise<void> => {
    const response = await api.get('/api/v1/import/template/fiscal-data', {
      responseType: 'blob',
    });
    
    // Create download link
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'fiscal_data_template.csv');
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },
};
```

**Error Handling**:
```typescript
// Extend api instance with interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 413) {
      throw new Error('File size exceeds 5MB limit');
    }
    if (error.response?.status === 400) {
      throw new Error(error.response.data.detail || 'Invalid file format');
    }
    if (error.response?.status === 404) {
      throw new Error('District not found');
    }
    throw error;
  }
);
```

---

## Custom Hook: useDataImport

**File**: `frontend/src/hooks/useDataImport.ts`

**Purpose**: Encapsulate import logic and state management

**Implementation**:
```typescript
import { useReducer, useCallback } from 'react';
import { importApi } from '../services/api';
import type { 
  ImportState, 
  ImportOptions,
  FiscalDataImportResponse 
} from '../types/import';

// State management
type ImportAction =
  | { type: 'SELECT_FILE'; payload: File }
  | { type: 'REMOVE_FILE' }
  | { type: 'UPDATE_OPTIONS'; payload: Partial<ImportOptions> }
  | { type: 'START_UPLOAD' }
  | { type: 'UPLOAD_SUCCESS'; payload: FiscalDataImportResponse }
  | { type: 'UPLOAD_ERROR'; payload: string }
  | { type: 'RESET' };

const initialState: ImportState = {
  selectedFile: null,
  fileValidation: null,
  options: {
    overwrite_existing: false,
    mark_as_actual: true,
  },
  uploadProgress: {
    isUploading: false,
    progress: 0,
  },
  importResult: null,
  error: null,
};

function importReducer(state: ImportState, action: ImportAction): ImportState {
  switch (action.type) {
    case 'SELECT_FILE':
      return {
        ...state,
        selectedFile: action.payload,
        error: null,
        importResult: null,
      };
    
    case 'REMOVE_FILE':
      return {
        ...state,
        selectedFile: null,
        fileValidation: null,
        importResult: null,
        error: null,
      };
    
    case 'UPDATE_OPTIONS':
      return {
        ...state,
        options: { ...state.options, ...action.payload },
      };
    
    case 'START_UPLOAD':
      return {
        ...state,
        uploadProgress: { isUploading: true, progress: 0 },
        error: null,
        importResult: null,
      };
    
    case 'UPLOAD_SUCCESS':
      return {
        ...state,
        uploadProgress: { isUploading: false, progress: 100 },
        importResult: action.payload,
        error: null,
      };
    
    case 'UPLOAD_ERROR':
      return {
        ...state,
        uploadProgress: { isUploading: false, progress: 0 },
        error: action.payload,
        importResult: null,
      };
    
    case 'RESET':
      return initialState;
    
    default:
      return state;
  }
}

export function useDataImport(districtId: string) {
  const [state, dispatch] = useReducer(importReducer, initialState);
  
  const selectFile = useCallback((file: File) => {
    dispatch({ type: 'SELECT_FILE', payload: file });
  }, []);
  
  const removeFile = useCallback(() => {
    dispatch({ type: 'REMOVE_FILE' });
  }, []);
  
  const updateOptions = useCallback((options: Partial<ImportOptions>) => {
    dispatch({ type: 'UPDATE_OPTIONS', payload: options });
  }, []);
  
  const uploadData = useCallback(async () => {
    if (!state.selectedFile) {
      dispatch({ type: 'UPLOAD_ERROR', payload: 'No file selected' });
      return;
    }
    
    dispatch({ type: 'START_UPLOAD' });
    
    try {
      const result = await importApi.uploadFiscalData(
        state.selectedFile,
        districtId,
        state.options
      );
      
      if (result.success) {
        dispatch({ type: 'UPLOAD_SUCCESS', payload: result });
      } else {
        dispatch({ 
          type: 'UPLOAD_ERROR', 
          payload: result.message || 'Import failed'
        });
      }
    } catch (error) {
      dispatch({ 
        type: 'UPLOAD_ERROR', 
        payload: error instanceof Error ? error.message : 'Import failed'
      });
    }
  }, [state.selectedFile, state.options, districtId]);
  
  const reset = useCallback(() => {
    dispatch({ type: 'RESET' });
  }, []);
  
  return {
    state,
    selectFile,
    removeFile,
    updateOptions,
    uploadData,
    reset,
  };
}
```

---

## User Flow Diagrams

### Happy Path Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. USER LANDS ON DATA MANAGEMENT PAGE                          │
│    • Sees page title, description, and download template button│
│    • District selector if multiple districts                    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. USER DOWNLOADS TEMPLATE (Recommended)                       │
│    • Clicks "Download Template" button                          │
│    • Gets fiscal_data_template.csv with headers + examples     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. USER PREPARES CSV FILE OFFLINE                              │
│    • Fills in historical fiscal data                            │
│    • Saves as .csv format                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. USER UPLOADS FILE                                            │
│    • Drags file to upload zone OR clicks to browse              │
│    • File validated: ✓ .csv extension ✓ <5MB size              │
│    • File info displayed (name, size)                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. USER CONFIGURES OPTIONS                                     │
│    • Import Options panel appears                               │
│    • User sets:                                                 │
│      ☐ Overwrite existing data (default: unchecked)            │
│      ☑ Mark as historical data (default: checked)              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. USER INITIATES IMPORT                                        │
│    • Clicks "Import Data" button                                │
│    • Button shows loading spinner                               │
│    • Progress bar animates (if file large enough)               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. BACKEND PROCESSES DATA                                       │
│    • CSV parsed and validated                                   │
│    • Rows imported to database                                  │
│    • Audit log entries created                                  │
│    • Response returned: {success: true, rows_imported: X}       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 8. SUCCESS DIALOG SHOWN                                         │
│    • ✅ "Import Successful!" heading                            │
│    • Statistics displayed:                                      │
│      - Rows processed: 5                                        │
│      - Rows imported: 5                                         │
│      - Years imported: 2020, 2021, 2022, 2023, 2024            │
│    • Action buttons: [Close] [View Projections]                │
└────────────────────────┬────────────────────────────────────────┘
                         │
        ┌────────────────┴────────────────┐
        │                                  │
        ▼                                  ▼
┌──────────────────┐            ┌──────────────────┐
│ USER CLOSES      │            │ USER VIEWS       │
│ DIALOG           │            │ PROJECTIONS      │
│                  │            │ • Navigates to   │
│ • Returns to     │            │   Dashboard      │
│   import page    │            │ • Runs projection│
│ • Can import     │            │   with new data  │
│   more data      │            │                  │
└──────────────────┘            └──────────────────┘
```

### Error Path 1: Validation Errors

```
[Steps 1-6 same as Happy Path]
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. BACKEND FINDS VALIDATION ERRORS                              │
│    • Row 3: Invalid year (999)                                  │
│    • Row 5: Negative revenue (-50000)                           │
│    • Row 8: Revenue breakdown doesn't match total               │
│    • Response: {success: false, errors: [...]}                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 8. VALIDATION ERROR TABLE DISPLAYED                             │
│    • ❌ "Import Failed - 3 Validation Error(s)" heading         │
│    • Table with rows:                                           │
│      | Row | Field         | Error                         |   │
│      |-----|---------------|-------------------------------|   │
│      | 3   | year          | Year must be between 1900-2100|   │
│      | 5   | total_revenue | Value must be greater than 0  |   │
│      | 8   | total_revenue | Breakdown doesn't match total |   │
│    • 💡 Tip: Download template for correct formatting          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 9. USER FIXES ERRORS                                            │
│    • Downloads template again (if needed)                       │
│    • Corrects errors in CSV file                                │
│    • Re-uploads corrected file                                  │
│    • [Returns to step 4]                                        │
└─────────────────────────────────────────────────────────────────┘
```

### Error Path 2: Network/Server Errors

```
[Steps 1-6 same as Happy Path]
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. NETWORK OR SERVER ERROR OCCURS                               │
│    • Network timeout                                            │
│    • Server 500 error                                           │
│    • Connection lost                                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 8. ERROR MESSAGE DISPLAYED                                      │
│    • Red banner at top of page:                                 │
│      ⚠ "Import failed: Network connection lost"                │
│      [Dismiss] [Retry]                                          │
│    • Import button re-enabled                                   │
│    • File still selected (no need to re-upload)                 │
└────────────────────────┬────────────────────────────────────────┘
                         │
        ┌────────────────┴────────────────┐
        │                                  │
        ▼                                  ▼
┌──────────────────┐            ┌──────────────────┐
│ USER DISMISSES   │            │ USER RETRIES     │
│ ERROR            │            │ IMPORT           │
│                  │            │ • Clicks Retry   │
│ • Can try again  │            │ • [Returns to    │
│   manually       │            │   step 6]        │
└──────────────────┘            └──────────────────┘
```

---

## Error Handling Strategy

### Error Categories

| Category | Examples | User Experience | Technical Handling |
|----------|----------|-----------------|-------------------|
| **Client-Side Validation** | Wrong file type, file too large | Immediate feedback, red border on upload zone | Validate before API call, show inline error |
| **CSV Format Errors** | Missing columns, invalid data types | Detailed error table after upload | Backend returns validation errors array |
| **Business Logic Errors** | Year already exists (no overwrite), district not found | User-friendly error message | HTTP 400 with descriptive detail |
| **Network Errors** | Timeout, connection lost | Retry button, preserve selected file | Axios interceptor handles, show retry UI |
| **Server Errors** | Database down, unexpected exception | Generic "Server error" message, contact support | HTTP 500, log to console, show fallback UI |

### Error Message Patterns

```typescript
// Error message generator utility
function getErrorMessage(error: unknown): string {
  if (error instanceof AxiosError) {
    // HTTP errors
    if (error.response?.status === 400) {
      return error.response.data.detail || 'Invalid request';
    }
    if (error.response?.status === 404) {
      return 'District not found. Please select a valid district.';
    }
    if (error.response?.status === 413) {
      return 'File size exceeds 5MB limit. Please reduce file size.';
    }
    if (error.response?.status >= 500) {
      return 'Server error. Please try again later or contact support.';
    }
    if (error.code === 'ECONNABORTED') {
      return 'Request timed out. Please check your connection and try again.';
    }
    if (error.code === 'ERR_NETWORK') {
      return 'Network error. Please check your internet connection.';
    }
  }
  
  if (error instanceof Error) {
    return error.message;
  }
  
  return 'An unexpected error occurred. Please try again.';
}
```

### User-Facing Error Messages

**Validation Errors**:
- ✅ **Good**: "Row 3: Year must be between 1900 and 2100 (got: 999)"
- ❌ **Bad**: "ValidationError: year field failed constraint ge=1900"

**Network Errors**:
- ✅ **Good**: "Connection lost. Your file is still selected - click Retry to continue."
- ❌ **Bad**: "ERR_NETWORK: socket hang up"

**File Errors**:
- ✅ **Good**: "Only CSV files are accepted. Please upload a .csv file."
- ❌ **Bad**: "Invalid MIME type: application/vnd.ms-excel"

---

## Accessibility Considerations

### WCAG 2.2 Compliance Requirements

| Criterion | Level | Implementation |
|-----------|-------|----------------|
| **1.3.1 Info and Relationships** | A | Semantic HTML (`<table>`, `<label>`, proper headings) |
| **1.4.3 Contrast (Minimum)** | AA | Navy/Gold color palette tested for 4.5:1 ratio |
| **2.1.1 Keyboard** | A | All functionality accessible via keyboard |
| **2.4.3 Focus Order** | A | Logical tab order through form fields |
| **2.4.7 Focus Visible** | AA | Custom focus ring styles (gold outline) |
| **3.2.2 On Input** | A | No auto-submit on file selection |
| **3.3.1 Error Identification** | A | Errors clearly marked with icons and color |
| **3.3.2 Labels or Instructions** | A | All inputs have visible labels |
| **4.1.2 Name, Role, Value** | A | Proper ARIA labels and roles |
| **4.1.3 Status Messages** | AA | ARIA live regions for upload status |

### Keyboard Navigation

**Keyboard Shortcuts**:
- `Tab`: Navigate between interactive elements
- `Shift + Tab`: Navigate backwards
- `Enter` or `Space`: Activate buttons, checkboxes, file picker
- `Escape`: Close success dialog

**Focus Order**:
1. District selector (if shown)
2. Download template button
3. File upload zone / trigger button
4. Remove file button (if file selected)
5. Overwrite checkbox
6. Mark as actual checkbox
7. Import button

**Visual Focus Indicators**:
```css
/* TailwindCSS focus ring utility */
.focus-visible {
  @apply outline-none ring-2 ring-gold-500 ring-offset-2;
}
```

### Screen Reader Support

**ARIA Labels**:
```tsx
{/* File upload zone */}
<div
  role="button"
  tabIndex={0}
  aria-label="Upload CSV file. Click to browse or drag and drop"
  aria-describedby="upload-instructions"
>
  {/* Content */}
</div>
<p id="upload-instructions" className="sr-only">
  Select a CSV file under 5MB containing fiscal year data
</p>

{/* Error table */}
<table aria-label="Import validation errors">
  <caption className="sr-only">
    {errors.length} validation errors found in uploaded file
  </caption>
  {/* Rows */}
</table>

{/* Status messages */}
<div 
  role="status" 
  aria-live="polite" 
  aria-atomic="true"
  className="sr-only"
>
  {uploadProgress.isUploading && `Uploading file, ${uploadProgress.progress}% complete`}
  {importResult?.success && `Import successful, ${importResult.rows_imported} rows imported`}
</div>
```

**Screen Reader Only Text**:
```tsx
/* Add to global.css */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}
```

---

## Implementation Steps

### Phase 1: Foundation (Day 1)

**Files to Create**:
1. `frontend/src/types/import.ts` - TypeScript definitions
2. `frontend/src/components/import/` - Component directory

**Steps**:
1. Create type definitions file with all interfaces
2. Set up component directory structure
3. Update `frontend/src/services/api.ts`:
   - Add `importApi` with `uploadFiscalData` and `downloadTemplate`
   - Add FormData handling
   - Add error interceptors
4. Create `frontend/src/hooks/useDataImport.ts` custom hook
5. Test API service layer with Postman/curl to verify backend connectivity

**Validation**:
- TypeScript compiles without errors
- API calls work in browser console
- Hook state transitions correctly

---

### Phase 2: Core Components (Day 2)

**Files to Create**:
1. `frontend/src/components/import/FileUploadZone.tsx`
2. `frontend/src/components/import/DownloadTemplateButton.tsx`
3. `frontend/src/components/import/ImportOptionsPanel.tsx`

**Steps**:
1. **DownloadTemplateButton** (simplest first):
   - Implement download logic
   - Test template download
   - Style button with existing patterns

2. **FileUploadZone**:
   - Create basic file input
   - Add drag-and-drop handlers
   - Implement file validation (type, size)
   - Add visual states (empty, active, selected, error)
   - Test keyboard accessibility

3. **ImportOptionsPanel**:
   - Create checkbox group
   - Wire up to options state
   - Add import button with loading state
   - Add tooltips for clarity

**Validation**:
- File upload triggers correctly
- Drag-and-drop works in all browsers
- Visual states transition smoothly
- Keyboard navigation functional
- Template downloads successfully

---

### Phase 3: Error & Success Handling (Day 3)

**Files to Create**:
1. `frontend/src/components/import/ValidationErrorsTable.tsx`
2. `frontend/src/components/import/ImportSuccessDialog.tsx`

**Steps**:
1. **ValidationErrorsTable**:
   - Create table structure with header
   - Map errors to rows
   - Add sortable columns
   - Implement error summary
   - Style with red color scheme

2. **ImportSuccessDialog**:
   - Implement Radix UI Dialog
   - Create statistics display
   - Add action buttons (close, view projections)
   - Test modal focus trap
   - Add animations

**Validation**:
- Error table displays validation errors correctly
- Success modal shows accurate statistics
- Modal closes properly (Escape, close button)
- Focus returns to correct element after modal close

---

### Phase 4: Page Integration (Day 4)

**Files to Create**:
1. `frontend/src/pages/DataManagement.tsx`

**Files to Modify**:
1. `frontend/src/components/Header.tsx` - Add "Data Management" nav item
2. `frontend/src/App.tsx` - Add routing (if using React Router)

**Steps**:
1. **Create DataManagement Page**:
   - Set up page layout
   - Integrate all sub-components
   - Wire up state management with `useDataImport` hook
   - Add error boundaries
   - Implement district selector

2. **Update Navigation**:
   - Add "Data Management" to Header component
   - Style active state
   - Test navigation flow

3. **Add Routing** (if not already set up):
   - Install `react-router-dom` if needed (already in package.json)
   - Configure routes in App.tsx
   - Add link to dashboard

**Validation**:
- Full end-to-end import flow works
- Navigation functional
- Page layout responsive
- State persists correctly during import

---

### Phase 5: Polish & Testing (Day 5)

**Tasks**:
1. **Responsive Design**:
   - Test on mobile (320px)
   - Test on tablet (768px)
   - Test on desktop (1920px)
   - Adjust breakpoints as needed

2. **Accessibility Audit**:
   - Test with keyboard only
   - Test with screen reader (NVDA/JAWS)
   - Verify ARIA labels
   - Check color contrast ratios

3. **Error Scenarios**:
   - Test large files (>5MB) → Should reject
   - Test wrong file type (.xlsx) → Should reject
   - Test malformed CSV → Should show errors
   - Test network timeout → Should show retry
   - Test server error → Should show friendly message

4. **Performance**:
   - Test with 1000-row CSV (max allowed)
   - Measure upload time
   - Check for memory leaks
   - Optimize re-renders if needed

5. **Browser Compatibility**:
   - Chrome (latest)
   - Firefox (latest)
   - Safari (latest)
   - Edge (latest)

**Documentation**:
- Add JSDoc comments to all components
- Create user guide (how to import data)
- Document known limitations

---

## Dependencies Analysis

### Existing Dependencies (✅ Already Available)

| Package | Version | Usage |
|---------|---------|-------|
| `@radix-ui/react-dialog` | ^1.1.0 | ImportSuccessDialog modal |
| `@radix-ui/react-tooltip` | ^1.1.0 | Help icons on form fields |
| `axios` | ^1.13.4 | HTTP requests to backend API |
| `lucide-react` | ^0.563.0 | Icons (Upload, Download, CheckCircle, AlertCircle) |
| `react` | ^19.2.0 | Component framework |
| `react-dom` | ^19.2.0 | DOM rendering |
| `react-router-dom` | ^7.13.0 | Page routing (if multi-page) |
| `tailwindcss` | ^4.1.18 | Styling |
| `clsx` & `tailwind-merge` | Latest | className utility (`cn`) |

### New Dependencies Required

**NONE** - All features can be built with existing packages.

### Bundle Size Impact

**Estimated Addition**: ~15KB gzipped
- New components: ~10KB
- New types: ~1KB
- API service additions: ~2KB
- Custom hook: ~2KB

**Impact**: Negligible - less than 5% increase to current bundle

---

## Testing Strategy

### Unit Tests

**Test Files to Create**:
1. `frontend/src/components/import/__tests__/FileUploadZone.test.tsx`
2. `frontend/src/components/import/__tests__/ValidationErrorsTable.test.tsx`
3. `frontend/src/hooks/__tests__/useDataImport.test.ts`
4. `frontend/src/services/__tests__/api.import.test.ts`

**Testing Library**: React Testing Library + Vitest (align with project standards)

**Test Cases**:

**FileUploadZone**:
```typescript
describe('FileUploadZone', () => {
  it('accepts CSV files via file input', () => {});
  it('accepts CSV files via drag and drop', () => {});
  it('rejects non-CSV files', () => {});
  it('rejects files over 5MB', () => {});
  it('shows selected file info', () => {});
  it('allows file removal', () => {});
  it('is keyboard accessible', () => {});
});
```

**ValidationErrorsTable**:
```typescript
describe('ValidationErrorsTable', () => {
  it('renders error summary correctly', () => {});
  it('displays all error rows', () => {});
  it('shows row numbers, fields, and error messages', () => {});
  it('limits display to 50 errors max', () => {});
});
```

**useDataImport hook**:
```typescript
describe('useDataImport', () => {
  it('initializes with default state', () => {});
  it('updates state when file selected', () => {});
  it('handles upload success', () => {});
  it('handles upload errors', () => {});
  it('resets state correctly', () => {});
});
```

**importApi service**:
```typescript
describe('importApi', () => {
  it('uploads file with correct FormData', () => {});
  it('includes all import options in request', () => {});
  it('handles 400 validation errors', () => {});
  it('handles 413 file too large errors', () => {});
  it('downloads template as CSV file', () => {});
});
```

---

### Integration Tests

**Test Scenarios**:
1. **Happy Path**: Select file → Configure options → Upload → See success
2. **Validation Errors**: Upload bad CSV → See error table → Fix → Re-upload
3. **Network Error**: Simulate network failure → See error → Retry → Success
4. **File Rejection**: Upload .xlsx file → See rejection message
5. **District Change**: Select new district → State resets

**Tools**: Playwright or Cypress (E2E framework)

---

### Accessibility Testing

**Manual Tests**:
1. Navigate entire flow with keyboard only
2. Test with screen reader (NVDA on Windows, VoiceOver on Mac)
3. Verify focus visible on all interactive elements
4. Test at 200% zoom level
5. Test with color blindness simulator

**Automated Tests**:
- Use `axe-core` via `@axe-core/react` or `jest-axe`
- Run on each component in unit tests
- Check for WCAG violations

**Example**:
```typescript
import { axe, toHaveNoViolations } from 'jest-axe';

expect.extend(toHaveNoViolations);

it('should have no accessibility violations', async () => {
  const { container } = render(<FileUploadZone {...props} />);
  const results = await axe(container);
  expect(results).toHaveNoViolations();
});
```

---

### Performance Testing

**Metrics to Measure**:
1. **Upload Speed**: 1000-row CSV upload time
2. **Render Performance**: Component mount/update time
3. **Memory Usage**: Check for memory leaks during repeated uploads
4. **Bundle Size**: Ensure new code doesn't bloat bundle

**Tools**:
- Chrome DevTools Performance profiler
- React DevTools Profiler
- Lighthouse audit

**Acceptance Criteria**:
- Upload completes in <5 seconds for 1000 rows
- First Contentful Paint <1.5s
- Time to Interactive <3s
- No memory leaks after 10 consecutive uploads

---

## User Experience Flows - Detailed Wireframes

### Desktop View (1440px)

```
┌────────────────────────────────────────────────────────────────────────┐
│ [MGSPE Logo]  Data Management  Scenarios  Reports     [Sample County ▼]│
└────────────────────────────────────────────────────────────────────────┘
┌────────────────────────────────────────────────────────────────────────┐
│                                                                        │
│  Import Fiscal Data                                                    │
│  Upload historical revenue and expense data from CSV files             │
│                                                     [Download Template] │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  ┌────────────────────────────────────────────────────────────┐  │ │
│  │  │                                                            │  │ │
│  │  │              [Upload Icon]                                 │  │ │
│  │  │                                                            │  │ │
│  │  │     Drag and drop your CSV file here                       │  │ │
│  │  │              or click to browse                            │  │ │
│  │  │                                                            │  │ │
│  │  │     Accepted: CSV files up to 5MB                          │  │ │
│  │  │                                                            │  │ │
│  │  └────────────────────────────────────────────────────────────┘  │ │
│  │                                                                   │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  // After file selected:                                              │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  ✓ fiscal_data_2024.csv (125 KB)                        [Remove]│ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  Import Options                                                  │ │
│  │                                                                  │ │
│  │  ☐ Overwrite existing data                                      │ │
│  │     Replace fiscal years that already exist in the database     │ │
│  │                                                                  │ │
│  │  ☑ Mark as historical data                                      │ │
│  │     Flag this data as actual (vs. projected)                    │ │
│  │                                                                  │ │
│  │                            [Import Data] ────────────────────────│ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
```

### Mobile View (375px)

```
┌─────────────────────────────────┐
│ ☰  MGSPE     [Sample County ▼] │
└─────────────────────────────────┘
┌─────────────────────────────────┐
│                                 │
│ Import Fiscal Data              │
│                                 │
│ Upload historical data from CSV │
│                                 │
│ [Download Template]             │
│                                 │
│ ┌─────────────────────────────┐ │
│ │  [📤]                       │ │
│ │                             │ │
│ │  Tap to upload CSV          │ │
│ │  Max 5MB                    │ │
│ └─────────────────────────────┘ │
│                                 │
│ // After file selected:         │
│                                 │
│ ☑ fiscal_data.csv (125 KB)      │
│                          [✕]    │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ Import Options              │ │
│ │                             │ │
│ │ ☐ Overwrite existing        │ │
│ │ ☑ Mark as historical        │ │
│ │                             │ │
│ │ [Import Data] ──────────────│ │
│ └─────────────────────────────┘ │
│                                 │
└─────────────────────────────────┘
```

---

## Future Enhancements (Out of Scope)

**Phase 2 Features** (not included in initial implementation):

1. **Import History Table**
   - View past imports with timestamps
   - Filter by district, date range
   - Rollback capability

2. **Dry-Run Mode**
   - Preview import results before committing
   - Show what would be created/updated
   - Detect potential issues

3. **Batch Import**
   - Upload multiple CSVs at once (ZIP file)
   - Import data for multiple districts
   - Progress tracking per file

4. **Data Mapping Tool**
   - Custom column mapping (if CSV columns don't match template)
   - Save mapping presets
   - Auto-detect column names

5. **Export Functionality**
   - Export existing fiscal data to CSV
   - Bulk export for all districts
   - Include projections in export

6. **Audit Log Viewer**
   - See who imported what data when
   - View before/after values for updates
   - Filter by user, district, date

7. **Scheduled Imports**
   - Automated imports from external sources
   - API integration with state systems
   - Email notifications on completion

---

## Appendix A: API Endpoint Reference

### POST /api/v1/import/fiscal-data

**Request**:
```
Content-Type: multipart/form-data

file: [CSV File]
district_id: "uuid-string"
overwrite_existing: "true" | "false"
mark_as_actual: "true" | "false"
user_id: "user-identifier"
```

**Response (Success)**:
```json
{
  "success": true,
  "rows_processed": 5,
  "rows_imported": 5,
  "rows_skipped": 0,
  "errors": [],
  "message": "Successfully imported 5 fiscal year records",
  "imported_years": [2020, 2021, 2022, 2023, 2024]
}
```

**Response (Validation Errors)**:
```json
{
  "success": false,
  "rows_processed": 5,
  "rows_imported": 2,
  "rows_skipped": 0,
  "errors": [
    {
      "row_number": 3,
      "field": "year",
      "error": "Year must be between 1900 and 2100"
    },
    {
      "row_number": 5,
      "field": "total_revenue",
      "error": "Value must be greater than 0"
    }
  ],
  "message": "Import completed with 2 errors",
  "imported_years": [2020, 2021]
}
```

**Error Responses**:
- `400 Bad Request`: Invalid file format, missing parameters
- `404 Not Found`: District not found
- `413 Payload Too Large`: File exceeds 5MB
- `500 Internal Server Error`: Server error during processing

---

### GET /api/v1/import/template/fiscal-data

**Request**: None (GET request, no body)

**Response**:
```
Content-Type: text/csv
Content-Disposition: attachment; filename=fiscal_data_template.csv

year,population_count,total_revenue,total_expenses,property_tax_revenue,...
2020,48000,30000000,28500000,19500000,...
2021,49200,31200000,29800000,20280000,...
```

**Error Responses**:
- `500 Internal Server Error`: Template generation failed

---

## Appendix B: CSV Template Format

**Column Headers** (required):
- `year` - Fiscal year (integer, 1900-2100)
- `population_count` - Population for the year (integer, > 0)
- `total_revenue` - Total revenue (decimal, > 0, can include $ and commas)
- `total_expenses` - Total expenses (decimal, > 0, can include $ and commas)

**Column Headers** (optional):
- `property_tax_revenue` - Property tax portion (decimal, >= 0)
- `sales_tax_revenue` - Sales tax portion (decimal, >= 0)
- `other_revenue` - Other revenue sources (decimal, >= 0)
- `personnel_expenses` - Personnel costs (decimal, >= 0)
- `operational_expenses` - Operating costs (decimal, >= 0)
- `capital_expenses` - Capital expenditures (decimal, >= 0)

**Validation Rules**:
1. Revenue breakdown (if provided) must sum to `total_revenue` (±$0.01 tolerance)
2. Expense breakdown (if provided) must sum to `total_expenses` (±$0.01 tolerance)
3. Currency values can include `$` and commas (e.g., "$1,234,567.89")
4. All monetary values must be non-negative (except `total_revenue` and `total_expenses` must be positive)
5. Year must be unique per district (unless overwrite mode enabled)
6. Maximum 1000 rows per file
7. File must be valid CSV with UTF-8 encoding

**Example CSV**:
```csv
year,population_count,total_revenue,total_expenses,property_tax_revenue,sales_tax_revenue,other_revenue,personnel_expenses,operational_expenses,capital_expenses
2020,48000,30000000,28500000,19500000,7500000,3000000,15000000,10000000,3500000
2021,49200,31200000,29800000,20280000,7800000,3120000,15600000,10500000,3700000
2022,50500,32500000,31200000,21125000,8125000,3250000,16224000,10950000,4026000
```

---

## Appendix C: Styling Reference

### Color Palette

```typescript
// Navy (Primary)
navy-50:  #F0F4F8
navy-100: #D9E2EC
navy-200: #BCCCDC
navy-300: #9FB3C8
navy-400: #829AB1
navy-500: #627D98
navy-600: #486581
navy-700: #334E68
navy-800: #243B53
navy-900: #102A43

// Gold (Accent)
gold-50:  #FFFBEA
gold-100: #FFF3C4
gold-200: #FCE588
gold-300: #FADB5F
gold-400: #F7C948
gold-500: #F0B429  // Primary gold
gold-600: #DE911D
gold-700: #CB6E17
gold-800: #B44D12
gold-900: #8D2B0B

// Semantic Colors
green-500: #10B981  // Success
green-600: #059669
red-500: #EF4444    // Error
red-600: #DC2626
amber-500: #F59E0B  // Warning
amber-600: #D97706
```

### Typography

```css
/* Headings */
h1: text-3xl font-bold text-navy-900 (30px)
h2: text-2xl font-bold text-navy-900 (24px)
h3: text-xl font-bold text-navy-900 (20px)
h4: text-lg font-semibold text-navy-800 (18px)

/* Body */
body: text-base text-navy-700 (16px)
small: text-sm text-navy-600 (14px)
tiny: text-xs text-navy-500 (12px)

/* Code/Monospace */
code: font-mono text-sm (Courier or similar)
```

### Spacing Scale

```
0.5 → 2px
1   → 4px
2   → 8px
3   → 12px
4   → 16px
5   → 20px
6   → 24px
8   → 32px
10  → 40px
12  → 48px
16  → 64px
20  → 80px
```

### Component Patterns

**Buttons**:
```tsx
// Primary Button
className="px-4 py-2.5 bg-gold-500 text-navy-900 rounded-lg hover:bg-gold-600 font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-gold-500 focus:ring-offset-2"

// Secondary Button
className="px-4 py-2.5 bg-navy-100 text-navy-700 rounded-lg hover:bg-navy-200 font-medium transition-colors"

// Danger Button
className="px-4 py-2.5 bg-red-500 text-white rounded-lg hover:bg-red-600 font-medium transition-colors"
```

**Cards**:
```tsx
className="bg-white rounded-xl shadow-card border border-gray-100 p-6"
```

**Input Fields**:
```tsx
className="w-full px-4 py-2.5 border border-navy-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-gold-500 focus:border-transparent"
```

---

## Summary & Next Steps

This specification provides a complete blueprint for implementing the Frontend Data Import UI feature. The design is:

✅ **User-Centric**: Intuitive flow with clear feedback at each step  
✅ **Accessible**: WCAG 2.2 AA compliant, keyboard navigable, screen reader friendly  
✅ **Consistent**: Follows existing design patterns and component structure  
✅ **Robust**: Comprehensive error handling and validation  
✅ **Scalable**: Modular components ready for future enhancements  
✅ **Well-Documented**: Detailed specifications for each component and flow  

### Implementation Checklist

- [ ] Phase 1: Foundation (Types, API service, custom hook)
- [ ] Phase 2: Core components (Upload zone, options panel, template button)
- [ ] Phase 3: Error & success handling (Error table, success dialog)
- [ ] Phase 4: Page integration (Data management page, navigation)
- [ ] Phase 5: Polish & testing (Responsive, accessibility, performance)

### Key Files Created

```
frontend/
├── src/
│   ├── pages/
│   │   └── DataManagement.tsx          [NEW]
│   ├── components/
│   │   ├── Header.tsx                  [MODIFIED - add nav item]
│   │   └── import/                     [NEW DIRECTORY]
│   │       ├── FileUploadZone.tsx
│   │       ├── ImportOptionsPanel.tsx
│   │       ├── ValidationErrorsTable.tsx
│   │       ├── ImportSuccessDialog.tsx
│   │       └── DownloadTemplateButton.tsx
│   ├── hooks/
│   │   └── useDataImport.ts            [NEW]
│   ├── services/
│   │   └── api.ts                      [MODIFIED - add importApi]
│   └── types/
│       └── import.ts                   [NEW]
```

### Success Metrics

**User Metrics**:
- Time to import 50 rows of data: <2 minutes (vs 30+ minutes manual entry)
- Error resolution time: <5 minutes (clear error messages)
- Task completion rate: >95% (intuitive UI)

**Technical Metrics**:
- Page load time: <1.5s
- Upload time (1000 rows): <5s
- Accessibility score: 100 (Lighthouse)
- Zero critical bugs in first month

---

**End of Specification Document**

*For questions or clarifications, refer to backend API documentation at: `.github/docs/SubAgent docs/data_import_status.md`*
