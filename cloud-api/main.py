from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from sqlalchemy import (
    create_engine, Column, Integer, String, Float,
    Boolean, DateTime
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
import requests
import time

# -------------------------------------------------------
# FASTAPI APP
# -------------------------------------------------------
app = FastAPI(title="Enterprise IoT Cloud API")

# -------------------------------------------------------
# SECURITY / AUTH
# -------------------------------------------------------
SECRET_KEY = ""
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECONDS = 3600

pwd_context = CryptContext(
    schemes=["bcrypt"],
    bcrypt__ident="2b",
    deprecated="auto"
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

fake_user = {
    "username": "admin",
    "password": pwd_context.hash("admin123")
}

def authenticate_user(username: str, password: str):
    if username != fake_user["username"]:
        return False
    if not pwd_context.verify(password, fake_user["password"]):
        return False
    return True

def create_access_token(username: str):
    payload = {
        "sub": username,
        "exp": time.time() + ACCESS_TOKEN_EXPIRE_SECONDS
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return data["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# -------------------------------------------------------
# DATABASE
# -------------------------------------------------------
engine = create_engine("sqlite:///iot.db")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# -------------------------------------------------------
# TABLE: DEVICE (New!)
# -------------------------------------------------------
class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True)
    device_id = Column(String, unique=True, index=True)
    is_active = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=True)

# -------------------------------------------------------
# TABLE: TELEMETRY
# -------------------------------------------------------
class Telemetry(Base):
    __tablename__ = "telemetry"
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, index=True)
    timestamp = Column(Integer)
    latitude = Column(Float)
    longitude = Column(Float)
    speed = Column(Integer)
    temperature = Column(Float)

Base.metadata.create_all(engine)

# -------------------------------------------------------
# TELEMETRY MODEL
# -------------------------------------------------------
class TelemetryPayload(BaseModel):
    device_id: str
    timestamp: int
    latitude: float
    longitude: float
    speed: int
    temperature: float

# -------------------------------------------------------
# LOGIN
# -------------------------------------------------------
@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if not authenticate_user(form_data.username, form_data.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = create_access_token(form_data.username)
    return {"access_token": token, "token_type": "bearer"}

# -------------------------------------------------------
# TELEMETRY ENDPOINT (now linked to payment)
# -------------------------------------------------------
@app.post("/telemetry", dependencies=[Depends(get_current_user)])
async def receive_telemetry(payload: TelemetryPayload):
    db = SessionLocal()

    # Check device exists
    device = db.query(Device).filter(Device.device_id == payload.device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not registered")

    # Check subscription
    if not device.is_active or device.expires_at < datetime.utcnow():
        raise HTTPException(status_code=403, detail="Device subscription expired")

    record = Telemetry(**payload.dict())
    db.add(record)
    db.commit()
    return {"status": "success", "data": payload}

@app.get("/telemetry/latest", dependencies=[Depends(get_current_user)])
async def get_latest():
    db = SessionLocal()
    data = db.query(Telemetry).order_by(Telemetry.id.desc()).first()
    return data


# -------------------------------------------------------
# M-PESA C2B CONFIG
# -------------------------------------------------------
MPESA_CONSUMER_KEY = ""
MPESA_CONSUMER_SECRET = ""
MPESA_C2B_SANDBOX_URL = ""

def get_access_token():
    url = f"{MPESA_C2B_SANDBOX_URL}/oauth/v1/generate?grant_type=client_credentials"
    response = requests.get(url, auth=(MPESA_CONSUMER_KEY, MPESA_CONSUMER_SECRET))
    response.raise_for_status()
    return response.json().get("access_token")

def c2b_simulate_payment(phone_number: str, amount: float, bill_ref: str):
    token = get_access_token()
    payload = {
        "ShortCode": "600000",
        "CommandID": "CustomerPayBillOnline",
        "Amount": amount,
        "Msisdn": phone_number,
        "BillRefNumber": bill_ref
    }
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    url = f"{MPESA_C2B_SANDBOX_URL}/mpesa/c2b/v1/simulate"
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    return response.json()


# -------------------------------------------------------
# M-PESA PAYMENT ENDPOINT (TRIGGER)
# -------------------------------------------------------



@app.post("/mpesa/pay", dependencies=[Depends(get_current_user)])
async def mpesa_pay(
    phone_number: str = Query(...),
    amount: float = Query(...),
    device_id: str = Query(...)
):
    """
    User pays → device is activated for 24h
    """
    db = SessionLocal()

    # Ensure device exists, if not create it
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        device = Device(device_id=device_id)
        db.add(device)
        db.commit()

    # Trigger payment
    mpesa_response = c2b_simulate_payment(phone_number, amount, device_id)

    # Activate device for 24 hours
    device.is_active = True
    device.expires_at = datetime.utcnow() + timedelta(hours=24)
    db.commit()

    return {
        "status": "success",
        "mpesa_response": mpesa_response,
        "device_status": {
            "device_id": device_id,
            "active_until": device.expires_at
        }
    }
