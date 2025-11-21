import json
import time
import random
import paho.mqtt.client as mqtt

BROKER = "localhost"
TOPIC = "iot/vehicle/telemetry"

device_id = "VEHICLE-001"

def generate_telemetry():
    return {
        "device_id": device_id,
        "timestamp": int(time.time()),
        "latitude": round(random.uniform(-1.286389, -1.300000), 6),  # Nairobi coordinates
        "longitude": round(random.uniform(36.817223, 36.830000), 6),
        "speed": random.randint(20, 120),
        "temperature": round(random.uniform(25.0, 40.0), 2)
    }

client = mqtt.Client()
client.connect(BROKER, 1883, 60)

print("Starting GPS simulator...")

while True:
    data = generate_telemetry()
    payload = json.dumps(data)
    client.publish(TOPIC, payload)
    print("Published:", payload)
    time.sleep(5)
