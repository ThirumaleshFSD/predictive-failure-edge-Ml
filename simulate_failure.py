import requests
import json
import time

# Configuration
SERVER_URL = "http://localhost:5000/predict"
USER_EMAIL = "sirisampadha939184@gmail.com"

def test_failure_notification():
    """
    Simulates a hardware failure (High Temp, High Vibration) 
    to trigger the ML prediction AND the Email alert.
    """
    
    # 1. Create failing sensor data (Anomalous)
    failure_data = {
        "voltage": 2.1,         # Low voltage
        "temperature": 75.5,    # Overheating!
        "vibration": 0.95,      # Heavy shaking
        "current": 4.5,         # High current draw
        "email": USER_EMAIL,
        "device_id": "TEST_FAIL_SIMULATOR",
        "timestamp": int(time.time() * 1000)
    }

    print("--- STARTING FAILURE SIMULATION ---")
    print(f"Sending Anomalous Data to Server: {failure_data}\n")

    try:
        response = requests.post(SERVER_URL, json=failure_data)
        
        if response.status_code == 200:
            result = response.json()
            print("--- SERVER RESPONSE RECEIVED ---")
            print(f"Status: {result.get('status')}")
            print(f"Health Score: {result.get('performance_analysis', {}).get('health_score_pct')}%")
            print(f"Prediction: {result.get('prediction')} (1 means Anomaly/Failure)")
            
            if result.get('prediction') == 1:
                print("\n--- EMAIL TRIGGERED! ---")
                print(f"Check the server logs to see the 'Email Sent Successfully' message.")
                print(f"Also check your inbox: {USER_EMAIL}")
            else:
                print("\nSIMULATION FAILED to trigger anomaly. Check model sensitivity.")
        else:
            print(f"--- SERVER ERROR: {response.status_code} ---")
            print(response.text)

    except Exception as e:
        print(f"--- CONNECTION FAILED ---")
        print(f"Error: {e}")
        print("Make sure your Flask server is running in another terminal!")

if __name__ == "__main__":
    test_failure_notification()
