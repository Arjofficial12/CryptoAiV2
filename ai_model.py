import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from config import AI_CONFIG

class AIModel:
    def __init__(self):
        self.model = None
        self.features = []
        self.model_path = "models/"
        
        # Create models directory if not exists
        os.makedirs(self.model_path, exist_ok=True)
    
    def prepare_target(self, df, horizon=5, threshold=0.001):
        """Prepare target variable for prediction"""
        # Calculate future price movement
        future_return = (df['close'].shift(-horizon) / df['close'] - 1)
        
        # Create binary target: 1 if price goes up, 0 if down
        target = (future_return > threshold).astype(int)
        
        return target
    
    def create_features_target(self, df, symbol):
        """Create features and target for ML model"""
        try:
            # Prepare target
            target = self.prepare_target(df, 
                                       horizon=AI_CONFIG['prediction_horizon'],
                                       threshold=0.001)
            
            # Get feature columns (exclude price and time columns)
            exclude_cols = ['time', 'open', 'high', 'low', 'close', 'tick_volume', 'spread', 'real_volume']
            feature_columns = [col for col in df.columns if col not in exclude_cols]
            
            # Remove columns with too many NaN values
            valid_columns = []
            for col in feature_columns:
                if df[col].isna().sum() / len(df) < 0.1:  # Less than 10% NaN
                    valid_columns.append(col)
            
            self.features = valid_columns
            
            # Remove rows with NaN values
            X = df[valid_columns]
            y = target
            
            # Remove rows where target is NaN
            valid_indices = ~y.isna()
            X = X[valid_indices]
            y = y[valid_indices]
            
            return X, y
            
        except Exception as e:
            print(f"Error creating features/target: {e}")
            return None, None
    
    def train_model(self, X, y, symbol):
        """Train the AI model"""
        try:
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, 
                test_size=AI_CONFIG['test_size'], 
                shuffle=False,  # Important for time series
                random_state=42
            )
            
            # Create and train model
            self.model = RandomForestClassifier(
                n_estimators=AI_CONFIG['n_estimators'],
                max_depth=15,
                min_samples_split=10,
                min_samples_leaf=5,
                random_state=42,
                n_jobs=-1
            )
            
            self.model.fit(X_train, y_train)
            
            # Evaluate model
            train_score = self.model.score(X_train, y_train)
            test_score = self.model.score(X_test, y_test)
            
            print(f"{symbol} - Model Training Results:")
            print(f"  Training Accuracy: {train_score:.4f}")
            print(f"  Testing Accuracy: {test_score:.4f}")
            
            # Feature importance
            feature_importance = pd.DataFrame({
                'feature': self.features,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            print("\nTop 10 Feature Importance:")
            print(feature_importance.head(10))
            
            # Save model
            self.save_model(symbol)
            
            return test_score
            
        except Exception as e:
            print(f"Error training model: {e}")
            return 0
    
    def predict(self, X_current):
        """Make prediction on current data"""
        try:
            if self.model is None:
                return None, 0
            
            # Ensure we have the same features as training
            missing_features = set(self.features) - set(X_current.columns)
            if missing_features:
                print(f"Missing features: {missing_features}")
                return None, 0
            
            # Select only the features used in training
            X = X_current[self.features]
            
            # Check for NaN values
            if X.isna().any().any():
                print("NaN values in features")
                return None, 0
            
            # Make prediction
            prediction = self.model.predict(X)[0]
            probability = self.model.predict_proba(X)[0]
            
            confidence = probability[prediction]
            
            return prediction, confidence
            
        except Exception as e:
            print(f"Error making prediction: {e}")
            return None, 0
    
    def save_model(self, symbol):
        """Save trained model to file"""
        try:
            filename = f"{self.model_path}{symbol}_model.pkl"
            joblib.dump({
                'model': self.model,
                'features': self.features
            }, filename)
            print(f"Model saved: {filename}")
        except Exception as e:
            print(f"Error saving model: {e}")
    
    def load_model(self, symbol):
        """Load trained model from file"""
        try:
            filename = f"{self.model_path}{symbol}_model.pkl"
            if os.path.exists(filename):
                loaded = joblib.load(filename)
                self.model = loaded['model']
                self.features = loaded['features']
                print(f"Model loaded: {filename}")
                return True
            return False
        except Exception as e:
            print(f"Error loading model: {e}")
            return False