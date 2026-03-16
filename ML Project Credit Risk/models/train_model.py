import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

def train_and_save_model():
    # Load data
    try:
        df = pd.read_csv('C:\ML Project Credit Risk\data\customer_data.csv')
    except FileNotFoundError:
        print("Data file not found. Please run scripts/generate_data.py first.")
        return

    # Select features and target
    feature_cols = [
        'MONTHLY_INCOME', 
        'EXISTING_EMIS', 
        'EMPLOYMENT_YEARS', 
        'CREDIT_CARD_UTILIZATION', 
        'LATE_PAYMENT_HISTORY'
    ]
    target_col = 'DEFAULT_STATUS'
    
    X = df[feature_cols]
    y = df[target_col]
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train Random Forest Classifier
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = rf_model.predict(X_test)
    print("Model Accuracy:", accuracy_score(y_test, y_pred))
    print("\nClassification Report:\n", classification_report(y_test, y_pred))
    
    # Save Model and Feature Columns
    joblib.dump(rf_model, 'C:/ML Project Credit Risk/models/credit_model.pkl')
    joblib.dump(feature_cols, 'C:/ML Project Credit Risk/models/feature_cols.pkl')
    print("Model and features saved to 'models/'")

if __name__ == "__main__":
    train_and_save_model()
