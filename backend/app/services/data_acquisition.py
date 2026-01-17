"""
Data Acquisition Service
Fetches OHLCV market data from Supabase
"""
from ..database.database import get_supabase
from typing import Dict, List
import logging
from datetime import datetime


class DataAcquisitionService:
    """Service for fetching market data from Supabase"""
    
    def __init__(self):
        self.supabase = get_supabase()
    
    def fetch_market_data(self, symbol: str, timeframe: str = "1d", 
                         period: str = "1y") -> Dict:
        """
        Fetch market data from Supabase
        
        Args:
            symbol: Stock/crypto symbol (e.g., "AAPL", "BTC-USD")
            timeframe: Time interval (1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo)
            period: Period to fetch (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        
        Returns:
            Dictionary with OHLCV data and metadata
        """
        try:
            response = self.supabase.from_("market_data").select("*").eq("symbol", symbol).execute()
            
            if response.error:
                raise Exception(response.error)
            
            data = response.data
            
            if not data or len(data) == 0:
                return {
                    "success": False,
                    "error": f"No data found for symbol {symbol}",
                    "symbol": symbol,
                    "data": []
                }
            
            # Convert Supabase data format to desired format
            ohlcv_data = []
            for record in data:
                ohlcv_data.append({
                    "datetime": record['datetime'],
                    "open": record['open'],
                    "high": record['high'],
                    "low": record['low'],
                    "close": record['close'],
                    "volume": record['volume']
                })
            
            return {
                "success": True,
                "symbol": symbol,
                "timeframe": timeframe,
                "period": period,
                "source": "supabase",
                "data": ohlcv_data,
                "metadata": {
                    "last_updated": datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logging.error(f"Failed to fetch data for {symbol}: {e}")
            return {
                "success": False,
                "error": str(e),
                "symbol": symbol,
                "data": []
            }
    
    def get_symbol_info(self, symbol: str) -> Dict:
        """
        Get basic information about a symbol from Supabase
        
        Args:
            symbol: Stock/crypto symbol
            
        Returns:
            Dictionary with symbol information
        """
        try:
            response = self.supabase.from_("market_data").select("distinct on (symbol) *").eq("symbol", symbol).execute()
            
            if response.error:
                raise Exception(response.error)
            
            data = response.data
            
            if not data or len(data) == 0:
                return {
                    "success": False,
                    "error": f"No data found for symbol {symbol}",
                    "symbol": symbol,
                    "data": []
                }
            
            # Get the first record (they should all be the same for the same symbol)
            record = data[0]
            
            return {
                "success": True,
                "symbol": symbol,
                "name": record.get("name", ""),
                "currency": record.get("currency", "USD"),
                "exchange": record.get("exchange", ""),
                "market_cap": record.get("market_cap"),
                "sector": record.get("sector"),
                "industry": record.get("industry"),
                "description": record.get("description", ""),
                "website": record.get("website", ""),
                "employees": record.get("employees"),
                "current_price": record.get("close"),
                "52_week_high": record.get("52_week_high"),
                "52_week_low": record.get("52_week_low"),
                "pe_ratio": record.get("pe_ratio"),
                "dividend_yield": record.get("dividend_yield")
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def search_symbols(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for symbols matching the query in Supabase
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching symbols with basic info
        """
        try:
            response = self.supabase.from_("market_data").select("distinct on (symbol) *").ilike("symbol", f"%{query}%").limit(limit).execute()
            
            if response.error:
                raise Exception(response.error)
            
            data = response.data
            
            results = []
            for record in data:
                results.append({
                    "symbol": record["symbol"],
                    "name": record.get("name", ""),
                    "exchange": record.get("exchange", "")
                })
            
            return results
            
        except Exception as e:
            logging.error(f"Symbol search failed: {e}")
            return []
    
    def validate_symbol(self, symbol: str) -> bool:
        """
        Validate if a symbol exists and has data in Supabase
        
        Args:
            symbol: Symbol to validate
            
        Returns:
            True if symbol is valid, False otherwise
        """
        try:
            response = self.supabase.from_("market_data").select("1").eq("symbol", symbol).execute()
            
            if response.error:
                raise Exception(response.error)
            
            data = response.data
            
            return data is not None and len(data) > 0
        
        except Exception:
            return False
    
    def get_available_timeframes(self) -> List[str]:
        """Get list of available timeframes for the data"""
        return ["1m", "5m", "15m", "30m", "1h", "1d", "1wk", "1mo"]