import { useReducer, useCallback } from 'react';
import { importApi } from '../services/api';
import type {
  ImportState,
  ImportOptions,
  FiscalDataImportResponse,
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

/**
 * Custom hook to manage data import state and operations
 */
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
          payload: result.message || 'Import failed',
        });
      }
    } catch (error) {
      let errorMessage = 'Import failed';
      
      if (error instanceof Error) {
        errorMessage = error.message;
      }
      
      dispatch({
        type: 'UPLOAD_ERROR',
        payload: errorMessage,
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
