# Enterprise IoT Platform — Industrial Fleet Commander

A full-stack industrial IoT telemetry platform featuring **Mosquitto MQTT**, real-time sensor stream ingestion, autonomous AI predictive maintenance, and an interactive glass-matrix web cockpit.

[![Live Production Cockpit](https://img.shields.io/badge/Live_Cockpit-alloyce.duckdns.org%2Fiot--platform-a855f7?style=for-the-badge&logo=google-chrome&logoColor=white)](https://alloyce.duckdns.org/iot-platform)

## 🌐 Live Web System & AI Agent Swarm

The system is deployed live on **Oracle Cloud Always Free (ARM64)** under the unified ecosystem endpoint:
- **Interactive Cockpit**: [https://alloyce.duckdns.org/iot-platform](https://alloyce.duckdns.org/iot-platform)
- **Flagship Ecosystem Hub**: [https://alloyce.duckdns.org](https://alloyce.duckdns.org)
- **Guided Voice Walkthrough**: Built-in human-sounding narrated tour walking viewers through MQTT broker streaming, harmonic vibration analysis, bearing degradation simulation, and automated ERP work orders.

### Autonomous AI Agent Swarm (Groq LLaMA 3.3)
- **Fleet Sentinel Prime** — Master Industrial IoT AI Orchestrator coordinating fleet telemetry.
- **Telemetry Anomaly Detector** — Evaluates multi-variate vibration (Hz), temperature (°C), and RPM metrics to detect abnormal mechanical harmonics.
- **Predictive Maintenance Engine** — Estimates Remaining Useful Life (RUL) and flags critical equipment failure windows before catastrophic breakdowns.
- **ERP Work-Order Dispatcher** — Formulates maintenance work orders with parts procurement lists and required technician certifications.
- **Human-in-the-Loop Safety Gate** — Plant manager authorization gate before throttling equipment or dispatching emergency crews.

### n8n Workflow Automation
Includes exportable production n8n workflow definition in [`workflows/iot-predictive-maintenance.json`](workflows/iot-predictive-maintenance.json):
```
MQTT Sensor Stream Webhook -> Groq Predictive Maintenance Agent -> RUL Filter -> Dispatch SAP Work Order
```

## Overview

This project is a full-stack IoT platform demonstrating:

- Real-time device telemetry (vibration, speed, temperature, power)  
- Storage of telemetry data in a database via a FastAPI backend  
- Industrial asset monitoring with predictive maintenance workflows  
- Integration with n8n dashboards for live visualization and automation  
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

