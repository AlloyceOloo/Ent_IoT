# Enterprise IoT Platform with M-PESA Payment Trigger

## Overview

This project is a full-stack IoT platform demonstrating:

- Real-time device telemetry (GPS coordinates, speed, temperature)  
- Storage of telemetry data in a SQLite database via a FastAPI backend  
- Triggering M-PESA sandbox C2B payments from the IoT platform  
- Integration with Node-RED dashboards for live visualization and automation  
- MQTT communication using a local Mosquitto broker  

It is designed for testing, prototyping, and learning IoT + fintech integration.

---

## Requirements

- Python 3.10+  
- Node.js & Node-RED  
- Docker & Docker Compose  
- Python packages from `requirements.txt`  

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/enterprise-iot-platform.git
cd enterprise-iot-platform
```

### 2. Setup FastAPI Backend

```bash
cd cloud-api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Setup Mosquitto MQTT Broker

```bash
cd ../mosquitto
docker-compose up --build -d
```

### 4. Start Node-RED

```bash
node-red
```

### 5. Run Device Simulator

```bash
cd ../device-simulator
source venv/bin/activate
python gps_simulator.py
```

---

## Node-RED Flow Overview

- **Telemetry Flow:** `MQTT In → Function Node (adds headers) → HTTP Request → Debug Node`  
- **M-PESA Flow:** `Inject Node (trigger payment) → Function Node (sets payload + headers) → HTTP Request → Debug Node`  

**Notes:**  
- Update `msg.headers.Authorization` with a valid JWT token from `/login`  
- JWT token expires in 1 hour

---

## Security

- JWT-based authentication for all endpoints  
- M-PESA payments run in sandbox mode only — no real money transactions  
- `.gitignore` ensures local DB, logs, and secrets are not uploaded

