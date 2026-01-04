"""
AI Pattern Recognition Engine
Implements CNN for image-based pattern detection and LSTM/GRU for sequential analysis
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
import logging
import pickle
from pathlib import Path

try:
    import tensorflow as tf
    from tensorflow import keras
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logging.warning("TensorFlow not available. AI pattern recognition will use mock data.")

try:
    import torch
    import torch.nn as nn
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    logging.warning("PyTorch not available. Some models may not be available.")

from ..core.config import settings


class CandlestickPatternCNN:
    """CNN model for candlestick pattern detection from chart images"""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or settings.cnn_model_path
        self.model = None
        self.pattern_classes = [
            "hammer", "doji", "hanging_man", "shooting_star", "bullish_engulfing",
            "bearish_engulfing", "morning_star", "evening_star", "three_white_soldiers",
            "three_black_crows", "harami", "piercing_line", "dark_cloud_cover"
        ]
        self.load_model()
    
    def load_model(self):
        """Load the trained CNN model"""
        if TENSORFLOW_AVAILABLE and Path(self.model_path).exists():
            try:
                self.model = keras.models.load_model(self.model_path)
                logging.info(f"CNN model loaded from {self.model_path}")
            except Exception as e:
                logging.error(f"Failed to load CNN model: {e}")
                self.model = self._create_mock_model()
        else:
            self.model = self._create_mock_model()
    
    def _create_mock_model(self):
        """Create a mock model for development/testing"""
        logging.info("Using mock CNN model for pattern detection")
        return "mock_cnn_model"
    
    def detect_patterns(self, ohlc_data: pd.DataFrame, confidence_threshold: float = 0.7) -> List[Dict]:
        """
        Detect candlestick patterns in OHLC data
        
        Args:
            ohlc_data: DataFrame with columns ['open', 'high', 'low', 'close', 'volume']
            confidence_threshold: Minimum confidence for pattern detection
            
        Returns:
            List of detected patterns with confidence scores
        """
        if self.model == "mock_cnn_model":
            return self._mock_pattern_detection(ohlc_data, confidence_threshold)
        
        # Convert OHLC data to chart image representation
        chart_images = self._ohlc_to_images(ohlc_data)
        
        # Run inference
        predictions = self.model.predict(chart_images)
        
        # Process predictions
        patterns = []
        for i, pred in enumerate(predictions):
            for j, confidence in enumerate(pred):
                if confidence > confidence_threshold:
                    patterns.append({
                        "pattern_type": self.pattern_classes[j],
                        "confidence": float(confidence),
                        "start_index": max(0, i - 2),
                        "end_index": min(len(ohlc_data), i + 3),
                        "bounding_box": self._calculate_bounding_box(ohlc_data, i)
                    })
        
        return patterns
    
    def _ohlc_to_images(self, ohlc_data: pd.DataFrame, window_size: int = 20) -> np.ndarray:
        """Convert OHLC data to image representations for CNN input"""
        # This would typically involve creating candlestick chart images
        # For now, we'll create a simplified numerical representation
        images = []
        
        for i in range(window_size, len(ohlc_data)):
            window = ohlc_data.iloc[i-window_size:i]
            
            # Normalize the data
            min_price = window[['open', 'high', 'low', 'close']].min().min()
            max_price = window[['open', 'high', 'low', 'close']].max().max()
            
            if max_price > min_price:
                normalized = (window[['open', 'high', 'low', 'close']] - min_price) / (max_price - min_price)
            else:
                normalized = window[['open', 'high', 'low', 'close']] * 0
            
            # Create a 20x4 image (simplified representation)
            image = normalized.values
            images.append(image)
        
        return np.array(images)
    
    def _calculate_bounding_box(self, ohlc_data: pd.DataFrame, index: int) -> Dict[str, float]:
        """Calculate bounding box for detected pattern"""
        window = ohlc_data.iloc[max(0, index-2):min(len(ohlc_data), index+3)]
        return {
            "x_min": float(index - 2),
            "x_max": float(index + 2),
            "y_min": float(window[['low']].min().min()),
            "y_max": float(window[['high']].max().max())
        }
    
    def _mock_pattern_detection(self, ohlc_data: pd.DataFrame, confidence_threshold: float) -> List[Dict]:
        """Mock pattern detection for development"""
        patterns = []
        
        # Generate some mock patterns
        for i in range(5, len(ohlc_data), 20):
            if np.random.random() > 0.7:  # 30% chance of pattern
                pattern_type = np.random.choice(self.pattern_classes)
                confidence = np.random.uniform(confidence_threshold, 1.0)
                
                patterns.append({
                    "pattern_type": pattern_type,
                    "confidence": confidence,
                    "start_index": max(0, i - 2),
                    "end_index": min(len(ohlc_data), i + 3),
                    "bounding_box": self._calculate_bounding_box(ohlc_data, i)
                })
        
        return patterns


class SequenceAnalysisLSTM:
    """LSTM/GRU model for sequential price movement analysis"""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or settings.lstm_model_path
        self.model = None
        self.sequence_length = 60  # 60 periods lookback
        self.load_model()
    
    def load_model(self):
        """Load the trained LSTM model"""
        if TENSORFLOW_AVAILABLE and Path(self.model_path).exists():
            try:
                self.model = keras.models.load_model(self.model_path)
                logging.info(f"LSTM model loaded from {self.model_path}")
            except Exception as e:
                logging.error(f"Failed to load LSTM model: {e}")
                self.model = self._create_mock_model()
        else:
            self.model = self._create_mock_model()
    
    def _create_mock_model(self):
        """Create a mock model for development/testing"""
        logging.info("Using mock LSTM model for sequence analysis")
        return "mock_lstm_model"
    
    def analyze_sequence(self, ohlc_data: pd.DataFrame) -> Dict[str, float]:
        """
        Analyze price sequence for trend and momentum patterns
        
        Args:
            ohlc_data: DataFrame with OHLC data
            
        Returns:
            Dictionary with analysis results
        """
        if self.model == "mock_lstm_model":
            return self._mock_sequence_analysis(ohlc_data)
        
        # Prepare sequences for LSTM
        sequences = self._prepare_sequences(ohlc_data)
        
        if len(sequences) == 0:
            return {"trend_direction": 0.0, "momentum": 0.0, "volatility": 0.0}
        
        # Run inference
        predictions = self.model.predict(sequences)
        
        # Process results
        latest_prediction = predictions[-1]
        
        return {
            "trend_direction": float(latest_prediction[0]),  # -1 to 1 (bearish to bullish)
            "momentum": float(latest_prediction[1]),         # 0 to 1 (weak to strong)
            "volatility": float(latest_prediction[2])        # 0 to 1 (low to high)
        }
    
    def _prepare_sequences(self, ohlc_data: pd.DataFrame) -> np.ndarray:
        """Prepare OHLC data for LSTM input"""
        if len(ohlc_data) < self.sequence_length:
            return np.array([])
        
        # Calculate technical features
        features = self._calculate_features(ohlc_data)
        
        # Create sequences
        sequences = []
        for i in range(self.sequence_length, len(features)):
            sequences.append(features[i-self.sequence_length:i])
        
        return np.array(sequences)
    
    def _calculate_features(self, ohlc_data: pd.DataFrame) -> np.ndarray:
        """Calculate features for LSTM input"""
        df = ohlc_data.copy()
        
        # Price-based features
        df['returns'] = df['close'].pct_change()
        df['high_low_ratio'] = df['high'] / df['low']
        df['close_open_ratio'] = df['close'] / df['open']
        
        # Moving averages
        df['sma_5'] = df['close'].rolling(5).mean()
        df['sma_20'] = df['close'].rolling(20).mean()
        df['price_sma5_ratio'] = df['close'] / df['sma_5']
        df['price_sma20_ratio'] = df['close'] / df['sma_20']
        
        # Volatility
        df['volatility'] = df['returns'].rolling(20).std()
        
        # Volume features (if available)
        if 'volume' in df.columns:
            df['volume_sma'] = df['volume'].rolling(20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_sma']
        else:
            df['volume_ratio'] = 1.0
        
        # Select features for model
        feature_columns = [
            'returns', 'high_low_ratio', 'close_open_ratio',
            'price_sma5_ratio', 'price_sma20_ratio', 'volatility', 'volume_ratio'
        ]
        
        features = df[feature_columns].fillna(0).values
        return features
    
    def _mock_sequence_analysis(self, ohlc_data: pd.DataFrame) -> Dict[str, float]:
        """Mock sequence analysis for development"""
        # Simple mock analysis based on recent price action
        if len(ohlc_data) < 5:
            return {"trend_direction": 0.0, "momentum": 0.0, "volatility": 0.0}
        
        recent_data = ohlc_data.tail(5)
        
        # Trend direction: positive if recent close > earlier close
        trend = (recent_data['close'].iloc[-1] - recent_data['close'].iloc[0]) / recent_data['close'].iloc[0]
        trend_direction = np.tanh(trend * 10)  # Normalize to -1, 1
        
        # Momentum: based on recent price changes
        momentum = abs(trend) * 2
        momentum = min(momentum, 1.0)
        
        # Volatility: based on high-low range
        volatility = (recent_data['high'] - recent_data['low']).mean() / recent_data['close'].mean()
        volatility = min(volatility, 1.0)
        
        return {
            "trend_direction": float(trend_direction),
            "momentum": float(momentum),
            "volatility": float(volatility)
        }


class PatternRecognitionEngine:
    """Main pattern recognition engine combining CNN and LSTM models"""
    
    def __init__(self):
        self.cnn_model = CandlestickPatternCNN()
        self.lstm_model = SequenceAnalysisLSTM()
    
    def analyze_patterns(self, ohlc_data: pd.DataFrame, use_cnn: bool = True, 
                        use_lstm: bool = True, confidence_threshold: float = 0.7) -> Dict:
        """
        Comprehensive pattern analysis using both CNN and LSTM models
        
        Args:
            ohlc_data: DataFrame with OHLC data
            use_cnn: Whether to use CNN for pattern detection
            use_lstm: Whether to use LSTM for sequence analysis
            confidence_threshold: Minimum confidence for pattern detection
            
        Returns:
            Complete analysis results
        """
        results = {
            "detected_patterns": [],
            "sequence_analysis": {},
            "overall_confidence": 0.0
        }
        
        if use_cnn:
            results["detected_patterns"] = self.cnn_model.detect_patterns(
                ohlc_data, confidence_threshold
            )
        
        if use_lstm:
            results["sequence_analysis"] = self.lstm_model.analyze_sequence(ohlc_data)
        
        # Calculate overall confidence
        if results["detected_patterns"]:
            pattern_confidences = [p["confidence"] for p in results["detected_patterns"]]
            avg_pattern_confidence = np.mean(pattern_confidences)
        else:
            avg_pattern_confidence = 0.0
        
        sequence_confidence = results["sequence_analysis"].get("momentum", 0.0)
        results["overall_confidence"] = (avg_pattern_confidence + sequence_confidence) / 2
        
        return results