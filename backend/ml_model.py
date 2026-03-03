import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os


class AnomalyDetector:
    """
    ML-based anomaly detection using Isolation Forest
    Features: delay_hours, unscheduled_stop_hours, rest_stop_duration,
              payment_split_count, payment_delay_days
    """
    
    def __init__(self, contamination=0.15):
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = [
            'delay_hours',
            'unscheduled_stop_hours',
            'rest_stop_duration',
            'payment_split_count',
            'payment_delay_days'
        ]
    
    def generate_training_data(self, n_samples=500):
        """
        Generate simulated training dataset with normal and anomalous patterns
        """
        np.random.seed(42)
        
        # Normal operations (85% of data)
        n_normal = int(n_samples * 0.85)
        normal_data = {
            'delay_hours': np.random.normal(2, 1, n_normal).clip(0, 10),
            'unscheduled_stop_hours': np.random.normal(0.5, 0.3, n_normal).clip(0, 3),
            'rest_stop_duration': np.random.normal(1.5, 0.5, n_normal).clip(0.5, 4),
            'payment_split_count': np.random.randint(1, 3, n_normal),
            'payment_delay_days': np.random.normal(0, 0.5, n_normal).clip(0, 2)
        }
        
        # Anomalous operations (15% of data)
        n_anomaly = n_samples - n_normal
        anomaly_data = {
            'delay_hours': np.random.uniform(15, 50, n_anomaly),
            'unscheduled_stop_hours': np.random.uniform(5, 20, n_anomaly),
            'rest_stop_duration': np.random.uniform(6, 15, n_anomaly),
            'payment_split_count': np.random.randint(5, 15, n_anomaly),
            'payment_delay_days': np.random.uniform(5, 30, n_anomaly)
        }
        
        # Combine datasets
        training_data = pd.DataFrame({
            feature: np.concatenate([normal_data[feature], anomaly_data[feature]])
            for feature in self.feature_names
        })
        
        return training_data
    
    def train(self, training_data=None):
        """
        Train the Isolation Forest model
        """
        if training_data is None:
            training_data = self.generate_training_data()
        
        # Fit scaler and transform data
        X_scaled = self.scaler.fit_transform(training_data[self.feature_names])
        
        # Train model
        self.model.fit(X_scaled)
        self.is_trained = True
        
        print(f"[OK] Model trained on {len(training_data)} samples")
    
    def predict(self, features: dict) -> dict:
        """
        Predict anomaly for given features
        
        Returns:
            {
                'anomaly_score': float (0-1, higher = more anomalous),
                'anomaly_flag': bool
            }
        """
        if not self.is_trained:
            self.train()
        
        # Prepare feature vector
        feature_vector = np.array([[
            features.get('delay_hours', 0),
            features.get('unscheduled_stop_hours', 0),
            features.get('rest_stop_duration', 0),
            features.get('payment_split_count', 1),
            features.get('payment_delay_days', 0)
        ]])
        
        # Scale features
        feature_scaled = self.scaler.transform(feature_vector)
        
        # Predict
        prediction = self.model.predict(feature_scaled)[0]  # 1 = normal, -1 = anomaly
        anomaly_score_raw = self.model.score_samples(feature_scaled)[0]
        
        # Convert anomaly score to 0-1 range (higher = more anomalous)
        # Isolation Forest scores are negative, more negative = more anomalous
        anomaly_score = 1 / (1 + np.exp(anomaly_score_raw))  # Sigmoid transformation
        
        return {
            'anomaly_score': round(float(anomaly_score), 3),
            'anomaly_flag': bool(prediction == -1)
        }
    
    def save_model(self, path='backend/models/anomaly_detector.pkl'):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump({'model': self.model, 'scaler': self.scaler}, f)
        print(f"[OK] Model saved to {path}")
    
    def load_model(self, path='backend/models/anomaly_detector.pkl'):
        """Load trained model from disk"""
        if os.path.exists(path):
            with open(path, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.scaler = data['scaler']
                self.is_trained = True
            print(f"[OK] Model loaded from {path}")
        else:
            print(f"[WARNING] Model file not found. Training new model...")
            self.train()


# Initialize global detector instance
anomaly_detector = AnomalyDetector()
