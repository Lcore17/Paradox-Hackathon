import asyncio
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from middleware import SecurityMonitoringMiddleware
from pydantic import BaseModel
import random

app = FastAPI(title="Autonomous AI API Security Monitoring System")

# CORS setup for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom security monitoring middleware
app.add_middleware(SecurityMonitoringMiddleware)

# --- MOCK ROUTES ---

class UserData(BaseModel):
    id: int
    name: str

class PaymentData(BaseModel):
    amount: float
    account_id: str

@app.get("/")
def root():
    return {"message": "API Security Backend Running"}

@app.get("/api/user")
def get_user(id: str = None):
    # Intentional basic implementation to allow SQLi simulation
    if not id:
        return {"error": "Missing user ID"}
    return {"user": f"User details for {id}"}

@app.post("/api/payment")
def process_payment(payment: PaymentData):
    return {"status": "success", "transaction_id": random.randint(1000, 9999)}

@app.get("/api/profile")
def get_profile():
    return {"profile": "User profile data"}

# Shadow API (undocumented, might be discovered by the system)
@app.get("/api/debug", include_in_schema=False)
def debug_info():
    return {"debug": "Sensitive debug info"}

# --- SYSTEM DASHBOARD ROUTES ---
# These routes will be used by the frontend to fetch real-time data

import redis.asyncio as redis
import os
import json

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
redis_client = redis.from_url(REDIS_URL)

@app.get("/dashboard/stats")
async def get_dashboard_stats():
    # In a real app, this would query MongoDB or Redis aggregates
    # For now, we return mock stats that will be updated by the learning/response agents

    total_requests_bytes = await redis_client.get("stat_total_requests")
    total_requests = int(total_requests_bytes) if total_requests_bytes else 0

    suspicious_bytes = await redis_client.get("stat_suspicious")
    suspicious = int(suspicious_bytes) if suspicious_bytes else 0

    blocked_bytes = await redis_client.get("stat_blocked")
    blocked = int(blocked_bytes) if blocked_bytes else 0

    return {
        "total_requests": total_requests,
        "suspicious_requests": suspicious,
        "blocked_attacks": blocked,
    }

@app.get("/dashboard/alerts")
async def get_alerts():
    # Fetch recent alerts from Redis list
    alerts_bytes = await redis_client.lrange("recent_alerts", 0, 9)
    alerts = [json.loads(alert) for alert in alerts_bytes]
    return {"alerts": alerts}

@app.get("/dashboard/risks")
async def get_risk_scores():
    # Fetch current API risk scores
    scores_bytes = await redis_client.hgetall("api_risk_scores")
    scores = {k.decode('utf-8'): float(v) for k, v in scores_bytes.items()}
    return {"risk_scores": scores}

# Initialize startup script for agents
@app.on_event("startup")
async def startup_event():
    # Start the agent processes in the background
    from agents.monitoring import start_monitoring
    # Need to save reference to the task so it doesn't get garbage collected
    app.state.monitor_task = asyncio.create_task(start_monitoring())
