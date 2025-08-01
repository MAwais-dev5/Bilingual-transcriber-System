import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

// Create axios instance with extended timeout for model loading
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes for large model loading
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

// Response interceptor with better error handling
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.status, error.response?.data);
    
    // Handle specific timeout errors
    if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
      console.error('Request timed out - this may be due to large model loading');
      return Promise.reject({
        ...error,
        message: 'Request timed out. Large models may take several minutes to load. Please try again.',
        isTimeout: true
      });
    }
    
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

  // Initialize transcription system with extended timeout
  initialize: async () => {
    const response = await api.post('/initialize', {}, {
      timeout: 600000, // 10 minutes for initialization
    });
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
      timeout: 300000, // 5 minutes for large file uploads
    });
    return response.data;
  },

  // Start transcription with extended timeout
  transcribe: async (params) => {
    const response = await api.post('/transcribe', params, {
      timeout: 600000, // 10 minutes for transcription with large models
    });
    return response.data;
  },

  // Get progress updates
  getProgress: async () => {
    const response = await api.get('/progress');
    return response.data;
  },

  // Translate text
  translateText: async (params) => {
    const response = await api.post('/translate', params, {
      timeout: 300000, // 5 minutes for translation
    });
    return response.data;
  },

  // Download result
  downloadResult: async (format, result) => {
    const response = await api.post(`/download/${format}`, { result }, {
      responseType: 'blob',
      timeout: 120000, // 2 minutes for downloads
    });
    return response;
  },

  // Cleanup files
  cleanup: async (params) => {
    const response = await api.post('/cleanup', params);
    return response.data;
  },

  // Session management
  clearSession: async (params) => {
    const response = await api.post('/session/clear', params);
    return response.data;
  },

  // Get session status
  getSessionStatus: async () => {
    const response = await api.get('/session/status');
    return response.data;
  },

  // Save session to server storage
  saveSession: async (sessionData) => {
    const response = await api.post('/sessions/save', { session: sessionData });
    return response.data;
  },

  // Get all saved sessions
  getSessions: async () => {
    const response = await api.get('/sessions/list');
    return response.data;
  },

  // Get specific session
  getSession: async (sessionId) => {
    const response = await api.get(`/sessions/${sessionId}`);
    return response.data;
  },

  // Delete specific session
  deleteSession: async (sessionId) => {
    const response = await api.delete(`/sessions/${sessionId}`);
    return response.data;
  },

  // Cleanup old sessions
  cleanupSessions: async (maxSessions = 50) => {
    const response = await api.post('/sessions/cleanup', { max_sessions: maxSessions });
    return response.data;
  },
};

export default api; 