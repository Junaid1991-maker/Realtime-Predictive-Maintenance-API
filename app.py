import time
import json
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from collections import deque, defaultdict
import pandas as pd
import config # Import our custom config file

# Set up logging
logging.basicConfig(level=logging.INFO)

# --- Flask Initialization ---
app = Flask(__name__)
CORS(app) # Enable CORS for development/testing

# --- Data Store ---
# This dictionary will hold the rolling history (deque) for each asset.
# Example structure: { "PUMP-001": deque([data1, data2, ...]), "PIPELINE-A-SEG2": deque([...]) }
asset_history = defaultdict(lambda: deque(maxlen=int(config.ROLLING_WINDOW_SECONDS / 2))) 
# maxlen is set based on a 2-second interval defined in test_sensor_data.py

# --- Data Engineering & Feature Creation ---

def create_features(asset_id):
    """
    Transforms the raw sensor history (deque) into meaningful features for prediction.
    This simulates a core Data Engineering pipeline step.
    """
    
    # 1. Convert deque to DataFrame for easy rolling window calculations
    if not asset_history[asset_id]:
        return None # No data yet

    # Note: We must convert timestamp strings back to numeric for math operations
    df = pd.DataFrame(list(asset_history[asset_id]))
    df['timestamp_numeric'] = pd.to_numeric(df['timestamp'])

    # --- Feature 1: Current Aggregates (Mean and Max over the window) ---
    
    # Calculate Mean Vibration and Max Temperature over the entire window
    mean_vibration = df['vibration_g'].mean()
    max_temperature = df['temperature_c'].max()
    max_pressure = df['pressure_psi'].max()
    
    # --- Feature 2: Rate of Change (for Anomaly Detection) ---
    
    # Calculate the total elapsed time in the window
    time_span = df['timestamp_numeric'].iloc[-1] - df['timestamp_numeric'].iloc[0]
    
    # Calculate the difference between the most recent reading and the oldest reading
    temp_change = df['temperature_c'].iloc[-1] - df['temperature_c'].iloc[0]
    vib_change = df['vibration_g'].iloc[-1] - df['vibration_g'].iloc[0]

    # Calculate rate of change (change per time unit)
    temp_roc = temp_change / time_span if time_span > 0 else 0
    vib_roc = vib_change / time_span if time_span > 0 else 0
    
    # --- Final Feature Set ---
    features = {
        "mean_vibration": mean_vibration,
        "max_temperature": max_temperature,
        "max_pressure": max_pressure,
        "recent_temperature": df['temperature_c'].iloc[-1],
        "recent_vibration": df['vibration_g'].iloc[-1],
        "recent_pressure": df['pressure_psi'].iloc[-1],
        "temp_rate_of_change": temp_roc,
        "vib_rate_of_change": vib_roc,
        "data_points_count": len(df)
    }
    
    return features


# --- Predictive Logic (Rule-Based Model) ---

def predict_failure(asset_id, features):
    """
    Applies complex rules and feature weights to determine the probability of failure.
    (This is where an actual ML model, like a trained Random Forest, would plug in.)
    """
    
    # Get asset-specific thresholds from config
    thresholds = config.ASSET_THRESHOLDS.get(asset_id, {})
    weights = config.FACTOR_WEIGHTS
    
    if not features or not thresholds:
        return 0.0, "Low", "Awaiting sufficient data to establish baseline."

    probability = 0.0
    alerts = []
    
    # Rule 1: Temperature Critical Exceedance (High weight)
    if features["max_temperature"] > thresholds.get("temp_critical", 100):
        probability += weights["temp_exceedance"]
        alerts.append("Max temperature breach detected.")

    # Rule 2: Vibration Spike (Medium-High weight)
    if features["mean_vibration"] > thresholds.get("vibration_critical", 4.0):
        probability += weights["vibration_spike"]
        alerts.append("Sustained high vibration levels detected.")
        
    # Rule 3: Pressure Instability (Medium weight)
    if features["recent_pressure"] > thresholds.get("pressure_critical", 1000):
        probability += weights["pressure_instability"]
        alerts.append("Recent pressure reading is critically high.")
        
    # Rule 4: High Rate of Change (Predictive weight)
    # Check if the rate of change is high based on config thresholds
    if abs(features["temp_rate_of_change"]) > config.TEMPERATURE_CHANGE_THRESHOLD:
        probability += weights["rate_of_change_temp"]
        alerts.append("High rate of temperature increase detected (thermal runaway risk).")

    if abs(features["vib_rate_of_change"]) > config.VIBRATION_CHANGE_THRESHOLD:
        probability += weights["rate_of_change_vib"]
        alerts.append("Rapid increase in vibration rate detected (impending mechanical failure).")
        
    # Rule 5: Asset Age (Simple check for PUMP-001)
    if asset_id == "PUMP-001" and thresholds.get("age_warning_years", 0) > 5:
        probability += weights["age_risk"] * 0.5 # Add half the age weight if it's over 8 years
        alerts.append("Asset is old, increasing overall baseline risk.")


    # --- Classification ---
    
    probability = min(probability, 1.0) # Cap probability at 1.0
    
    if probability >= 0.8:
        severity = "CRITICAL"
        action = f"IMMEDIATE SHUTDOWN & INSPECTION. Failure probability: {probability:.2f}. Root Causes: {', '.join(alerts)}"
    elif probability >= config.HIGH_RISK_PROBABILITY_THRESHOLD: # Default 0.6
        severity = "HIGH"
        action = f"URGENT MAINTENANCE SCHEDULING. Elevated risk detected ({probability:.2f}). Primary Alerts: {', '.join(alerts)}"
    elif probability >= 0.3:
        severity = "MEDIUM"
        action = f"CONTINUOUS MONITORING. Probability is elevated ({probability:.2f}). Secondary Alerts: {', '.join(alerts)}"
    else:
        severity = "LOW"
        action = "Nominal operation. Continue routine monitoring."
        
    return probability, severity, action

# --- API Endpoint ---

@app.route('/api/sensor_data', methods=['POST'])
def receive_sensor_data():
    """
    Endpoint to receive real-time sensor data.
    """
    
    # 1. Data Ingestion
    data = request.get_json(silent=True)
    if not data or 'asset_id' not in data:
        return jsonify({"error": "Invalid data payload"}), 400
        
    asset_id = data['asset_id']
    
    # Convert incoming data to a consistent float type for calculations
    try:
        new_reading = {
            "timestamp": time.time(), # Use server time for consistency
            "temperature_c": float(data.get('temperature_c', 0)),
            "vibration_g": float(data.get('vibration_g', 0)),
            "pressure_psi": float(data.get('pressure_psi', 0)),
        }
    except ValueError:
        return jsonify({"error": "Invalid numeric sensor values"}), 400

    # 2. Data Storage (Rolling Window)
    asset_history[asset_id].append(new_reading)
    
    # 3. Data Engineering & Feature Creation
    features = create_features(asset_id)

    # 4. Prediction
    if features and len(asset_history[asset_id]) == asset_history[asset_id].maxlen:
        # Only run prediction once the rolling window is full
        probability, severity, action = predict_failure(asset_id, features)
        
        response = {
            "asset_id": asset_id,
            "timestamp": new_reading['timestamp'],
            "status": "Prediction Complete",
            "failure_probability": probability,
            "severity": severity,
            "action_plan": action,
            "features_used": features # Show the engineered features
        }
    else:
        # If the window is still filling up
        required_readings = asset_history[asset_id].maxlen
        current_readings = len(asset_history[asset_id])
        
        response = {
            "asset_id": asset_id,
            "timestamp": new_reading['timestamp'],
            "status": "Data Buffering",
            "message": f"Buffering data... {current_readings}/{required_readings} points needed for feature creation.",
            "severity": "LOW"
        }

    logging.info(f"[{asset_id}] Severity: {response['severity']} | Status: {response['status']}")
    
    return jsonify(response)


# --- Execution ---
if __name__ == '__main__':
    # Using '0.0.0.0' makes the server externally accessible (important for testing)
    app.run(debug=True, host=config.API_HOST, port=config.API_PORT)