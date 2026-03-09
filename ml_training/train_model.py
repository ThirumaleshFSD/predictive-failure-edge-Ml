import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
import joblib
import os

# Load the enhanced dataset
df = pd.read_csv("c:/Users/siris/OneDrive/Desktop/predictive-maintenance/dataset/sensor_data_large.csv")

# Select features (voltage, temperature, vibration, current)
features = ['voltage', 'temperature', 'vibration', 'current']
X = df[features]
y_true = df['is_anomaly'] # for evaluation only

# Scaler (Important for distance-based calculations if used later, and for consistency)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Create and Train Isolation Forest
print("Training Isolation Forest...")
model = IsolationForest(contamination=0.05, random_state=42)
model.fit(X_scaled)

# Get predictions (1 for inliers, -1 for outliers)
y_pred_sklearn = model.predict(X_scaled)
# Map: Sklearn's outlier (-1) is our anomaly (1), inlier (1) is our normal (0)
y_pred = [1 if val == -1 else 0 for val in y_pred_sklearn]

# Evaluation (CRITICAL for paper publishing)
print("\nEvaluation Results for Anomaly Detection:")
print(classification_report(y_true, y_pred))
print("Confusion Matrix:")
cm = confusion_matrix(y_true, y_pred)
print(cm)

# Save model and artifacts
os.makedirs("c:/Users/siris/OneDrive/Desktop/predictive-maintenance/ml_model", exist_ok=True)
joblib.dump(model, "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/ml_model/failure_model.pkl")
joblib.dump(scaler, "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/ml_model/scaler.pkl")
joblib.dump(features, "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/ml_model/features.pkl")
print("\nNew model, scaler and features saved to ml_model/")