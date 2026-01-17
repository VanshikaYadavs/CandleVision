// Type definitions for CandleVision application

import React from 'react';

export interface User {
  id: number;
  email: string;
  role: 'Trader' | 'Admin';
  registration_date: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  role?: 'Trader' | 'Admin';
}

export interface AuthToken {
  access_token: string;
  token_type: string;
}

export interface MarketDataPoint {
  datetime: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface MarketDataResponse {
  symbol: string;
  timeframe: string;
  data: MarketDataPoint[];
  request_id: number;
}

export interface MarketDataRequest {
  symbol: string;
  timeframe: string;
  period?: string;
}

export interface DetectedPattern {
  pattern_type: string;
  confidence: number;
  start_index: number;
  end_index: number;
  bounding_box?: {
    x_min: number;
    x_max: number;
    y_min: number;
    y_max: number;
  };
}

export interface AnalysisResult {
  id: number;
  detected_patterns: DetectedPattern[];
  confidence_scores: Record<string, number>;
  created_at: string;
}

export interface PatternAnalysisRequest {
  market_data_id?: number;
  use_cnn: boolean;
  use_lstm: boolean;
  confidence_threshold: number;
  symbol: string; // Added
  timeframe: string; // Added
}

export interface TechnicalIndicators {
  rsi_value?: number;
  macd_value?: number;
  macd_signal?: number;
  macd_histogram?: number;
  other_indicators: Record<string, number>;
}

export interface IndicatorRequest {
  market_data_id?: number;
  indicators: string[];
  rsi_period?: number;
  macd_fast?: number;
  macd_slow?: number;
  macd_signal?: number;
  symbol: string; // Added
  timeframe: string; // Added
}

export interface BacktestMetrics {
  total_return: number;
  win_rate: number;
  profit_factor: number;
  max_drawdown: number;
  sharpe_ratio: number;
  num_trades: number;
  avg_trade_duration: number;
  equity_curve: { date: string; value: number }[]; // Added
  trades: { id: number; symbol: string; type: string; entry: number; exit: number; pnl: number; date: string }[]; // Added
}

export interface BacktestRequest {
  symbol: string;
  start_date: string;
  end_date: string;
  initial_capital: number;
  strategy_config: Record<string, any>;
  commission: number;
}

export interface BacktestResponse {
  id: number;
  performance_metrics: BacktestMetrics;
  created_at: string;
}

export interface SymbolInfo {
  symbol: string;
  name: string;
  exchange: string;
  currency?: string;
  market_cap?: number;
  sector?: string;
  industry?: string;
}

export interface ApiError {
  detail: string;
  error_code?: string;
}

// Chart related types
export interface ChartConfig {
  timeframe: string;
  indicators: string[];
  showVolume: boolean;
  showPatterns: boolean;
}

export interface ChartData {
  marketData: MarketDataPoint[];
  patterns: DetectedPattern[];
  indicators: TechnicalIndicators;
}

// Navigation and UI types
export interface NavItem {
  id: string;
  label: string;
  path: string;
  icon?: React.ComponentType;
}

export interface DashboardTab {
  id: string;
  label: string;
  component: React.ComponentType;
}

// Application state types
export interface AppState {
  user: User | null;
  isAuthenticated: boolean;
  selectedSymbol: string | null;
  chartData: ChartData | null;
  isLoading: boolean;
  error: string | null;
}