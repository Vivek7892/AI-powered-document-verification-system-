import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from typing import Dict, Tuple

class FraudDetectionModel:
    
    def __init__(self, model_path: str = "models/fraud_classifier.pkl"):
        self.model_path = model_path
        self.model = None
        self.feature_names = [
            'tampering_score',
            'ocr_confidence',
            'invalid_fields_count',
            'mismatch_flags'
        ]
    
    def generate_synthetic_dataset(self, n_samples: int = 1000) -> Tuple[np.ndarray, np.ndarray]:
        """Generate synthetic training dataset"""
        np.random.seed(42)
        
        # Legitimate documents (60%)
        n_legitimate = int(n_samples * 0.6)
        legitimate_data = np.array([
            np.random.uniform(0.0, 0.3, n_legitimate),
            np.random.uniform(0.7, 1.0, n_legitimate),
            np.random.randint(0, 2, n_legitimate),
            np.random.randint(0, 2, n_legitimate)
        ]).T
        legitimate_labels = np.zeros(n_legitimate)
        
        # Fraudulent documents (40%)
        n_fraud = n_samples - n_legitimate
        fraud_data = np.array([
            np.random.uniform(0.4, 1.0, n_fraud),
            np.random.uniform(0.2, 0.7, n_fraud),
            np.random.randint(2, 8, n_fraud),
            np.random.randint(2, 6, n_fraud)
        ]).T
        fraud_labels = np.ones(n_fraud)
        
        X = np.vstack([legitimate_data, fraud_data])
        y = np.hstack([legitimate_labels, fraud_labels])
        
        indices = np.random.permutation(len(X))
        return X[indices], y[indices]
    
    def train_model(self, n_samples: int = 1000):
        """Train the fraud detection model"""
        print("Generating synthetic dataset...")
        X, y = self.generate_synthetic_dataset(n_samples)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        print(f"Training samples: {len(X_train)}")
        print(f"Testing samples: {len(X_test)}")
        
        print("\nTraining Random Forest Classifier...")
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X_train, y_train)
        
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nModel trained successfully!")
        print(f"Accuracy: {accuracy:.3f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))
        
        print("\nFeature Importance:")
        for name, importance in zip(self.feature_names, self.model.feature_importances_):
            print(f"  {name}: {importance:.3f}")
        
        self.save_model()
        return accuracy
    
    def save_model(self):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.model, self.model_path)
        print(f"\nModel saved to: {self.model_path}")
    
    def load_model(self):
        """Load trained model from disk"""
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            print(f"Model loaded from: {self.model_path}")
            return True
        else:
            print(f"Model not found at: {self.model_path}")
            return False
    
    def predict_fraud(self, features: Dict[str, float]) -> Dict:
        """Predict fraud probability for a document"""
        if self.model is None:
            if not self.load_model():
                raise Exception("Model not trained. Run train_model() first.")
        
        X = np.array([[
            features.get('tampering_score', 0.0),
            features.get('ocr_confidence', 1.0),
            features.get('invalid_fields_count', 0),
            features.get('mismatch_flags', 0)
        ]])
        
        prediction = self.model.predict(X)[0]
        probability = self.model.predict_proba(X)[0]
        
        fraud_probability = probability[1]
        
        if fraud_probability > 0.7:
            risk_level = "high"
        elif fraud_probability > 0.4:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        return {
            "is_fraud": bool(prediction),
            "fraud_probability": round(float(fraud_probability), 3),
            "legitimate_probability": round(float(probability[0]), 3),
            "risk_level": risk_level,
            "confidence": round(max(fraud_probability, probability[0]), 3),
            "features_used": features
        }

if __name__ == "__main__":
    model = FraudDetectionModel()
    model.train_model(n_samples=2000)
    
    print("\n" + "="*60)
    print("TESTING PREDICTIONS")
    print("="*60)
    
    tests = [
        ("Legitimate", {'tampering_score': 0.15, 'ocr_confidence': 0.92, 'invalid_fields_count': 0, 'mismatch_flags': 0}),
        ("Fraudulent", {'tampering_score': 0.78, 'ocr_confidence': 0.45, 'invalid_fields_count': 5, 'mismatch_flags': 3}),
        ("Borderline", {'tampering_score': 0.35, 'ocr_confidence': 0.68, 'invalid_fields_count': 2, 'mismatch_flags': 1})
    ]
    
    for name, features in tests:
        print(f"\n{name} Document:")
        result = model.predict_fraud(features)
        print(f"  Fraud: {result['is_fraud']}")
        print(f"  Probability: {result['fraud_probability']}")
        print(f"  Risk Level: {result['risk_level']}")
