import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.status, error.response?.data);
    return Promise.reject(error);
  }
);

export const transcribeAPI = {
  // Health check
  healthCheck: async () => {
    const response = await api.get('/health');
    return response.data;
  },

  // Get system status
  getStatus: async () => {
    const response = await api.get('/status');
    return response.data;
  },

  // Initialize transcription system
  initialize: async () => {
    const response = await api.post('/initialize');
    return response.data;
  },

  // Upload file
  uploadFile: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Start transcription
  transcribe: async (params) => {
    const response = await api.post('/transcribe', params);
    return response.data;
  },

  // Get progress updates
  getProgress: async () => {
    const response = await api.get('/progress');
    return response.data;
  },

  // Translate text
  translateText: async (params) => {
    const response = await api.post('/translate', params);
    return response.data;
  },

  // Download result
  downloadResult: async (format, result) => {
    const response = await api.post(`/download/${format}`, { result }, {
      responseType: 'blob',
    });
    return response;
  },

  // Cleanup files
  cleanup: async (params) => {
    const response = await api.post('/cleanup', params);
    return response.data;
  },
};

export default api; 