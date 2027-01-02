import axios from 'axios';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 25000,
});

// Attach Bearer token automatically when present
api.interceptors.request.use((config) => {
  try {
    const token = sessionStorage.getItem('gramsetu_token');
    if (token && !config.headers.Authorization) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  } catch {
    // Ignore storage access errors
  }
  return config;
});

// Clear stale auth on 401 for non-auth endpoints
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const url = error.config?.url || '';
    const isAuthAttempt =
      url.includes('/auth/login') || url.includes('/auth/register');

    if (status === 401 && !isAuthAttempt) {
      try {
        sessionStorage.removeItem('gramsetu_token');
        sessionStorage.removeItem('gramsetu_user');
      } catch {
        // Ignore storage errors
      }
      window.dispatchEvent(new Event('gramsetuAuthExpired'));
    }
    return Promise.reject(error);
  }
);

// -----------------------------------------
// Authentication
// -----------------------------------------
export const registerUser = async (userData) => {
  const response = await api.post('/auth/register', userData);
  return response.data;
};

export const loginUser = async (credentials) => {
  const response = await api.post('/auth/login', credentials);
  return response.data;
};

export const getCurrentUser = async (token) => {
  const headers = token ? { Authorization: `Bearer ${token}` } : {};
  const response = await api.get('/auth/me', { headers });
  return response.data;
};

// -----------------------------------------
// Citizen Profile
// -----------------------------------------
export const getCitizenProfile = async () => {
  const response = await api.get('/citizen-profile/');
  return response.data;
};

export const createCitizenProfile = async (profileData) => {
  const response = await api.post('/citizen-profile/', profileData);
  return response.data;
};

export const updateCitizenProfile = async (profileData) => {
  const response = await api.patch('/citizen-profile/', profileData);
  return response.data;
};

// -----------------------------------------
// Schemes & Benefit Network
// -----------------------------------------
export const getSchemes = async (params = {}) => {
  const response = await api.get('/schemes/', { params });
  return response.data;
};

export const getSchemeDetails = async (schemeId) => {
  const response = await api.get(`/schemes/${schemeId}/details`);
  return response.data;
};

export const getBenefitNetwork = async (includeUnverified = true) => {
  const response = await api.get('/schemes/network', {
    params: { include_unverified: includeUnverified },
  });
  return response.data;
};

// -----------------------------------------
// Eligibility & Recommendations
// -----------------------------------------
export const checkEligibility = async (payload) => {
  const response = await api.post('/eligibility/check', payload);
  return response.data;
};

export const getRecommendations = async () => {
  const response = await api.get('/recommendations/');
  return response.data;
};

export const refreshRecommendations = async (payload = {}) => {
  const response = await api.post('/recommendations/refresh', payload);
  return response.data;
};

// -----------------------------------------
// Benefit Journey
// -----------------------------------------
export const getJourneys = async () => {
  const response = await api.get('/journeys/');
  return response.data;
};

export const createJourney = async (schemeId) => {
  const response = await api.post('/journeys/', { scheme_id: schemeId });
  return response.data;
};

export const updateJourneyTask = async (journeyId, taskId, taskStatus, notes) => {
  const response = await api.patch(`/journeys/${journeyId}/tasks/${taskId}`, {
    task_status: taskStatus,
    completion_notes: notes,
  });
  return response.data;
};

export const resetJourneyApi = async (journeyId) => {
  const response = await api.post(`/journeys/${journeyId}/reset`);
  return response.data;
};

// -----------------------------------------
// Documents & Document Intelligence
// -----------------------------------------
export const getDocuments = async () => {
  const response = await api.get('/documents/');
  return response.data;
};

export const uploadDocument = async (file, documentType = 'auto', indexForAssistant = true) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('document_type', documentType);
  formData.append('index_for_assistant', String(indexForAssistant));

  const headers = {};
  try {
    const token = sessionStorage.getItem('gramsetu_token');
    if (token) headers.Authorization = `Bearer ${token}`;
  } catch {
    // Ignore storage access errors
  }

  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), 60000);
  try {
    const res = await fetch(`${API_BASE_URL}/documents/upload`, {
      method: 'POST',
      headers,
      body: formData,
      signal: controller.signal,
    });
    const payload = await res.json().catch(() => ({}));
    if (res.status === 401) {
      try {
        sessionStorage.removeItem('gramsetu_token');
        sessionStorage.removeItem('gramsetu_user');
      } catch {
        // Ignore storage errors
      }
      window.dispatchEvent(new Event('gramsetuAuthExpired'));
    }
    if (!res.ok) {
      const err = new Error(
        typeof payload?.detail === 'string'
          ? payload.detail
          : `Upload failed (HTTP ${res.status})`
      );
      err.response = { status: res.status, data: payload };
      throw err;
    }
    return payload;
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('Upload timed out. Please try a smaller file or wait for the server to wake up.');
    }
    throw err;
  } finally {
    window.clearTimeout(timeoutId);
  }
};

export const deleteDocument = async (documentId) => {
  const response = await api.delete(`/documents/${documentId}`);
  return response.data;
};

export const getDocumentReadiness = async (schemeId) => {
  const response = await api.get(`/documents/readiness/${schemeId}`);
  return response.data;
};

// -----------------------------------------
// Applications & Saved Benefits
// -----------------------------------------
export const getApplications = async () => {
  const response = await api.get('/applications/');
  return response.data;
};

export const createApplication = async (payload) => {
  const response = await api.post('/applications/', payload);
  return response.data;
};

export const updateApplication = async (applicationId, payload) => {
  const response = await api.patch(`/applications/${applicationId}`, payload);
  return response.data;
};

export const deleteApplication = async (applicationId) => {
  const response = await api.delete(`/applications/${applicationId}`);
  return response.data;
};

export const getSavedBenefits = async () => {
  const response = await api.get('/saved-benefits/');
  return response.data;
};

export const saveBenefit = async (schemeId) => {
  const response = await api.post('/saved-benefits/', { scheme_id: schemeId });
  return response.data;
};

export const removeSavedBenefit = async (schemeId) => {
  const response = await api.delete(`/saved-benefits/${schemeId}`);
  return response.data;
};

// -----------------------------------------
// Nearby Centres
// -----------------------------------------
export const getCentres = async (params = {}) => {
  const response = await api.get('/centres/', { params });
  return response.data;
};

// -----------------------------------------
// AI Assistant & Voice
// -----------------------------------------
export const sendAssistantMessage = async (payload) => {
  const response = await api.post('/assistant/chat', payload);
  return response.data;
};

export const getAssistantConversations = async () => {
  const response = await api.get('/assistant/conversations');
  return response.data;
};

export const getConversationMessages = async (conversationId) => {
  const response = await api.get(`/assistant/conversations/${conversationId}`);
  return response.data;
};

export const getVoiceStatus = async () => {
  const response = await api.get('/voice/status');
  return response.data;
};

export const synthesizeSpeech = async (text, language = 'en') => {
  const response = await api.post(
    '/voice/tts',
    { text, language },
    { responseType: 'blob' }
  );
  return response.data;
};

// -----------------------------------------
// Integrated Innovations (reusing existing routers)
// -----------------------------------------
export const findAlternativePaths = async (payload) => {
  const response = await api.post('/eligibility/alternatives', payload);
  return response.data;
};

export const analyzeFamilyBenefits = async (payload) => {
  const response = await api.post('/schemes/family-benefits', payload);
  return response.data;
};

export const discoverEmergencyBenefits = async (payload) => {
  const response = await api.post('/schemes/emergency-discovery', payload);
  return response.data;
};

export const analyzeRejection = async (payload) => {
  const response = await api.post('/documents/analyze-rejection', payload);
  return response.data;
};

export const checkSchemeScam = async (payload) => {
  const response = await api.post('/assistant/scam-check', payload);
  return response.data;
};

export default api;
