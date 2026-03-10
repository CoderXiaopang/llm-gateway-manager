import axios from 'axios';

const client = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
client.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
client.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    const message = error.response?.data?.message || error.message || 'Request failed';
    return Promise.reject(new Error(message));
  }
);

export default client;

// API Types
export interface Model {
  id: string;
  name: string;
  provider: string;
  api_key: string;
  base_url?: string;
  enabled: boolean;
  created_at: string;
}

export interface LogEntry {
  id: string;
  timestamp: string;
  model: string;
  endpoint: string;
  status: number;
  latency: number;
  input_tokens: number;
  output_tokens: number;
  error?: string;
}

export interface Stats {
  today_requests: number;
  total_tokens: number;
  avg_latency: number;
  error_rate: number;
}

// API Functions
export const modelsAPI = {
  list: () => client.get<Model[]>('/models'),
  create: (data: Partial<Model>) => client.post<Model>('/models', data),
  update: (id: string, data: Partial<Model>) => client.put<Model>(`/models/${id}`, data),
  delete: (id: string) => client.delete(`/models/${id}`),
  test: (id: string) => client.post(`/models/${id}/test`),
};

export const logsAPI = {
  list: (params?: { start?: string; end?: string; model?: string; page?: number; limit?: number }) =>
    client.get<{ logs: LogEntry[]; total: number }>('/logs', { params }),
  stats: () => client.get<Stats>('/logs/stats'),
};

export const settingsAPI = {
  getStatus: () => client.get<{ status: string; version: string }>('/status'),
  importPresets: () => client.post('/settings/import-presets'),
  reset: () => client.post('/settings/reset'),
};
