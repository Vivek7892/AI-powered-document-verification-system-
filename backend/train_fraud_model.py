"""
Train Fraud Detection Model
Run: python train_fraud_model.py
"""

import sys
sys.path.append('app')

from models.fraud_model import FraudDetectionModel

if __name__ == "__main__":
    print("=" * 60)
    print("FRAUD DETECTION MODEL TRAINING")
    print("=" * 60)
    
    # Initialize model
    model = FraudDetectionModel()
    
    # Train with 2000 samples
    print("\nTraining model with 2000 synthetic samples...")
    accuracy = model.train_model(n_samples=2000)
    
    print("\n" + "=" * 60)
    print("TESTING MODEL")
    print("=" * 60)
    
    # Test cases
    test_cases = [
        {
            "name": "Legitimate Document",
            "features": {
                'tampering_score': 0.12,
                'ocr_confidence': 0.95,
                'invalid_fields_count': 0,
                'mismatch_flags': 0
            }
        },
        {
            "name": "Suspicious Document",
            "features": {
                'tampering_score': 0.45,
                'ocr_confidence': 0.65,
                'invalid_fields_count': 2,
                'mismatch_flags': 1
            }
        },
        {
            "name": "Fraudulent Document",
            "features": {
                'tampering_score': 0.82,
                'ocr_confidence': 0.38,
                'invalid_fields_count': 6,
                'mismatch_flags': 4
            }
        }
    ]
    
    for test in test_cases:
        print(f"\n{test['name']}:")
        print(f"  Features: {test['features']}")
        result = model.predict_fraud(test['features'])
        print(f"  Fraud: {result['is_fraud']}")
        print(f"  Probability: {result['fraud_probability']:.3f}")
        print(f"  Risk Level: {result['risk_level']}")
    
    print("\n" + "=" * 60)
    print("✅ MODEL TRAINING COMPLETE")
    print("=" * 60)
    print(f"\nModel saved to: {model.model_path}")
    print("You can now use the fraud detection API endpoints!")
