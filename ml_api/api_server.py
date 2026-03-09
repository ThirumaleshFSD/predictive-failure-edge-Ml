from flask import Flask, request, jsonify, render_template_string
import pandas as pd
import smtplib
from email.message import EmailMessage
import os
import joblib
import numpy as np
import logging

app = Flask(__name__)
# Enable logging
logging.basicConfig(level=logging.DEBUG)

# --- CONFIGURATION ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "sirisampadha939184@gmail.com"
SENDER_PASSWORD = "Sampath@1206"

# File paths
MODEL_PATH = "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/ml_model/failure_model.pkl"
FEATURES_PATH = "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/ml_model/features.pkl"
SCALER_PATH = "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/ml_model/scaler.pkl"
DATA_LOG_PATH = "c:/Users/siris/OneDrive/Desktop/predictive-maintenance/dataset/sensor_data_history.csv"

# Global indicators
model = None
features_list = []
scaler = None
latest_telemetry = {
    "voltage": 0, "temperature": 0, "vibration": 0, "current": 0,
    "health_score": 100, "status": "Waiting for Data...", "is_anomaly": False
}

def load_artifacts():
    global model, features_list, scaler
    try:
        if os.path.exists(MODEL_PATH):
            model = joblib.load(MODEL_PATH)
            features_list = joblib.load(FEATURES_PATH)
            scaler = joblib.load(SCALER_PATH)
            print("AI Models and Scalers Loaded Successfully!")
        else:
            print(f"ERROR: Model file not found. Please train the model first.")
    except Exception as e:
        print(f"Error loading models: {e}")

load_artifacts()

def send_alert_email(target_email, message_body):
    try:
        msg = EmailMessage()
        msg.set_content(message_body)
        msg['Subject'] = "CRITICAL: Electronic Device Failure Prediction Alert"
        msg['From'] = SENDER_EMAIL
        msg['To'] = target_email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        print("Real Email Sent Successfully!")
    except Exception as e:
        print(f"Failed to send real email: {e}")

import threading

def send_async_email(target_email, health_score, data):
    """Sends the alert email in a background thread to keep the API 'Real-Time'."""
    try:
        msg = EmailMessage()
        msg['Subject'] = "🚨 [REAL-TIME ALERT] Device Failure Predicted"
        msg['From'] = SENDER_EMAIL
        msg['To'] = target_email
        
        body = f"""
        PREDICTIVE MAINTENANCE SYSTEM ALERT
        -----------------------------------
        CRITICAL FAILURE RISK DETECTED
        
        System Health: {health_score:.1f}%
        
        Live Telemetry:
        - Voltage: {data.get('voltage')}V
        - Temperature: {data.get('temperature')}°C
        - Vibration: {data.get('vibration')}M/s²
        - Current: {data.get('current')}A
        
        Recommended Action: CHECK HARDWARE IMMEDIATELY
        Device ID: {data.get('device_id', 'Unknown')}
        Timestamp: {data.get('timestamp', 'N/A')}
        """
        msg.set_content(body)

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        print(f"✅ Real-Time API Alert sent to {target_email}")
    except Exception as e:
        print(f"❌ Real-Time Notification Failed: {e}")

def log_data_to_csv(data, prediction, health_score):
    file_exists = os.path.isfile(DATA_LOG_PATH)
    try:
        log_entry = data.copy()
        log_entry['prediction'] = prediction
        log_entry['health_score'] = health_score
        df = pd.DataFrame([log_entry])
        df.to_csv(DATA_LOG_PATH, mode='a', index=False, header=not file_exists)
    except Exception as e:
        print(f"Failed to log data: {e}")

@app.route("/", methods=["GET"])
def home():
    # A beautiful Dashboard UI
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Predictive Maintenance</title>
        <meta http-equiv="refresh" content="2">
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; color: white; display: flex; flex-direction: column; align-items: center; padding: 40px; }
            .container { max-width: 900px; width: 100%; border-radius: 20px; background: #1e293b; padding: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
            h1 { color: #38bdf8; text-align: center; margin-bottom: 30px; }
            .health-section { text-align: center; margin-bottom: 40px; }
            .health-bar { width: 100%; height: 30px; background: #334155; border-radius: 15px; overflow: hidden; margin-top: 10px; border: 2px solid #475569; }
            .health-fill { height: 100%; transition: width 0.5s ease-in-out; }
            .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 20px; }
            .card { background: #334155; padding: 20px; border-radius: 15px; text-align: center; border-bottom: 4px solid #38bdf8; }
            .card h3 { margin: 0; font-size: 14px; text-transform: uppercase; color: #94a3b8; }
            .card p { font-size: 28px; font-weight: bold; margin: 10px 0 0 0; }
            .status-box { margin-top: 30px; padding: 20px; border-radius: 15px; text-align: center; font-weight: bold; font-size: 20px; }
            .alert { background: #ef4444; color: white; animation: blinker 1.5s linear infinite; }
            .normal { background: #10b981; color: white; }
            @keyframes blinker { 50% { opacity: 0.5; } }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Hardware Performance Analytics</h1>
            <div class="health-section">
                <h2>System Health Score: {{ telemetry.health_score }}%</h2>
                <div class="health-bar">
                    <div class="health-fill" style="width: {{ telemetry.health_score }}%; background: {% if telemetry.health_score > 70 %}#10b981{% elif telemetry.health_score > 40 %}#f59e0b{% else %}#ef4444{% endif %};"></div>
                </div>
            </div>
            <div class="stats-grid">
                <div class="card"><h3>Voltage</h3><p>{{ telemetry.voltage }}V</p></div>
                <div class="card"><h3>Temperature</h3><p>{{ telemetry.temperature }}°C</p></div>
                <div class="card"><h3>Vibration</h3><p>{{ telemetry.vibration }}M/s²</p></div>
                <div class="card"><h3>Current</h3><p>{{ telemetry.current }}A</p></div>
            </div>
            <div class="status-box {% if telemetry.is_anomaly %}alert{% else %}normal{% endif %}">
                STATUS: {{ telemetry.status }}
            </div>
            <p style="text-align:center; color: #94a3b8; margin-top: 20px;">AI Status: Model Loaded & Monitoring Active</p>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_template, telemetry=latest_telemetry)

@app.route("/predict", methods=["POST"])
def predict():
    global latest_telemetry
    if model is None:
        return jsonify({"error": "Model not loaded"}), 500
    try:
        data = request.get_json()
        
        # 1. Feature Extraction
        input_data = []
        for feat in features_list:
            if feat not in data:
                return jsonify({"error": f"Missing sensor data: {feat}"}), 400
            input_data.append(float(data[feat]))

        # 2. Prediction with Scaler
        features_np = np.array([input_data])
        features_scaled = scaler.transform(features_np)
        
        # Binary prediction (1 = normal, -1 = anomaly)
        prediction = model.predict(features_scaled)
        
        # 3. Performance Analysis (Health Score)
        # Isolation Forest decision_function returns a score in range ~[-0.5, 0.5]
        # We transform it to a 0-100% Health Score
        decision_score = model.decision_function(features_scaled)[0]
        # Inliers have positive scores. Let's normalize it.
        # Approx: 0.2 score -> 100% health, -0.2 score -> 0% health
        health_score = float(np.clip((decision_score + 0.2) / 0.4 * 100, 0, 100))

        # Determine Result
        is_anomaly = prediction[0] == -1
        status = "Anomaly Detected (Failure Risk)" if is_anomaly else "Normal Performance"

        # Update latest telemetry for the UI
        latest_telemetry = {
            "voltage": round(float(data.get('voltage', 0)), 2),
            "temperature": round(float(data.get('temperature', 0)), 2),
            "vibration": round(float(data.get('vibration', 0)), 3),
            "current": round(float(data.get('current', 0)), 2),
            "health_score": round(health_score, 1),
            "status": "ANOMALY DETECTED" if is_anomaly else "NORMAL PERFORMANCE",
            "is_anomaly": is_anomaly
        }

        # 4. DATA LOGGING (CONNECTING DATA AUTOMATICALLY)
        log_data_to_csv(data, 1 if is_anomaly else 0, health_score)

        # 5. Notification Logic
        user_contact = data.get("email") 
        if is_anomaly and user_contact:
            # Trigger real-time asynchronous email API
            email_thread = threading.Thread(target=send_async_email, args=(user_contact, health_score, data))
            email_thread.start()

        return jsonify({
            "prediction": 1 if is_anomaly else 0,
            "status": "Anomaly Detected" if is_anomaly else "Normal",
            "health_score": round(health_score, 1),
            "performance_analysis": {
                "health_score_pct": round(health_score, 2),
                "stability": "Low" if is_anomaly else "High"
            }
        })

    except Exception as e:
        app.logger.error(f"Prediction error: {str(e)}")
        return jsonify({"error": f"Invalid Data: {str(e)}"}), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
