import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
});

export const dashboardAPI = {
  getKPI: () => api.get('/api/kpi'),
  getCharts: () => api.get('/api/charts'),
  getChart: (chartId) => api.get(`/api/charts/${chartId}`),
  getEmployees: () => api.get('/api/employees'),
  chat: (message, conversationHistory) => 
    api.post('/api/chat', { message, conversation_history: conversationHistory }),
};

export default api;