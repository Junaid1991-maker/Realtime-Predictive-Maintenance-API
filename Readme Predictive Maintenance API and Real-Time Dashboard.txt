Predictive Maintenance API and Real-Time Dashboard

This project demonstrates a complete end-to-end data pipeline for a predictive maintenance system. It monitors simulated industrial assets (PUMP-001 and PIPELINE-A) using a Flask API for feature engineering and a real-time web dashboard for visualization.

The system simulates a scenario where sensor data is streamed, features are calculated over a rolling window (simulating feature engineering), and a machine learning model (simulated via rule-based logic) provides a real-time failure probability and an actionable maintenance plan.

Project Components

File Name

Description

app.py

The Flask API server. Handles incoming sensor data, performs the 5-minute rolling window feature engineering, runs the simulated prediction logic, and determines the severity and action plan.

test_sensor_data.py

The Client/Simulator. Reads data from sensor_data.csv and sends it to the Flask API endpoint (/api/sensor_data) every 2 seconds to simulate a live stream.

sensor_data.csv

The Mock Data Source containing simulated temperature and vibration readings, including an anomalous spike that leads to the critical failure prediction.

dashboard.html

The Live Dashboard (single HTML file). Polls the Flask API every 3 seconds and displays the asset health, failure probability, and action plan in a responsive, color-coded UI.

README.md

This documentation file.

Setup and Installation

Clone the Repository:

git clone [your_repo_url]
cd critical_asset_failure_prediction_api


Install Dependencies:
You need Flask, Pandas (for data processing), and Flask-CORS (to allow the dashboard to communicate with the API).

pip install flask pandas flask-cors


Execution (3 Steps)

This project requires three separate processes running simultaneously.

Step 1: Run the Flask API Server (Terminal 1)

Start the main application. This terminal will log all incoming data points and feature calculation statuses.

py app.py


(Keep this terminal running in the background.)

Step 2: Open the Dashboard (Web Browser)

Open the real-time visualization interface.

Navigate to the directory where you saved the files.

Double-click the dashboard.html file to open it in your web browser (Chrome, Firefox, etc.).

It will initially display "Data Buffering" because it is waiting for 150 data points (a 5-minute rolling window) to calculate the initial features.

Step 3: Start the Data Stream Simulation (Terminal 2)

In a second terminal window, run the script to begin sending data to the API.

py test_sensor_data.py


(This script will run for approximately 5 minutes, feeding data to the API every 2 seconds.)

Final Project Output

Wait approximately 5 minutes for the simulation to complete the data buffering phase. The PUMP-001 card will progress through LOW, MEDIUM, HIGH, and eventually CRITICAL severity, providing a final, actionable recommendation based on the spike in sensor data.

Severity

Color

Failure Probability Threshold

LOW

Green

$P < 0.2$

MEDIUM

Yellow

$0.2 \le P < 0.5$

HIGH

Orange

$0.5 \le P < 0.8$

CRITICAL

Red

$P \ge 0.8$