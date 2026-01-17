"""
Main FastAPI application for CandleVision
"""
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
import logging
from datetime import datetime, timedelta
import json
import pandas as pd

from .core.config import settings
from .core.security import get_current_user, get_current_admin_user, create_access_token, verify_password, get_password_hash
from .database.database import get_db, engine
from .models.database_models import Base, User, MarketDataLog, AnalysisResult, IndicatorResult, BacktestReport
from .models.schemas import (
    UserCreate, UserResponse, LoginRequest, Token, MarketDataRequest, MarketDataResponse,
    PatternDetectionRequest, AnalysisResultResponse, DetectedPattern, IndicatorRequest, IndicatorResponse,
    BacktestRequest, BacktestResponse
)
from .services.data_acquisition import DataAcquisitionService
from .services.ai_pattern_engine import PatternRecognitionEngine
from .services.technical_indicators import TechnicalIndicators
from .services.backtesting import BacktestingEngine
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware
from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend
from prometheus_fastapi_instrumentator import Instrumentator

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="CandleVision API",
    description="AI-driven technical analysis for financial markets",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
data_service = DataAcquisitionService()
ai_engine = PatternRecognitionEngine()
technical_indicators = TechnicalIndicators()
backtest_engine = BacktestingEngine()

# Security
security = HTTPBearer()

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address)
app.add_middleware(SlowAPIMiddleware)


@app.on_event("startup")
async def startup():
    FastAPICache.init(InMemoryBackend())
    Instrumentator().instrument(app).expose(app)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to CandleVision API",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


# Authentication endpoints
@app.post("/auth/register", response_model=UserResponse)
async def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        role=user_data.role.value
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"New user registered: {user_data.email}")
    return db_user


@app.post("/auth/login", response_model=Token)
async def login_user(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Login user and return access token"""
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    logger.info(f"User logged in: {login_data.email}")
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


# Market data endpoints
@app.post("/market-data/fetch", response_model=MarketDataResponse)
async def fetch_market_data(
    request: MarketDataRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetch market data for a symbol"""
    try:
        # Fetch data using data acquisition service
        data_result = data_service.fetch_market_data(
            symbol=request.symbol,
            timeframe=request.timeframe,
            period=request.period
        )
        
        if not data_result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=data_result.get("error", "Failed to fetch market data")
            )
        
        # Store request in database
        market_data_log = MarketDataLog(
            user_id=current_user.id,
            symbol=request.symbol,
            time_range=f"{request.timeframe}_{request.period}",
            api_response=json.dumps(data_result)
        )
        
        db.add(market_data_log)
        db.commit()
        db.refresh(market_data_log)
        
        logger.info(f"Market data fetched: {request.symbol} by user {current_user.email}")
        
        return MarketDataResponse(
            symbol=data_result["symbol"],
            timeframe=data_result["timeframe"],
            data=data_result["data"],
            request_id=market_data_log.id
        )
        
    except Exception as e:
        logger.error(f"Error fetching market data: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while fetching market data"
        )


@app.get("/market-data/search/{query}")
async def search_symbols(
    query: str,
    limit: int = 10,
    current_user: User = Depends(get_current_user)
):
    """Search for symbols"""
    results = data_service.search_symbols(query, limit)
    return {"symbols": results}


@app.get("/market-data/info/{symbol}")
async def get_symbol_info(
    symbol: str,
    current_user: User = Depends(get_current_user)
):
    """Get information about a symbol"""
    info = data_service.get_symbol_info(symbol)
    return info


@app.get("/api/market-data")
@FastAPICache.cache(expire=60)
async def get_market_data():
    """Get cached market data"""
    # This endpoint can be used to demonstrate caching
    return {"message": "This is cached market data"}


# Analysis endpoints
@app.post("/analysis/patterns", response_model=AnalysisResultResponse)
async def analyze_patterns(
    request: PatternDetectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Run AI pattern analysis on market data"""
    try:
        # Get market data from database
        market_data_log = db.query(MarketDataLog).filter(
            MarketDataLog.id == request.market_data_id,
            MarketDataLog.user_id == current_user.id
        ).first()
        
        if not market_data_log:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Market data not found"
            )
        
        # Parse market data
        data_result = json.loads(market_data_log.api_response)
        ohlcv_data = pd.DataFrame(data_result["data"])
        
        # Ensure proper column names
        if not ohlcv_data.empty:
            ohlcv_data.columns = [col.lower() for col in ohlcv_data.columns]
        
        # Run AI analysis
        analysis_result = ai_engine.analyze_patterns(
            ohlcv_data,
            use_cnn=request.use_cnn,
            use_lstm=request.use_lstm,
            confidence_threshold=request.confidence_threshold
        )
        
        # Store analysis result
        db_analysis = AnalysisResult(
            user_id=current_user.id,
            data_id=request.market_data_id,
            detected_patterns=json.dumps(analysis_result["detected_patterns"]),
            confidence_scores=json.dumps({
                "overall_confidence": analysis_result["overall_confidence"],
                "sequence_analysis": analysis_result["sequence_analysis"]
            })
        )
        
        db.add(db_analysis)
        db.commit()
        db.refresh(db_analysis)
        
        logger.info(f"Pattern analysis completed for user {current_user.email}")
        
        # Convert to response format
        detected_patterns = [
            DetectedPattern(**pattern) for pattern in analysis_result["detected_patterns"]
        ]
        
        return AnalysisResultResponse(
            id=db_analysis.id,
            detected_patterns=detected_patterns,
            confidence_scores={
                "overall_confidence": analysis_result["overall_confidence"],
                **analysis_result["sequence_analysis"]
            },
            created_at=db_analysis.created_at
        )
        
    except Exception as e:
        logger.error(f"Error in pattern analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during pattern analysis"
        )


@app.post("/analysis/indicators", response_model=IndicatorResponse)
async def calculate_indicators(
    request: IndicatorRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Calculate technical indicators"""
    try:
        # Get market data from database
        market_data_log = db.query(MarketDataLog).filter(
            MarketDataLog.id == request.market_data_id,
            MarketDataLog.user_id == current_user.id
        ).first()
        
        if not market_data_log:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Market data not found"
            )
        
        # Parse market data
        data_result = json.loads(market_data_log.api_response)
        ohlcv_data = pd.DataFrame(data_result["data"])
        
        if ohlcv_data.empty:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No data available for indicator calculation"
            )
        
        # Ensure proper column names
        ohlcv_data.columns = [col.lower() for col in ohlcv_data.columns]
        
        # Calculate indicators
        all_indicators = technical_indicators.calculate_all_indicators(ohlcv_data)
        
        # Get latest values
        latest_rsi = all_indicators.get("rsi", pd.Series()).iloc[-1] if not all_indicators.get("rsi", pd.Series()).empty else None
        latest_macd = all_indicators.get("macd", pd.Series()).iloc[-1] if not all_indicators.get("macd", pd.Series()).empty else None
        latest_macd_signal = all_indicators.get("signal", pd.Series()).iloc[-1] if not all_indicators.get("signal", pd.Series()).empty else None
        latest_macd_hist = all_indicators.get("histogram", pd.Series()).iloc[-1] if not all_indicators.get("histogram", pd.Series()).empty else None
        
        # Store indicator results
        indicator_result = IndicatorResult(
            analysis_id=None,  # Can be linked to analysis if needed
            rsi_value=float(latest_rsi) if pd.notna(latest_rsi) else None,
            macd_value=float(latest_macd) if pd.notna(latest_macd) else None,
            macd_signal=float(latest_macd_signal) if pd.notna(latest_macd_signal) else None,
            macd_histogram=float(latest_macd_hist) if pd.notna(latest_macd_hist) else None,
            other_indicators=json.dumps({
                k: float(v.iloc[-1]) if not v.empty and pd.notna(v.iloc[-1]) else None
                for k, v in all_indicators.items()
                if k not in ["rsi", "macd", "signal", "histogram"]
            })
        )
        
        logger.info(f"Technical indicators calculated for user {current_user.email}")
        
        return IndicatorResponse(
            rsi_value=indicator_result.rsi_value,
            macd_value=indicator_result.macd_value,
            macd_signal=indicator_result.macd_signal,
            macd_histogram=indicator_result.macd_histogram,
            other_indicators=json.loads(indicator_result.other_indicators)
        )
        
    except Exception as e:
        logger.error(f"Error calculating indicators: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during indicator calculation"
        )


# User data endpoints
@app.get("/user/analysis-history")
async def get_user_analysis_history(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's analysis history"""
    analyses = db.query(AnalysisResult).filter(
        AnalysisResult.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return {"analyses": analyses}


@app.get("/user/market-data-history")
async def get_user_market_data_history(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's market data fetch history"""
    data_logs = db.query(MarketDataLog).filter(
        MarketDataLog.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return {"data_logs": data_logs}


# Backtesting endpoints
@app.post("/backtest/run", response_model=BacktestResponse)
async def run_backtest(
    request: BacktestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Run backtesting simulation"""
    try:
        # Fetch historical data for backtesting
        data_result = data_service.fetch_market_data(
            symbol=request.symbol,
            timeframe="1d",
            period="2y"  # Use more data for backtesting
        )
        
        if not data_result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to fetch data for backtesting"
            )
        
        # Convert to DataFrame
        ohlcv_data = pd.DataFrame(data_result["data"])
        ohlcv_data['datetime'] = pd.to_datetime(ohlcv_data['datetime'])
        ohlcv_data.set_index('datetime', inplace=True)
        ohlcv_data.columns = [col.lower() for col in ohlcv_data.columns]
        
        # Filter data by date range
        if request.start_date and request.end_date:
            mask = (ohlcv_data.index >= request.start_date) & (ohlcv_data.index <= request.end_date)
            ohlcv_data = ohlcv_data[mask]
        
        # Run backtest
        backtest_results = backtest_engine.run_backtest(
            data=ohlcv_data,
            strategy_config=request.strategy_config,
            initial_capital=request.initial_capital,
            commission=request.commission
        )
        
        # Store results in database
        backtest_report = BacktestReport(
            user_id=current_user.id,
            config_json=json.dumps({
                "symbol": request.symbol,
                "start_date": request.start_date.isoformat() if request.start_date else None,
                "end_date": request.end_date.isoformat() if request.end_date else None,
                "initial_capital": request.initial_capital,
                "strategy_config": request.strategy_config,
                "commission": request.commission
            }),
            performance_metrics=json.dumps(backtest_results),
            total_return=backtest_results.get("total_return", 0.0),
            win_rate=backtest_results.get("win_rate", 0.0),
            profit_factor=backtest_results.get("profit_factor", 0.0),
            max_drawdown=backtest_results.get("max_drawdown", 0.0),
            sharpe_ratio=backtest_results.get("sharpe_ratio", 0.0)
        )
        
        db.add(backtest_report)
        db.commit()
        db.refresh(backtest_report)
        
        logger.info(f"Backtest completed for user {current_user.email}")
        
        from .models.schemas import BacktestMetrics
        metrics = BacktestMetrics(
            total_return=backtest_results.get("total_return", 0.0),
            win_rate=backtest_results.get("win_rate", 0.0),
            profit_factor=backtest_results.get("profit_factor", 0.0),
            max_drawdown=backtest_results.get("max_drawdown", 0.0),
            sharpe_ratio=backtest_results.get("sharpe_ratio", 0.0),
            num_trades=backtest_results.get("num_trades", 0),
            avg_trade_duration=backtest_results.get("avg_trade_duration", 0.0)
        )
        
        return BacktestResponse(
            id=backtest_report.id,
            performance_metrics=metrics,
            created_at=backtest_report.created_at
        )
        
    except Exception as e:
        logger.error(f"Error in backtesting: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during backtesting"
        )


@app.get("/backtest/history")
async def get_backtest_history(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's backtesting history"""
    reports = db.query(BacktestReport).filter(
        BacktestReport.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return {"reports": reports}


# Admin endpoints
@app.get("/admin/users", dependencies=[Depends(get_current_admin_user)])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return {"users": users}


@app.get("/admin/system-stats", dependencies=[Depends(get_current_admin_user)])
async def get_system_stats(db: Session = Depends(get_db)):
    """Get system statistics (admin only)"""
    user_count = db.query(User).count()
    analysis_count = db.query(AnalysisResult).count()
    data_fetch_count = db.query(MarketDataLog).count()
    
    return {
        "total_users": user_count,
        "total_analyses": analysis_count,
        "total_data_fetches": data_fetch_count,
        "timestamp": datetime.now().isoformat()
    }


# Logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response: {response.status_code}")
    return response


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)