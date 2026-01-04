"""
Pydantic schemas for request/response models
"""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class UserRole(str, Enum):
    TRADER = "Trader"
    ADMIN = "Admin"


# User schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole = UserRole.TRADER


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    registration_date: datetime
    
    class Config:
        from_attributes = True


# Authentication schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Market data schemas
class MarketDataRequest(BaseModel):
    symbol: str
    timeframe: str  # 1min, 5min, 1hour, 1day, etc.
    period: Optional[str] = "1y"  # 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max


class MarketDataResponse(BaseModel):
    symbol: str
    timeframe: str
    data: List[Dict[str, Any]]  # OHLCV data
    request_id: int
    
    class Config:
        from_attributes = True


# Analysis schemas
class PatternDetectionRequest(BaseModel):
    market_data_id: int
    use_cnn: bool = True
    use_lstm: bool = True
    confidence_threshold: float = 0.7


class DetectedPattern(BaseModel):
    pattern_type: str
    confidence: float
    start_index: int
    end_index: int
    bounding_box: Optional[Dict[str, float]] = None


class AnalysisResultResponse(BaseModel):
    id: int
    detected_patterns: List[DetectedPattern]
    confidence_scores: Dict[str, float]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Technical indicators schemas
class IndicatorRequest(BaseModel):
    market_data_id: int
    indicators: List[str]  # ["RSI", "MACD", "SMA", "EMA", etc.]
    rsi_period: int = 14
    macd_fast: int = 12
    macd_slow: int = 26
    macd_signal: int = 9


class IndicatorResponse(BaseModel):
    rsi_value: Optional[float]
    macd_value: Optional[float]
    macd_signal: Optional[float]
    macd_histogram: Optional[float]
    other_indicators: Dict[str, Any]
    
    class Config:
        from_attributes = True


# Backtesting schemas
class BacktestRequest(BaseModel):
    symbol: str
    start_date: datetime
    end_date: datetime
    initial_capital: float = 10000.0
    strategy_config: Dict[str, Any]
    commission: float = 0.001


class BacktestMetrics(BaseModel):
    total_return: float
    win_rate: float
    profit_factor: float
    max_drawdown: float
    sharpe_ratio: float
    num_trades: int
    avg_trade_duration: float


class BacktestResponse(BaseModel):
    id: int
    performance_metrics: BacktestMetrics
    created_at: datetime
    
    class Config:
        from_attributes = True


# Error schemas
class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None