# config.py

# --- API Configuration ---
API_HOST = '0.0.0.0'
API_PORT = 5000

# --- Data Engineering Parameters ---
# Time window for rolling aggregations (in seconds)
ROLLING_WINDOW_SECONDS = 300 # 5 minutes

# Thresholds for feature creation (e.g., for 'rate of change')
# If temperature changes more than 5.0 C over the window, it's a high rate of change
TEMPERATURE_CHANGE_THRESHOLD = 5.0 
# If vibration changes more than 0.5 G-force over the window, it's a high rate of change
VIBRATION_CHANGE_THRESHOLD = 0.5   

# --- Asset Definitions and Initial Failure Thresholds ---
# Define critical assets and their base failure thresholds for simple rules
ASSET_THRESHOLDS = {
    "PUMP-001": {
        "type": "Deep-Sea Pump",
        "temp_critical": 90,    # Max operating temperature (Celsius)
        "vibration_critical": 3.0, # Max vibration level (G-force)
        "pressure_critical": 800, # Max operating pressure (PSI)
        "age_warning_years": 8  # Age after which pump needs closer monitoring
    },
    "PIPELINE-A-SEG2": {
        "type": "Pipeline Segment",
        "temp_critical": 70,
        "pressure_critical": 1200, # Max operating pressure (PSI)
        "flow_rate_deviation": 0.15, # 15% deviation from expected flow
        "corrosion_indicator_critical": 0.8 # Scale 0-1
    },
    "VALVE-H7": {
        "type": "Control Valve",
        "temp_critical": 110,
        "vibration_critical": 2.5,
        "position_deviation": 0.05 # 5% deviation from target position
    }
}

# --- Predictive Model Parameters (for Rule-Based Model) ---
# Weights for different factors in determining overall failure probability
FACTOR_WEIGHTS = {
    "temp_exceedance": 0.3,
    "vibration_spike": 0.25,
    "pressure_instability": 0.2,
    "flow_deviation": 0.15,
    "corrosion_risk": 0.3,
    "age_risk": 0.1,
    "rate_of_change_temp": 0.15,
    "rate_of_change_vib": 0.15,
}

# Overall probability threshold for classifying "High Risk"
HIGH_RISK_PROBABILITY_THRESHOLD = 0.6