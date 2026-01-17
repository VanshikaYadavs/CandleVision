import tensorflow as tf
import numpy as np

class LSTMPricePrediction:
    def __init__(self, model_path):
        self.model_path = model_path
        self.model = self._load_model()

    def _load_model(self):
        try:
            model = tf.keras.models.load_model(self.model_path)
            return model
        except Exception as e:
            raise RuntimeError(f"Failed to load LSTM model: {e}")

    def predict_prices(self, input_data):
        try:
            input_data = np.array(input_data).reshape((-1, 50, 1))  # Example shape
            predictions = self.model.predict(input_data)
            return predictions
        except Exception as e:
            raise RuntimeError(f"Failed to predict prices: {e}")