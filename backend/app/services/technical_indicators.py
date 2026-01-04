"""
Technical Indicators Module using TA-Lib
Implements RSI, MACD, and other common technical indicators
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False
    logging.warning("TA-Lib not available. Using native implementations.")


class TechnicalIndicators:
    """Technical analysis indicators calculator"""
    
    def __init__(self):
        self.talib_available = TALIB_AVAILABLE
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """
        Calculate Relative Strength Index (RSI)
        
        Args:
            prices: Series of closing prices
            period: Period for RSI calculation (default 14)
            
        Returns:
            Series with RSI values
        """
        if self.talib_available:
            return pd.Series(talib.RSI(prices.values, timeperiod=period), index=prices.index)
        else:
            return self._rsi_native(prices, period)
    
    def calculate_macd(self, prices: pd.Series, fast_period: int = 12, 
                      slow_period: int = 26, signal_period: int = 9) -> Dict[str, pd.Series]:
        """
        Calculate MACD (Moving Average Convergence Divergence)
        
        Args:
            prices: Series of closing prices
            fast_period: Fast EMA period (default 12)
            slow_period: Slow EMA period (default 26)
            signal_period: Signal line EMA period (default 9)
            
        Returns:
            Dictionary with MACD line, signal line, and histogram
        """
        if self.talib_available:
            macd, macd_signal, macd_hist = talib.MACD(
                prices.values, 
                fastperiod=fast_period,
                slowperiod=slow_period, 
                signalperiod=signal_period
            )
            
            return {
                "macd": pd.Series(macd, index=prices.index),
                "signal": pd.Series(macd_signal, index=prices.index),
                "histogram": pd.Series(macd_hist, index=prices.index)
            }
        else:
            return self._macd_native(prices, fast_period, slow_period, signal_period)
    
    def calculate_bollinger_bands(self, prices: pd.Series, period: int = 20, 
                                 std_dev: float = 2.0) -> Dict[str, pd.Series]:
        """
        Calculate Bollinger Bands
        
        Args:
            prices: Series of closing prices
            period: Period for moving average (default 20)
            std_dev: Standard deviation multiplier (default 2.0)
            
        Returns:
            Dictionary with upper band, middle band (SMA), and lower band
        """
        if self.talib_available:
            upper, middle, lower = talib.BBANDS(
                prices.values, 
                timeperiod=period, 
                nbdevup=std_dev,
                nbdevdn=std_dev
            )
            
            return {
                "upper": pd.Series(upper, index=prices.index),
                "middle": pd.Series(middle, index=prices.index),
                "lower": pd.Series(lower, index=prices.index)
            }
        else:
            return self._bollinger_bands_native(prices, period, std_dev)
    
    def calculate_stochastic(self, high: pd.Series, low: pd.Series, close: pd.Series,
                           k_period: int = 14, d_period: int = 3) -> Dict[str, pd.Series]:
        """
        Calculate Stochastic Oscillator
        
        Args:
            high: Series of high prices
            low: Series of low prices
            close: Series of closing prices
            k_period: %K period (default 14)
            d_period: %D period (default 3)
            
        Returns:
            Dictionary with %K and %D values
        """
        if self.talib_available:
            k_percent, d_percent = talib.STOCH(
                high.values, low.values, close.values,
                fastk_period=k_period,
                slowk_period=d_period,
                slowd_period=d_period
            )
            
            return {
                "k_percent": pd.Series(k_percent, index=close.index),
                "d_percent": pd.Series(d_percent, index=close.index)
            }
        else:
            return self._stochastic_native(high, low, close, k_period, d_period)
    
    def calculate_moving_averages(self, prices: pd.Series, periods: List[int] = None) -> Dict[str, pd.Series]:
        """
        Calculate various moving averages
        
        Args:
            prices: Series of closing prices
            periods: List of periods for moving averages
            
        Returns:
            Dictionary with SMA and EMA for each period
        """
        if periods is None:
            periods = [5, 10, 20, 50, 200]
        
        result = {}
        
        for period in periods:
            if self.talib_available:
                result[f"sma_{period}"] = pd.Series(
                    talib.SMA(prices.values, timeperiod=period), 
                    index=prices.index
                )
                result[f"ema_{period}"] = pd.Series(
                    talib.EMA(prices.values, timeperiod=period), 
                    index=prices.index
                )
            else:
                result[f"sma_{period}"] = prices.rolling(window=period).mean()
                result[f"ema_{period}"] = prices.ewm(span=period).mean()
        
        return result
    
    def calculate_atr(self, high: pd.Series, low: pd.Series, close: pd.Series, 
                     period: int = 14) -> pd.Series:
        """
        Calculate Average True Range (ATR)
        
        Args:
            high: Series of high prices
            low: Series of low prices
            close: Series of closing prices
            period: Period for ATR calculation (default 14)
            
        Returns:
            Series with ATR values
        """
        if self.talib_available:
            return pd.Series(
                talib.ATR(high.values, low.values, close.values, timeperiod=period),
                index=close.index
            )
        else:
            return self._atr_native(high, low, close, period)
    
    def calculate_volume_indicators(self, prices: pd.Series, volume: pd.Series) -> Dict[str, pd.Series]:
        """
        Calculate volume-based indicators
        
        Args:
            prices: Series of closing prices
            volume: Series of volume data
            
        Returns:
            Dictionary with volume indicators
        """
        result = {}
        
        if self.talib_available:
            # On Balance Volume
            result["obv"] = pd.Series(talib.OBV(prices.values, volume.values), index=prices.index)
            
            # Volume Weighted Average Price (approximation)
            result["vwap"] = (prices * volume).cumsum() / volume.cumsum()
        else:
            result["obv"] = self._obv_native(prices, volume)
            result["vwap"] = (prices * volume).cumsum() / volume.cumsum()
        
        # Volume Moving Average
        result["volume_sma_20"] = volume.rolling(window=20).mean()
        result["volume_ratio"] = volume / result["volume_sma_20"]
        
        return result
    
    def calculate_momentum_indicators(self, prices: pd.Series) -> Dict[str, pd.Series]:
        """
        Calculate momentum indicators
        
        Args:
            prices: Series of closing prices
            
        Returns:
            Dictionary with momentum indicators
        """
        result = {}
        
        if self.talib_available:
            # Rate of Change
            result["roc"] = pd.Series(talib.ROC(prices.values, timeperiod=10), index=prices.index)
            
            # Commodity Channel Index
            # Note: CCI requires high, low, close but we'll approximate with close only
            result["cci"] = pd.Series(talib.CCI(prices.values, prices.values, prices.values), index=prices.index)
            
            # Williams %R
            result["williams_r"] = pd.Series(talib.WILLR(prices.values, prices.values, prices.values), index=prices.index)
        else:
            # Simple momentum
            result["momentum"] = prices.pct_change(periods=10)
            result["roc"] = (prices / prices.shift(10) - 1) * 100
        
        return result
    
    def calculate_all_indicators(self, ohlcv_data: pd.DataFrame) -> Dict[str, any]:
        """
        Calculate all available indicators for OHLCV data
        
        Args:
            ohlcv_data: DataFrame with columns ['open', 'high', 'low', 'close', 'volume']
            
        Returns:
            Dictionary with all calculated indicators
        """
        if not all(col in ohlcv_data.columns for col in ['open', 'high', 'low', 'close']):
            raise ValueError("OHLCV data must contain 'open', 'high', 'low', 'close' columns")
        
        high = ohlcv_data['high']
        low = ohlcv_data['low']
        close = ohlcv_data['close']
        volume = ohlcv_data.get('volume', pd.Series([1] * len(close), index=close.index))
        
        result = {}
        
        # Price-based indicators
        result.update(self.calculate_moving_averages(close))
        result["rsi"] = self.calculate_rsi(close)
        
        macd_data = self.calculate_macd(close)
        result.update(macd_data)
        
        bollinger_data = self.calculate_bollinger_bands(close)
        result.update(bollinger_data)
        
        stoch_data = self.calculate_stochastic(high, low, close)
        result.update(stoch_data)
        
        result["atr"] = self.calculate_atr(high, low, close)
        
        # Volume indicators (if volume data available)
        if 'volume' in ohlcv_data.columns:
            volume_data = self.calculate_volume_indicators(close, volume)
            result.update(volume_data)
        
        # Momentum indicators
        momentum_data = self.calculate_momentum_indicators(close)
        result.update(momentum_data)
        
        return result
    
    # Native implementations (fallback when TA-Lib not available)
    
    def _rsi_native(self, prices: pd.Series, period: int) -> pd.Series:
        """Native RSI implementation"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _macd_native(self, prices: pd.Series, fast: int, slow: int, signal: int) -> Dict[str, pd.Series]:
        """Native MACD implementation"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        macd_signal = macd.ewm(span=signal).mean()
        macd_hist = macd - macd_signal
        
        return {
            "macd": macd,
            "signal": macd_signal,
            "histogram": macd_hist
        }
    
    def _bollinger_bands_native(self, prices: pd.Series, period: int, std_dev: float) -> Dict[str, pd.Series]:
        """Native Bollinger Bands implementation"""
        sma = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        
        return {
            "upper": sma + (std * std_dev),
            "middle": sma,
            "lower": sma - (std * std_dev)
        }
    
    def _stochastic_native(self, high: pd.Series, low: pd.Series, close: pd.Series, 
                          k_period: int, d_period: int) -> Dict[str, pd.Series]:
        """Native Stochastic implementation"""
        lowest_low = low.rolling(window=k_period).min()
        highest_high = high.rolling(window=k_period).max()
        
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        d_percent = k_percent.rolling(window=d_period).mean()
        
        return {
            "k_percent": k_percent,
            "d_percent": d_percent
        }
    
    def _atr_native(self, high: pd.Series, low: pd.Series, close: pd.Series, period: int) -> pd.Series:
        """Native ATR implementation"""
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    def _obv_native(self, prices: pd.Series, volume: pd.Series) -> pd.Series:
        """Native On Balance Volume implementation"""
        obv = pd.Series(index=prices.index, dtype=float)
        obv.iloc[0] = volume.iloc[0]
        
        for i in range(1, len(prices)):
            if prices.iloc[i] > prices.iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] + volume.iloc[i]
            elif prices.iloc[i] < prices.iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] - volume.iloc[i]
            else:
                obv.iloc[i] = obv.iloc[i-1]
        
        return obv