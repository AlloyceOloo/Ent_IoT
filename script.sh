#!/bin/bash
set -e
# start mosquitto
cd "$(dirname "$0")/mosquitto"
docker-compose up -d
# start api
cd ../cloud-api
source venv/bin/activate
nohup uvicorn main:app --reload --host 0.0.0.0 --port 8000 > uvicorn.log 2>&1 &
# start node-red (optional)
# node-red & disown
echo "Started mosquitto and FastAPI (uvicorn). Check logs (uvicorn.log) and Node-RED (if running)."
