import pandas as pd
import numpy as np
import os

# Set random seed for reproducibility
np.random.seed(42)

# Parameters
n_samples = 1000
contamination = 0.05
n_anomalies = int(n_samples * contamination)

# Normal data generation
voltage = np.random.normal(3.3, 0.1, n_samples)
temperature = np.random.normal(30, 2, n_samples)
vibration = np.random.normal(0.1, 0.02, n_samples)
current = np.random.normal(1.5, 0.15, n_samples)

# Add anomalies (spikes or drops)
anomaly_indices = np.random.choice(n_samples, n_anomalies, replace=False)

# Voltage spikes
voltage[anomaly_indices[:n_anomalies//2]] += np.random.uniform(0.5, 1.0, n_anomalies//2)
# Temperature spikes (overheating)
temperature[anomaly_indices[n_anomalies//2:]] += np.random.uniform(15, 30, n_anomalies - n_anomalies//2)
# Vibration spikes
vibration[anomaly_indices] += np.random.uniform(0.3, 0.8, n_anomalies)

# Create DataFrame
df = pd.DataFrame({
    'voltage': voltage,
    'temperature': temperature,
    'vibration': vibration,
    'current': current
})

# Add label (for research paper evaluation)
df['is_anomaly'] = 0
df.loc[anomaly_indices, 'is_anomaly'] = 1

# Ensure folder exists
os.makedirs("c:/Users/siris/OneDrive/Desktop/predictive-maintenance/dataset", exist_ok=True)

# Save to CSV
output_path = "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/dataset/sensor_data_large.csv"
df.to_csv(output_path, index=False)

print(f"Generated {n_samples} samples with {n_anomalies} anomalies.")
print(f"Dataset saved to: {output_path}")
