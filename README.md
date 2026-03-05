# Autonomous AI API Security Monitoring System

An AI-driven system that continuously analyzes API traffic and detects malicious behavior such as SQL injection, DDoS attacks, abnormal location access, hidden APIs, slow stealth attacks, and multi-service attack propagation.

## Features

1. **Real-Time API Traffic Monitoring:** Captures and analyzes all API requests using streaming processing.
2. **SQL Injection Detection:** Random Forest classification model.
3. **DDoS / API Flooding Detection:** Isolation Forest anomaly detection.
4. **Geolocation Threat Detection:** K-Means clustering.
5. **API Risk Scoring System:** Logistic Regression risk scoring model.
6. **Shadow API Discovery:** Unsupervised clustering to detect unknown endpoints.
7. **Time-Based Attack Pattern Detection:** LSTM time-series model.
8. **API Dependency Attack Detection:** Graph-based dependency analysis.
9. **Real-Time Security Dashboard:** Modern React-based SOC dashboard.
10. **Autonomous Threat Response (Agentic AI):** Multiple intelligent agents responding to threats.

## Architecture

- **Backend:** Python FastAPI
- **AI/ML:** Scikit-learn, PyTorch/TensorFlow (simulated with standard ML libraries for ease)
- **Database:** MongoDB (logs), Redis (real-time data/streams)
- **Frontend:** React.js, Tailwind CSS, Chart.js
- **Deployment:** Docker

## How to Run

### Prerequisites

- Docker
- Docker Compose

### Running the System

1. Clone the repository and navigate to the project directory.

2. Build and start the containers:
   ```bash
   docker-compose up -d --build
   ```

3. Access the application:
   - **Frontend Dashboard:** http://localhost:5173
   - **Backend API:** http://localhost:8000
   - **Backend API Docs:** http://localhost:8000/docs

### Simulating Traffic & Attacks

To see the system in action, you can run the provided test script to generate normal traffic and simulate attacks:

```bash
# Wait for the backend to be fully up and running first
python3 test_traffic.py
```

### Stopping the System

```bash
docker-compose down
```
