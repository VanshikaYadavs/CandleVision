"""
Data Acquisition Service
Fetches OHLCV market data from external APIs (Alpha Vantage, Yahoo Finance, etc.)
"""
import requests
import pandas as pd
import yfinance as yf
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta
import time
import json
from ..core.config import settings


class DataAcquisitionService:
    """Service for fetching market data from various sources"""
    
    def __init__(self):
        self.alpha_vantage_key = settings.alpha_vantage_api_key
        self.yahoo_finance_available = True
        self.rate_limits = {
            "alpha_vantage": {"calls_per_minute": 5, "last_call": 0},
            "yahoo_finance": {"calls_per_minute": 200, "last_call": 0}
        }
    
    def fetch_market_data(self, symbol: str, timeframe: str = "1d", 
                         period: str = "1y", source: str = "yahoo") -> Dict:
        """
        Fetch market data from specified source
        
        Args:
            symbol: Stock/crypto symbol (e.g., "AAPL", "BTC-USD")
            timeframe: Time interval (1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo)
            period: Period to fetch (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            source: Data source ("yahoo", "alpha_vantage")
            
        Returns:
            Dictionary with OHLCV data and metadata
        """
        try:
            if source == "yahoo":
                return self._fetch_yahoo_finance(symbol, timeframe, period)
            elif source == "alpha_vantage":
                return self._fetch_alpha_vantage(symbol, timeframe)
            else:
                raise ValueError(f"Unsupported data source: {source}")
                
        except Exception as e:
            logging.error(f"Failed to fetch data for {symbol}: {e}")
            return {
                "success": False,
                "error": str(e),
                "symbol": symbol,
                "data": []
            }
    
    def _fetch_yahoo_finance(self, symbol: str, timeframe: str, period: str) -> Dict:
        """Fetch data from Yahoo Finance using yfinance"""
        if not self._check_rate_limit("yahoo_finance"):
            raise Exception("Rate limit exceeded for Yahoo Finance")
        
        try:
            # Create ticker object
            ticker = yf.Ticker(symbol)
            
            # Fetch historical data
            data = ticker.history(period=period, interval=timeframe)
            
            if data.empty:
                return {
                    "success": False,
                    "error": f"No data found for symbol {symbol}",
                    "symbol": symbol,
                    "data": []
                }
            
            # Convert to required format
            ohlcv_data = []
            for index, row in data.iterrows():
                ohlcv_data.append({
                    "datetime": index.isoformat(),
                    "open": float(row['Open']),
                    "high": float(row['High']),
                    "low": float(row['Low']),
                    "close": float(row['Close']),
                    "volume": int(row['Volume']) if pd.notna(row['Volume']) else 0
                })
            
            # Get additional info
            info = ticker.info
            
            return {
                "success": True,
                "symbol": symbol,
                "timeframe": timeframe,
                "period": period,
                "source": "yahoo_finance",
                "data": ohlcv_data,
                "metadata": {
                    "company_name": info.get("longName", symbol),
                    "currency": info.get("currency", "USD"),
                    "exchange": info.get("exchange", ""),
                    "market_cap": info.get("marketCap"),
                    "sector": info.get("sector"),
                    "industry": info.get("industry")
                },
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Yahoo Finance API error: {e}")
    
    def _fetch_alpha_vantage(self, symbol: str, timeframe: str) -> Dict:
        """Fetch data from Alpha Vantage API"""
        if not self.alpha_vantage_key:
            raise Exception("Alpha Vantage API key not configured")
        
        if not self._check_rate_limit("alpha_vantage"):
            raise Exception("Rate limit exceeded for Alpha Vantage")
        
        # Map timeframe to Alpha Vantage function
        function_map = {
            "1min": "TIME_SERIES_INTRADAY",
            "5min": "TIME_SERIES_INTRADAY", 
            "15min": "TIME_SERIES_INTRADAY",
            "30min": "TIME_SERIES_INTRADAY",
            "60min": "TIME_SERIES_INTRADAY",
            "1d": "TIME_SERIES_DAILY",
            "1wk": "TIME_SERIES_WEEKLY",
            "1mo": "TIME_SERIES_MONTHLY"
        }
        
        av_timeframe = timeframe.replace("m", "min").replace("h", "min").replace("1h", "60min")
        function = function_map.get(av_timeframe, "TIME_SERIES_DAILY")
        
        # Build API URL
        base_url = "https://www.alphavantage.co/query"
        params = {
            "function": function,
            "symbol": symbol,
            "apikey": self.alpha_vantage_key,
            "outputsize": "full"
        }
        
        if function == "TIME_SERIES_INTRADAY":
            params["interval"] = av_timeframe
        
        try:
            response = requests.get(base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Check for API errors
            if "Error Message" in data:
                raise Exception(data["Error Message"])
            
            if "Note" in data:
                raise Exception("Alpha Vantage API rate limit reached")
            
            # Parse the response
            return self._parse_alpha_vantage_response(data, symbol, timeframe)
            
        except requests.RequestException as e:
            raise Exception(f"Alpha Vantage API request failed: {e}")
    
    def _parse_alpha_vantage_response(self, data: Dict, symbol: str, timeframe: str) -> Dict:
        """Parse Alpha Vantage API response"""
        # Find the time series data key
        time_series_key = None
        for key in data.keys():
            if "Time Series" in key:
                time_series_key = key
                break
        
        if not time_series_key:
            raise Exception("No time series data found in Alpha Vantage response")
        
        time_series = data[time_series_key]
        metadata = data.get("Meta Data", {})
        
        # Convert to OHLCV format
        ohlcv_data = []
        for timestamp, values in time_series.items():
            ohlcv_data.append({
                "datetime": timestamp,
                "open": float(values.get("1. open", 0)),
                "high": float(values.get("2. high", 0)),
                "low": float(values.get("3. low", 0)),
                "close": float(values.get("4. close", 0)),
                "volume": int(float(values.get("5. volume", 0)))
            })
        
        # Sort by datetime (Alpha Vantage returns newest first)
        ohlcv_data.sort(key=lambda x: x["datetime"])
        
        return {
            "success": True,
            "symbol": symbol,
            "timeframe": timeframe,
            "source": "alpha_vantage",
            "data": ohlcv_data,
            "metadata": {
                "last_refreshed": metadata.get("3. Last Refreshed"),
                "time_zone": metadata.get("4. Time Zone"),
                "interval": metadata.get("4. Interval") or metadata.get("5. Output Size")
            },
            "last_updated": datetime.now().isoformat()
        }
    
    def _check_rate_limit(self, source: str) -> bool:
        """Check if we can make an API call without exceeding rate limits"""
        now = time.time()
        rate_limit = self.rate_limits.get(source)
        
        if not rate_limit:
            return True
        
        time_since_last = now - rate_limit["last_call"]
        min_interval = 60.0 / rate_limit["calls_per_minute"]
        
        if time_since_last >= min_interval:
            rate_limit["last_call"] = now
            return True
        
        return False
    
    def get_symbol_info(self, symbol: str, source: str = "yahoo") -> Dict:
        """
        Get basic information about a symbol
        
        Args:
            symbol: Stock/crypto symbol
            source: Data source
            
        Returns:
            Dictionary with symbol information
        """
        try:
            if source == "yahoo":
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                return {
                    "success": True,
                    "symbol": symbol,
                    "name": info.get("longName", symbol),
                    "currency": info.get("currency", "USD"),
                    "exchange": info.get("exchange", ""),
                    "market_cap": info.get("marketCap"),
                    "sector": info.get("sector"),
                    "industry": info.get("industry"),
                    "description": info.get("longBusinessSummary", ""),
                    "website": info.get("website", ""),
                    "employees": info.get("fullTimeEmployees"),
                    "current_price": info.get("currentPrice"),
                    "52_week_high": info.get("fiftyTwoWeekHigh"),
                    "52_week_low": info.get("fiftyTwoWeekLow"),
                    "pe_ratio": info.get("trailingPE"),
                    "dividend_yield": info.get("dividendYield")
                }
            else:
                return {"success": False, "error": f"Symbol info not supported for {source}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def search_symbols(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for symbols matching the query
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching symbols with basic info
        """
        try:
            # This is a simplified implementation
            # In a production system, you'd want to use a proper symbol search API
            
            # Common symbols for demo purposes
            demo_symbols = [
                {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ"},
                {"symbol": "GOOGL", "name": "Alphabet Inc.", "exchange": "NASDAQ"},
                {"symbol": "MSFT", "name": "Microsoft Corporation", "exchange": "NASDAQ"},
                {"symbol": "TSLA", "name": "Tesla, Inc.", "exchange": "NASDAQ"},
                {"symbol": "AMZN", "name": "Amazon.com, Inc.", "exchange": "NASDAQ"},
                {"symbol": "META", "name": "Meta Platforms, Inc.", "exchange": "NASDAQ"},
                {"symbol": "NVDA", "name": "NVIDIA Corporation", "exchange": "NASDAQ"},
                {"symbol": "SPY", "name": "SPDR S&P 500 ETF Trust", "exchange": "NYSE"},
                {"symbol": "BTC-USD", "name": "Bitcoin USD", "exchange": "CCC"},
                {"symbol": "ETH-USD", "name": "Ethereum USD", "exchange": "CCC"}
            ]
            
            # Filter symbols based on query
            results = []
            query_lower = query.lower()
            
            for symbol_info in demo_symbols:
                if (query_lower in symbol_info["symbol"].lower() or 
                    query_lower in symbol_info["name"].lower()):
                    results.append(symbol_info)
                    
                if len(results) >= limit:
                    break
            
            return results
            
        except Exception as e:
            logging.error(f"Symbol search failed: {e}")
            return []
    
    def validate_symbol(self, symbol: str, source: str = "yahoo") -> bool:
        """
        Validate if a symbol exists and has data
        
        Args:
            symbol: Symbol to validate
            source: Data source to check
            
        Returns:
            True if symbol is valid, False otherwise
        """
        try:
            if source == "yahoo":
                ticker = yf.Ticker(symbol)
                # Try to get recent data
                data = ticker.history(period="5d", interval="1d")
                return not data.empty
            else:
                # For other sources, assume valid for now
                return True
                
        except Exception:
            return False
    
    def get_available_timeframes(self, source: str = "yahoo") -> List[str]:
        """Get list of available timeframes for a data source"""
        if source == "yahoo":
            return ["1m", "2m", "5m", "15m", "30m", "60m", "90m", "1h", "1d", "5d", "1wk", "1mo", "3mo"]
        elif source == "alpha_vantage":
            return ["1min", "5min", "15min", "30min", "60min", "1d", "1wk", "1mo"]
        else:
            return ["1d"]