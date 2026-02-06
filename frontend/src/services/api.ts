import axios from 'axios';
import type {
  District,
  ProjectionResult,
  ProjectionAssumptions,
  Scenario,
  CapitalTrigger,
} from '../types';
import type {
  FiscalDataImportResponse,
  ImportOptions,
} from '../types/import';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// District endpoints
export const districtApi = {
  getAll: async (): Promise<District[]> => {
    const response = await api.get('/districts');
    return response.data;
  },

  getById: async (id: string): Promise<District> => {
    const response = await api.get(`/districts/${id}`);
    return response.data;
  },
};

// Projection endpoints
export const projectionApi = {
  runProjection: async (
    districtId: string,
    assumptions: ProjectionAssumptions
  ): Promise<ProjectionResult> => {
    const response = await api.post('/project', {
      district_id: districtId,
      start_year: new Date().getFullYear(),
      years_to_project: assumptions.years_to_project,
      assumptions: {
        population_growth: assumptions.population_growth,
        inflation_rate: assumptions.inflation_rate,
        revenue_growth: assumptions.revenue_growth,
      },
    });
    return response.data;
  },
};

// Scenario endpoints
export const scenarioApi = {
  getAll: async (): Promise<Scenario[]> => {
    const response = await api.get('/scenarios');
    return response.data;
  },

  getById: async (id: string): Promise<Scenario> => {
    const response = await api.get(`/scenarios/${id}`);
    return response.data;
  },

  create: async (scenario: Omit<Scenario, 'id' | 'created_at' | 'updated_at'>): Promise<Scenario> => {
    const response = await api.post('/scenarios', scenario);
    return response.data;
  },

  update: async (id: string, scenario: Partial<Scenario>): Promise<Scenario> => {
    const response = await api.put(`/scenarios/${id}`, scenario);
    return response.data;
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/scenarios/${id}`);
  },
};

// Capital triggers endpoints
export const triggerApi = {
  getByDistrict: async (districtId: string): Promise<CapitalTrigger[]> => {
    const response = await api.get(`/districts/${districtId}/triggers`);
    return response.data;
  },
};

// Import endpoints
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
      '/import/fiscal-data',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    
    return response.data;
  },
  
  /**
   * Download CSV template
   */
  downloadTemplate: async (): Promise<void> => {
    const response = await api.get('/import/template/fiscal-data', {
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

export default api;
