import csv
import time
import requests
import json
import logging

# Set up logging for the testing script
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

API_URL = "http://127.0.0.1:5000/api/sensor_data"
SENSOR_DATA_FILE = "sensor_data.csv"
SEND_INTERVAL_SECONDS = 2 # Simulate a sensor reading every 2 seconds

def send_data_to_api(data_row):
    """Sends a single row of sensor data to the Flask API."""
    
    # 1. Clean up the data row
    payload = {
        "asset_id": data_row[0],
        "timestamp_s": float(data_row[1]),
        "temperature_c": float(data_row[2]),
        "vibration_g": float(data_row[3]),
        "pressure_psi": float(data_row[4]),
    }
    
    logging.info(f"Sending data for {payload['asset_id']}...")
    
    # 2. POST request with retry logic
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.post(API_URL, json=payload, timeout=5)
            
            # Check if the API request was successful
            if response.status_code == 200:
                result = response.json()
                
                # Print the key prediction results clearly
                print("\n--- REAL-TIME PREDICTION ---")
                print(f"Asset: {result.get('asset_id')}")
                print(f"Time: {time.strftime('%H:%M:%S', time.localtime(result.get('timestamp')))}")
                print(f"Status: {result.get('status')}")
                print(f"Severity: \033[91m{result.get('severity')}\033[0m") # ANSI red for emphasis
                if 'failure_probability' in result:
                    print(f"Probability: {result['failure_probability']:.2f}")
                print(f"Action: {result.get('action_plan', result.get('message', 'N/A'))}")
                print("----------------------------\n")
                
                return True
            else:
                logging.error(f"API Error ({response.status_code}): {response.text}")
                return False

        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                logging.warning(f"Connection error to API. Retrying in 1 second... (Attempt {attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                logging.error(f"Failed to connect to API after {max_retries} attempts: {e}")
                return False
    return False

def run_simulation():
    """Reads the CSV file and sends data rows sequentially."""
    try:
        with open(SENSOR_DATA_FILE, mode='r', newline='') as file:
            reader = csv.reader(file)
            header = next(reader) # Skip header row
            
            logging.info(f"Starting Predictive Maintenance Simulation. Data Columns: {', '.join(header)}")
            logging.info(f"Sending sensor readings every {SEND_INTERVAL_SECONDS} seconds...")

            for i, row in enumerate(reader):
                logging.info(f"Reading {i + 1}: {row}")
                send_data_to_api(row)
                
                # Pause to simulate the real-time stream interval
                time.sleep(SEND_INTERVAL_SECONDS)

    except FileNotFoundError:
        logging.error(f"Error: Sensor data file '{SENSOR_DATA_FILE}' not found. Please ensure it is in the project directory.")
    except Exception as e:
        logging.error(f"An unexpected error occurred during simulation: {e}")

if __name__ == '__main__':
    run_simulation()