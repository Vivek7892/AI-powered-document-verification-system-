import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const documentAPI = {
  uploadDocument: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/upload-document', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  extractOCR: async (documentId) => {
    const response = await api.post(`/api/ocr/extract/${documentId}`);
    return response.data;
  },

  detectForgery: async (documentId) => {
    const response = await api.post(`/api/forgery/detect/${documentId}`);
    return response.data;
  },

  predictFraud: async (documentId) => {
    const response = await api.post(`/api/fraud/predict/${documentId}`);
    return response.data;
  },

  getDocument: async (documentId) => {
    const response = await api.get(`/api/documents/${documentId}`);
    return response.data;
  },

  getOCRResult: async (documentId) => {
    const response = await api.get(`/api/ocr/result/${documentId}`);
    return response.data;
  },

  getForgeryResult: async (documentId) => {
    const response = await api.get(`/api/forgery/result/${documentId}`);
    return response.data;
  },

  getFraudResult: async (documentId) => {
    const response = await api.get(`/api/fraud/result/${documentId}`);
    return response.data;
  },
};

export default api;
