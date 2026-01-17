// API service for CandleVision backend communication
import axios, { AxiosResponse } from 'axios';
import {
  User,
  LoginCredentials,
  RegisterData,
  AuthToken,
  MarketDataRequest,
  MarketDataResponse,
  PatternAnalysisRequest,
  AnalysisResult,
  IndicatorRequest,
  TechnicalIndicators,
  BacktestRequest,
  BacktestResponse,
  SymbolInfo
} from '../types';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 10000,
});

// Add auth token to requests if available
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle response errors
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response) {
      // Handle specific HTTP errors
      const status = error.response.status;
      if (status === 500) {
        alert('Server error. Please try again later.');
      } else if (status === 404) {
        alert('Requested resource not found.');
      } else if (status === 401) {
        alert('Unauthorized. Please log in again.');
      }
    } else if (error.request) {
      // Handle network errors
      alert('Network error. Please check your connection.');
    } else {
      // Handle other errors
      alert('An unexpected error occurred.');
    }

    // Retry mechanism for transient errors
    if (!originalRequest._retry && error.code === 'ECONNABORTED') {
      originalRequest._retry = true;
      return apiClient(originalRequest);
    }

    return Promise.reject(error);
  }
);

// Authentication API
export const authAPI = {
  register: async (data: RegisterData): Promise<User> => {
    const response: AxiosResponse<User> = await apiClient.post('/auth/register', data);
    return response.data;
  },

  login: async (credentials: LoginCredentials): Promise<AuthToken> => {
    const response: AxiosResponse<AuthToken> = await apiClient.post('/auth/login', credentials);
    localStorage.setItem('auth_token', response.data.access_token);
    return response.data;
  },

  logout: () => {
    localStorage.removeItem('auth_token');
  },

  getCurrentUser: async (): Promise<User> => {
    const response: AxiosResponse<User> = await apiClient.get('/auth/me');
    return response.data;
  },
};

// Market Data API
export const marketDataAPI = {
  fetchMarketData: async (request: MarketDataRequest): Promise<MarketDataResponse> => {
    const response: AxiosResponse<MarketDataResponse> = await apiClient.post('/market-data/fetch', request);
    return response.data;
  },

  searchSymbols: async (query: string, limit: number = 10): Promise<SymbolInfo[]> => {
    const response = await apiClient.get(`/market-data/search/${query}?limit=${limit}`);
    return response.data.symbols;
  },

  getSymbolInfo: async (symbol: string): Promise<SymbolInfo> => {
    const response = await apiClient.get(`/market-data/info/${symbol}`);
    return response.data;
  },

  getMarketDataHistory: async (skip: number = 0, limit: number = 100) => {
    const response = await apiClient.get(`/user/market-data-history?skip=${skip}&limit=${limit}`);
    return response.data;
  },
};

// Analysis API
export const analysisAPI = {
  analyzePatterns: async (request: PatternAnalysisRequest): Promise<AnalysisResult> => {
    const response: AxiosResponse<AnalysisResult> = await apiClient.post('/analysis/patterns', request);
    return response.data;
  },

  calculateIndicators: async (request: IndicatorRequest): Promise<TechnicalIndicators> => {
    const response: AxiosResponse<TechnicalIndicators> = await apiClient.post('/analysis/indicators', request);
    return response.data;
  },

  getAnalysisHistory: async (skip: number = 0, limit: number = 100) => {
    const response = await apiClient.get(`/user/analysis-history?skip=${skip}&limit=${limit}`);
    return response.data;
  },
};

// Backtesting API
export const backtestAPI = {
  runBacktest: async (request: BacktestRequest): Promise<BacktestResponse> => {
    const response: AxiosResponse<BacktestResponse> = await apiClient.post('/backtest/run', request);
    return response.data;
  },

  getBacktestHistory: async (skip: number = 0, limit: number = 100) => {
    const response = await apiClient.get(`/backtest/history?skip=${skip}&limit=${limit}`);
    return response.data;
  },
};

// Admin API
export const adminAPI = {
  getAllUsers: async (skip: number = 0, limit: number = 100) => {
    const response = await apiClient.get(`/admin/users?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  getSystemStats: async () => {
    const response = await apiClient.get('/admin/system-stats');
    return response.data;
  },
};

// Health check
export const healthAPI = {
  check: async () => {
    const response = await apiClient.get('/health');
    return response.data;
  },
};

export default apiClient;

/// <reference types="vite/client" />