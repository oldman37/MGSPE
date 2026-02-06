import { useState, useEffect } from 'react';
import { Database, AlertCircle } from 'lucide-react';
import { districtApi } from '../services/api';
import { useDataImport } from '../hooks/useDataImport';
import { FileUploadZone } from '../components/DataImport/FileUploadZone';
import { ImportOptionsPanel } from '../components/DataImport/ImportOptionsPanel';
import { ValidationErrorsTable } from '../components/DataImport/ValidationErrorsTable';
import { ImportSuccessDialog } from '../components/DataImport/ImportSuccessDialog';
import { DownloadTemplateButton } from '../components/DataImport/DownloadTemplateButton';
import type { District } from '../types';

/**
 * Data Management Page
 * Main page for importing fiscal data via CSV upload
 */
export function DataManagementPageDebug() {
  console.log('[DataManagementPage] Component rendering...');
  
  const [districts, setDistricts] = useState<District[]>([]);
  const [selectedDistrict, setSelectedDistrict] = useState<District | null>(null);
  const [isLoadingDistricts, setIsLoadingDistricts] = useState(true);
  const [districtError, setDistrictError] = useState<string | null>(null);
  
  console.log('[DataManagementPage] State:', { districts, selectedDistrict, isLoadingDistricts, districtError });
  
  let state, selectFile, updateOptions, uploadData, reset;
  
  try {
    const importHook = useDataImport(selectedDistrict?.id || '');
    state = importHook.state;
    selectFile = importHook.selectFile;
    updateOptions = importHook.updateOptions;
    uploadData = importHook.uploadData;
    reset = importHook.reset;
    console.log('[DataManagementPage] useDataImport hook successful');
  } catch (error) {
    console.error('[DataManagementPage] useDataImport hook error:', error);
    return <div style={{ padding: '20px', color: 'red' }}>Error in useDataImport: {String(error)}</div>;
  }
  
  // Fetch districts on mount
  useEffect(() => {
    console.log('[DataManagementPage] useEffect running...');
    const fetchDistricts = async () => {
      try {
        console.log('[DataManagementPage] Fetching districts...');
        const data = await districtApi.getAll();
        console.log('[DataManagementPage] Fetched districts:', data);
        setDistricts(data);
        
        // Auto-select first district if only one exists
        if (data.length === 1) {
          setSelectedDistrict(data[0]);
        }
        
        setDistrictError(null);
      } catch (error) {
        console.error('[DataManagementPage] Failed to load districts:', error);
        setDistrictError('Failed to load districts. Please refresh the page.');
      } finally {
        setIsLoadingDistricts(false);
      }
    };
    
    fetchDistricts();
  }, []);
  
  const handleImport = async () => {
    if (!selectedDistrict) {
      alert('Please select a district first');
      return;
    }
    
    await uploadData();
  };
  
  const handleCloseSuccessDialog = () => {
    reset();
  };
  
  const handleDismissErrors = () => {
    reset();
  };

  console.log('[DataManagementPage] About to render JSX...');

  try {
    return (
      <div className="min-h-screen bg-gradient-to-br from-navy-50 via-white to-gold-50">
        {/* Header */}
        <header className="bg-navy-900 shadow-lg sticky top-0 z-40">
          <div className="max-w-7xl mx-auto px-4 sm:px-6">
            <div className="flex items-center justify-between h-16">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-gold-500 rounded-lg flex items-center justify-center">
                  <Database className="w-5 h-5 text-navy-900" aria-hidden="true" />
                </div>
                <div>
                  <span className="text-xl font-bold text-white">Data Management</span>
                  <p className="text-xs text-navy-400 hidden sm:block">Import Fiscal Data</p>
                </div>
              </div>
              <a
                href="/"
                className="px-4 py-2 text-sm font-medium text-navy-300 hover:text-white hover:bg-navy-800 rounded-lg transition-colors"
              >
                ← Back to Dashboard
              </a>
            </div>
          </div>
        </header>
        
        {/* Main Content */}
        <main className="max-w-5xl mx-auto px-4 sm:px-6 py-8">
          {/* Page Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-navy-900 mb-2">
              Import Fiscal Data
            </h1>
            <p className="text-navy-600 mb-4">
              Upload historical fiscal data from a CSV file. Download the template below to ensure correct formatting.
            </p>
            <DownloadTemplateButton variant="primary" size="md" />
          </div>
          
          {/* District Selector */}
          {isLoadingDistricts ? (
            <div className="bg-white rounded-xl border border-navy-200 p-6 mb-6">
              <div className="animate-pulse">
                <div className="h-4 bg-navy-200 rounded w-1/4 mb-2"></div>
                <div className="h-10 bg-navy-100 rounded"></div>
              </div>
            </div>
          ) : districtError ? (
            <div className="bg-red-50 border border-red-200 rounded-xl p-6 mb-6">
              <div className="flex items-center gap-3">
                <AlertCircle className="w-5 h-5 text-red-600" />
                <p className="text-red-900">{districtError}</p>
              </div>
            </div>
          ) : districts.length > 1 ? (
            <div className="bg-white rounded-xl border border-navy-200 p-6 mb-6">
              <label htmlFor="district-select" className="block text-sm font-medium text-navy-700 mb-2">
                Select District
              </label>
              <select
                id="district-select"
                value={selectedDistrict?.id || ''}
                onChange={(e) => {
                  const district = districts.find((d) => d.id === e.target.value);
                  setSelectedDistrict(district || null);
                  reset(); // Reset import state when changing districts
                }}
                className="w-full px-4 py-2.5 bg-white border border-navy-300 rounded-lg focus:ring-2 focus:ring-gold-500 focus:border-gold-500 transition-colors"
              >
                <option value="">-- Select a district --</option>
                {districts.map((district) => (
                  <option key={district.id} value={district.id}>
                    {district.name} ({district.state})
                  </option>
                ))}
              </select>
            </div>
          ) : null}
          
          {/* File Upload Section */}
          {selectedDistrict && (
            <div className="space-y-6">
              <div className="bg-white rounded-xl border border-navy-200 p-6">
                <h2 className="text-xl font-bold text-navy-900 mb-4">
                  Upload File
                </h2>
                <FileUploadZone
                  onFileSelect={selectFile}
                  selectedFile={state.selectedFile}
                  isUploading={state.uploadProgress.isUploading}
                />
              </div>
              
              {/* Import Options (shown after file selected) */}
              {state.selectedFile && !state.importResult && (
                <ImportOptionsPanel
                  options={state.options}
                  onOptionsChange={updateOptions}
                  onImport={handleImport}
                  isUploading={state.uploadProgress.isUploading}
                />
              )}
              
              {/* Validation Errors */}
              {state.importResult && !state.importResult.success && state.importResult.errors.length > 0 && (
                <ValidationErrorsTable
                  errors={state.importResult.errors}
                  totalRows={state.importResult.rows_processed}
                  onDismiss={handleDismissErrors}
                />
              )}
              
              {/* Generic Error Message */}
              {state.error && (
                <div className="bg-red-50 border border-red-200 rounded-xl p-6">
                  <div className="flex items-center gap-3">
                    <AlertCircle className="w-5 h-5 text-red-600" aria-hidden="true" />
                    <div>
                      <h3 className="font-bold text-red-900">Import Error</h3>
                      <p className="text-sm text-red-700">{state.error}</p>
                    </div>
                  </div>
                  <button
                    onClick={() => reset()}
                    className="mt-4 px-4 py-2 bg-red-100 hover:bg-red-200 text-red-700 rounded-lg transition-colors"
                  >
                    Dismiss
                  </button>
                </div>
              )}
            </div>
          )}
          
          {/* No District Selected Message */}
          {!selectedDistrict && !isLoadingDistricts && !districtError && (
            <div className="bg-navy-50 border border-navy-200 rounded-xl p-8 text-center">
              <Database className="w-12 h-12 text-navy-400 mx-auto mb-3" aria-hidden="true" />
              <p className="text-navy-600">
                {districts.length > 0
                  ? 'Select a district above to begin importing data'
                  : 'No districts available. Please add a district first.'}
              </p>
            </div>
          )}
        </main>
        
        {/* Success Dialog */}
        {state.importResult?.success && (
          <ImportSuccessDialog
            isOpen={true}
            onClose={handleCloseSuccessDialog}
            result={state.importResult}
            districtName={selectedDistrict?.name}
          />
        )}
      </div>
    );
  } catch (error) {
    console.error('[DataManagementPage] Error rendering JSX:', error);
    return <div style={{ padding: '20px', color: 'red' }}>Render error: {String(error)}</div>;
  }
}
