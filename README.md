# Enterprise IoT Platform — Telemetry Ingestion & Predictive Maintenance AI

[![Production Live](https://img.shields.io/badge/Production-Live%20at%20alloyce.duckdns.org%2Fiot-a855f7?style=for-the-badge&logo=caddy)](https://alloyce.duckdns.org/iot)
[![Python 3.12](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python)](https://python.org)
[![MQTT Mosquitto](https://img.shields.io/badge/MQTT-Mosquitto%20v2.0-660066?style=for-the-badge&logo=eclipsemosquitto)](https://mosquitto.org)
[![FFT Spectral](https://img.shields.io/badge/Vibration-FFT%20Frequency%20Domain-0284c7?style=for-the-badge)](https://numpy.org)
[![AI Predictive Sentinel](https://img.shields.io/badge/Predictive%20AI-Groq%20LLaMA%203.3-f55036?style=for-the-badge)](https://groq.com)
[![n8n ERP Dispatch](https://img.shields.io/badge/ERP%20Dispatch-n8n%20Workflows-ea4b71?style=for-the-badge&logo=n8n)](https://n8n.io)

> Industrial IoT edge telemetry ingestion engine handling high-frequency sensor feeds over Mosquitto MQTT. Features Fast Fourier Transform (FFT) harmonic vibration decomposition, autonomous Remaining Useful Life (RUL) estimation via Groq AI, and automated SAP ERP work-order dispatching via n8n.

---

## 1. System Architecture

```mermaid
flowchart TD
    Edge["Industrial Edge Assets (Turbines, Compressors, Robotic Arms)"] -->|MQTT telemetry/fleet/+ QoS 1| Broker["Eclipse Mosquitto MQTT Broker (:1883)"]
    Broker --> Ingest["Python Ingestion Worker Pool"]
    
    subgraph SpectralAnalysis["DSP & Feature Extraction"]
        Ingest --> FFT["FFT Frequency Domain Decomposition (20.48 kHz)"]
        FFT --> Harmonics["Harmonic Sideband Analyzer (1X, 2X, 3X Shaft Orders)"]
    end

    subgraph AISwarm["Autonomous Fleet Sentinel Swarm (Groq LLaMA 3.3)"]
        Harmonics --> Sentinel["Fleet Sentinel Prime"]
        Sentinel --> Detector["Anomaly Detector (Outer Raceway Flaking)"]
        Sentinel --> RUL["Predictive Maintenance (Remaining Useful Life Calculator)"]
        Sentinel --> ERP["ERP Work-Order Dispatcher"]
    end

    subgraph ERPAutomation["n8n Industrial Maintenance Pipeline"]
        ERP --> Gate["Plant Manager Work-Order Approval Gate"]
        Gate -->|Authorized| Dispatch["SAP / ERP Dispatch: Ceramic Bearings & Tech Crew"]
    end
```

---

## 2. Monitored Industrial Asset Classes

| Asset ID | Equipment Type | Primary Telemetry Metrics | Critical Failure Mode |
|---|---|---|---|
| `dev_01` | **Industrial Gas Turbine A1** | Vibration (Hz), Temperature (°C), RPM, Load (kW) | Bearing flaking, outer raceway spalling |
| `dev_02` | **Cooling Tower Compressor 03** | Vibration (Hz), Coolant Temp (°C), Flow Rate | Coolant restriction, valve cavitation |
| `dev_03` | **High-Precision Robotic Arm B** | Tri-axial Vibration, Joint Torque, Thermal Dissipation | Joint backlash, gear teeth pitting |
| `dev_04` | **Grid Substation Step-Down** | Harmonic Distortion, Dielectric Oil Temp, Bus kW | Transformer core saturation, dielectric breakdown |

---

## 3. Fast Fourier Transform (FFT) Vibration Analysis

```mermaid
sequenceDiagram
    autonumber
    participant Turbine as Gas Turbine A1 Sensor
    participant Broker as Mosquitto MQTT
    participant Worker as FFT DSP Worker
    participant AI as Fleet Sentinel (Groq AI)
    actor PlantMgr as Plant Safety Supervisor
    participant ERP as SAP ERP System

    Turbine->>Broker: PUBLISH telemetry/fleet/dev_01 { vib: 8.9 Hz, temp: 112.4°C }
    Broker->>Worker: Consume high-frequency vibration stream
    Worker->>Worker: Compute FFT frequency spectrum & sideband peaks
    Worker->>AI: ALARM: 8.9 Hz fundamental peak detected (Baseline: 1.4 Hz)
    AI->>AI: Calculate Remaining Useful Life (RUL: 26.4 hours before catastrophic cage failure)
    AI->>PlantMgr: Trigger Work Order Approval Gate Modal
    PlantMgr->>AI: Authorize Emergency Maintenance Dispatch
    AI->>ERP: Dispatch Work Order #WO-9021 (Ceramic Bearings Part #TB-8841-A)
    ERP-->>PlantMgr: Technical squad dispatched; load throttled by 50%
```

---

## 4. Live Production Walkthrough

Test live MQTT sensor telemetry, inject mechanical bearing faults, and dispatch ERP work orders in the interactive cockpit at:
👉 **[https://alloyce.duckdns.org/iot](https://alloyce.duckdns.org/iot)**

---

## 5. Repository Structure

```
.
├── edge/
│   ├── mqtt_client.py    # High-throughput MQTT ingestion client
│   ├── dsp_fft.py        # NumPy Fast Fourier Transform frequency analyzer
│   └── fleet_models.py   # Multi-variate asset telemetry schemas
├── workflows/            # n8n SAP/ERP work-order dispatch pipeline JSON
├── config/               # Mosquitto broker configuration
├── Dockerfile            # Containerized edge runtime
└── compose.yaml          # Standalone fleet simulation compose
```
