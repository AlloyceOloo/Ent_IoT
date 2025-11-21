from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import base64
import requests
import time


import requests

# ---------- FastAPI App ----------
app = FastAPI(title="Enterprise IoT Cloud API")


# ---------- Security Settings ----------
SECRET_KEY = "supersecretlocalkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECONDS = 3600

pwd_context = CryptContext(
    schemes=["bcrypt"],
    bcrypt__ident="2b",
    deprecated="auto"
)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# ---------- Database Setup ----------
engine = create_engine("sqlite:///iot.db")
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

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

# ---------- IoT Telemetry Model ----------
class TelemetryPayload(BaseModel):
    device_id: str
    timestamp: int
    latitude: float
    longitude: float
    speed: int
    temperature: float

# ---------- Authentication ----------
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

# ---------- API Endpoints ----------
@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if not authenticate_user(form_data.username, form_data.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = create_access_token(form_data.username)
    return {"access_token": token, "token_type": "bearer"}

@app.post("/telemetry", dependencies=[Depends(get_current_user)])
async def receive_telemetry(payload: TelemetryPayload):
    db = SessionLocal()
    record = Telemetry(**payload.dict())
    db.add(record)
    db.commit()
    return {"status": "success", "data": payload}

@app.get("/telemetry/latest", dependencies=[Depends(get_current_user)])
async def get_latest():
    db = SessionLocal()
    data = db.query(Telemetry).order_by(Telemetry.id.desc()).first()
    return data

# ---------- M-PESA Sandbox C2B Config ----------
MPESA_CONSUMER_KEY = "cDu5glQs0Ada1rBGWbKsF84AyAtMoICfEKsNo6J4wRlCMCWd"
MPESA_CONSUMER_SECRET = "H1XKKusmExT3tmAPaAYd4ozoVNTaOWG9KmzOVRZwDgqCkAKWlYN0TDXxBAqk6ggD"
MPESA_C2B_SANDBOX_URL = "https://sandbox.safaricom.co.ke"

# ---------- Helper Functions ----------
def get_access_token():
    """Get access token from M-PESA sandbox"""
    url = f"{MPESA_C2B_SANDBOX_URL}/oauth/v1/generate?grant_type=client_credentials"
    response = requests.get(url, auth=(MPESA_CONSUMER_KEY, MPESA_CONSUMER_SECRET))
    response.raise_for_status()
    return response.json().get("access_token")


def c2b_simulate_payment(phone_number: str, amount: float, bill_ref="IoTPayment"):
    """
    Simulate a Customer-to-Business payment in the Sandbox
    """
    token = get_access_token()
    payload = {
        "ShortCode": "600000",                  # Default sandbox shortcode
        "CommandID": "CustomerPayBillOnline",
        "Amount": amount,
        "Msisdn": phone_number,
        "BillRefNumber": bill_ref
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    url = f"{MPESA_C2B_SANDBOX_URL}/mpesa/c2b/v1/simulate"
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    return response.json()


# ---------- FastAPI Endpoint ----------
@app.post("/mpesa/pay", dependencies=[Depends(get_current_user)])
async def mpesa_pay(phone_number: str, amount: float):
    """
    Trigger a sandbox C2B payment
    """
    try:
        result = c2b_simulate_payment(phone_number, amount)
        return {"status": "success", "data": result}
    except requests.HTTPError as e:
        return {"status": "error", "detail": str(e), "response": e.response.text}
