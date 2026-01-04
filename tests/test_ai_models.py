# Unit tests for AI pattern recognition engine
import pytest
import numpy as np
import pandas as pd
import sys
import os

# Add backend app to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.app.services.ai_pattern_engine import (
    CandlestickPatternCNN,
    SequenceAnalysisLSTM,
    PatternRecognitionEngine
)
from backend.app.services.technical_indicators import TechnicalIndicators


class TestTechnicalIndicators:
    """Test technical indicators calculations"""
    
    def setup_method(self):
        """Setup test data"""
        self.indicators = TechnicalIndicators()
        
        # Create sample OHLCV data
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)
        
        # Generate realistic price data
        base_price = 100
        returns = np.random.normal(0.001, 0.02, 100)
        prices = [base_price]
        
        for ret in returns[1:]:
            prices.append(prices[-1] * (1 + ret))
        
        self.ohlcv_data = pd.DataFrame({
            'open': [p * 0.995 for p in prices],
            'high': [p * 1.01 for p in prices],
            'low': [p * 0.99 for p in prices],
            'close': prices,
            'volume': np.random.randint(1000000, 5000000, 100)
        }, index=dates)
    
    def test_rsi_calculation(self):
        """Test RSI calculation"""
        rsi = self.indicators.calculate_rsi(self.ohlcv_data['close'])
        
        # RSI should be between 0 and 100
        assert rsi.min() >= 0
        assert rsi.max() <= 100
        
        # Should have NaN values for first period-1 days
        assert pd.isna(rsi.iloc[0])
        
        # Should have valid values after warm-up period
        assert not pd.isna(rsi.iloc[20])
    
    def test_macd_calculation(self):
        """Test MACD calculation"""
        macd_data = self.indicators.calculate_macd(self.ohlcv_data['close'])
        
        assert 'macd' in macd_data
        assert 'signal' in macd_data
        assert 'histogram' in macd_data
        
        # All series should have same length
        assert len(macd_data['macd']) == len(self.ohlcv_data)
        assert len(macd_data['signal']) == len(self.ohlcv_data)
        assert len(macd_data['histogram']) == len(self.ohlcv_data)
    
    def test_bollinger_bands(self):
        """Test Bollinger Bands calculation"""
        bb_data = self.indicators.calculate_bollinger_bands(self.ohlcv_data['close'])
        
        assert 'upper' in bb_data
        assert 'middle' in bb_data
        assert 'lower' in bb_data
        
        # Upper band should be above middle, middle above lower
        valid_data = bb_data['upper'].dropna()
        for i in valid_data.index:
            assert bb_data['upper'][i] > bb_data['middle'][i]
            assert bb_data['middle'][i] > bb_data['lower'][i]
    
    def test_all_indicators(self):
        """Test calculation of all indicators"""
        all_indicators = self.indicators.calculate_all_indicators(self.ohlcv_data)
        
        # Should contain key indicators
        expected_indicators = ['rsi', 'macd', 'signal', 'histogram', 'upper', 'middle', 'lower']
        for indicator in expected_indicators:
            assert indicator in all_indicators
        
        # Should contain moving averages
        assert 'sma_20' in all_indicators
        assert 'ema_20' in all_indicators


class TestCandlestickPatternCNN:
    """Test CNN pattern detection"""
    
    def setup_method(self):
        """Setup test data"""
        self.cnn = CandlestickPatternCNN()
        
        # Create sample OHLCV data
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        np.random.seed(42)
        
        base_price = 100
        returns = np.random.normal(0.001, 0.02, 50)
        prices = [base_price]
        
        for ret in returns[1:]:
            prices.append(prices[-1] * (1 + ret))
        
        self.ohlcv_data = pd.DataFrame({
            'open': [p * 0.995 for p in prices],
            'high': [p * 1.01 for p in prices],
            'low': [p * 0.99 for p in prices],
            'close': prices,
            'volume': np.random.randint(1000000, 5000000, 50)
        }, index=dates)
    
    def test_pattern_detection(self):
        """Test pattern detection functionality"""
        patterns = self.cnn.detect_patterns(self.ohlcv_data)
        
        # Should return a list
        assert isinstance(patterns, list)
        
        # Each pattern should have required fields
        for pattern in patterns:
            assert 'pattern_type' in pattern
            assert 'confidence' in pattern
            assert 'start_index' in pattern
            assert 'end_index' in pattern
            
            # Confidence should be between 0 and 1
            assert 0 <= pattern['confidence'] <= 1
    
    def test_ohlc_to_images(self):
        """Test OHLC to image conversion"""
        images = self.cnn._ohlc_to_images(self.ohlcv_data)
        
        # Should return numpy array
        assert isinstance(images, np.ndarray)
        
        # Should have correct dimensions
        assert len(images.shape) == 3
        assert images.shape[1] == 20  # window size
        assert images.shape[2] == 4   # OHLC features


class TestSequenceAnalysisLSTM:
    """Test LSTM sequence analysis"""
    
    def setup_method(self):
        """Setup test data"""
        self.lstm = SequenceAnalysisLSTM()
        
        # Create sample OHLCV data with more data points for LSTM
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)
        
        base_price = 100
        returns = np.random.normal(0.001, 0.02, 100)
        prices = [base_price]
        
        for ret in returns[1:]:
            prices.append(prices[-1] * (1 + ret))
        
        self.ohlcv_data = pd.DataFrame({
            'open': [p * 0.995 for p in prices],
            'high': [p * 1.01 for p in prices],
            'low': [p * 0.99 for p in prices],
            'close': prices,
            'volume': np.random.randint(1000000, 5000000, 100)
        }, index=dates)
    
    def test_sequence_analysis(self):
        """Test sequence analysis functionality"""
        analysis = self.lstm.analyze_sequence(self.ohlcv_data)
        
        # Should return dictionary with required fields
        assert isinstance(analysis, dict)
        assert 'trend_direction' in analysis
        assert 'momentum' in analysis
        assert 'volatility' in analysis
        
        # Values should be in expected ranges
        assert -1 <= analysis['trend_direction'] <= 1
        assert 0 <= analysis['momentum'] <= 1
        assert 0 <= analysis['volatility'] <= 1
    
    def test_feature_calculation(self):
        """Test feature calculation for LSTM"""
        features = self.lstm._calculate_features(self.ohlcv_data)
        
        # Should return numpy array
        assert isinstance(features, np.ndarray)
        
        # Should have correct shape
        assert len(features.shape) == 2
        assert features.shape[0] == len(self.ohlcv_data)
        assert features.shape[1] == 7  # Number of features


class TestPatternRecognitionEngine:
    """Test complete pattern recognition engine"""
    
    def setup_method(self):
        """Setup test data"""
        self.engine = PatternRecognitionEngine()
        
        # Create sample OHLCV data
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)
        
        base_price = 100
        returns = np.random.normal(0.001, 0.02, 100)
        prices = [base_price]
        
        for ret in returns[1:]:
            prices.append(prices[-1] * (1 + ret))
        
        self.ohlcv_data = pd.DataFrame({
            'open': [p * 0.995 for p in prices],
            'high': [p * 1.01 for p in prices],
            'low': [p * 0.99 for p in prices],
            'close': prices,
            'volume': np.random.randint(1000000, 5000000, 100)
        }, index=dates)
    
    def test_comprehensive_analysis(self):
        """Test comprehensive pattern analysis"""
        results = self.engine.analyze_patterns(self.ohlcv_data)
        
        # Should return dictionary with required sections
        assert isinstance(results, dict)
        assert 'detected_patterns' in results
        assert 'sequence_analysis' in results
        assert 'overall_confidence' in results
        
        # Overall confidence should be between 0 and 1
        assert 0 <= results['overall_confidence'] <= 1
        
        # Detected patterns should be list
        assert isinstance(results['detected_patterns'], list)
        
        # Sequence analysis should be dictionary
        assert isinstance(results['sequence_analysis'], dict)
    
    def test_analysis_with_different_settings(self):
        """Test analysis with different CNN/LSTM settings"""
        # Test with only CNN
        results_cnn = self.engine.analyze_patterns(
            self.ohlcv_data, use_cnn=True, use_lstm=False
        )
        assert 'detected_patterns' in results_cnn
        
        # Test with only LSTM
        results_lstm = self.engine.analyze_patterns(
            self.ohlcv_data, use_cnn=False, use_lstm=True
        )
        assert 'sequence_analysis' in results_lstm
        
        # Test with different confidence threshold
        results_high_conf = self.engine.analyze_patterns(
            self.ohlcv_data, confidence_threshold=0.9
        )
        assert isinstance(results_high_conf, dict)


if __name__ == "__main__":
    pytest.main([__file__])