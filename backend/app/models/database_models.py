"""
Database models for CandleVision application
Based on SDS specification tables
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database.database import Base


class User(Base):
    """User table: id, email, hashed_password, role (Trader/Admin), registration_date"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="Trader")  # Trader/Admin
    registration_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    sessions = relationship("Session", back_populates="user")
    market_data_logs = relationship("MarketDataLog", back_populates="user")
    analysis_results = relationship("AnalysisResult", back_populates="user")
    backtest_reports = relationship("BacktestReport", back_populates="user")


class Session(Base):
    """Session table: session_id, user_id, auth_token, created_at, expires_at"""
    __tablename__ = "sessions"
    
    session_id = Column(String, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    auth_token = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="sessions")


class MarketDataLog(Base):
    """MarketDataFetch Log: request_id, user_id, instrument, timeframe, fetch_time, result_json"""
    __tablename__ = "market_data_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    symbol = Column(String, nullable=False)
    time_range = Column(String, nullable=False)  # timeframe
    api_response = Column(Text)  # result_json
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="market_data_logs")


class AnalysisResult(Base):
    """Analysis Results: result_id, user_id, chart_id, detected_patterns, confidence_scores, creation_time"""
    __tablename__ = "analysis_results"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    data_id = Column(Integer, ForeignKey("market_data_logs.id"))  # chart_id reference
    detected_patterns = Column(Text)  # JSON string of detected patterns
    confidence_scores = Column(Text)  # JSON string of confidence scores
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="analysis_results")
    market_data = relationship("MarketDataLog")
    indicator_results = relationship("IndicatorResult", back_populates="analysis")


class IndicatorResult(Base):
    """Technical Indicator Store: indicator_id, result_id, rsi_value, macd_value"""
    __tablename__ = "indicator_results"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analysis_results.id"), nullable=False)
    rsi_value = Column(Float)
    macd_value = Column(Float)
    macd_signal = Column(Float)
    macd_histogram = Column(Float)
    other_indicators = Column(Text)  # JSON string for additional indicators
    
    # Relationships
    analysis = relationship("AnalysisResult", back_populates="indicator_results")


class BacktestReport(Base):
    """Backtest Reports: report_id, user_id, params_json, performance_metrics, created_at"""
    __tablename__ = "backtest_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    config_json = Column(Text)  # params_json - strategy configuration
    performance_metrics = Column(Text)  # JSON string of performance data
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Additional performance fields for easy querying
    total_return = Column(Float)
    win_rate = Column(Float)
    profit_factor = Column(Float)
    max_drawdown = Column(Float)
    sharpe_ratio = Column(Float)
    
    # Relationships
    user = relationship("User", back_populates="backtest_reports")