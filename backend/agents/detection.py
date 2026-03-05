import json
import logging
import asyncio
from typing import Dict, Any, List

from models.sql_injection import sql_model
from models.ddos import ddos_model
from models.geolocation import geo_model
from models.shadow_api import shadow_api_model
from models.time_based import time_based_model
from models.dependency import dependency_model

from agents.response import ResponseAgent

logger = logging.getLogger(__name__)

class DetectionAgent:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.response_agent = ResponseAgent(self.redis)

    async def analyze(self, req: Dict[str, Any]) -> List[str]:
        threats = []
        path = req.get("path", "")
        payload = req.get("payload", "")
        ip = req.get("client_ip", "")
        method = req.get("method", "")

        # Only process API requests (skip internal/dashboard)
        if not path.startswith("/api/"):
            return threats

        # 1. SQL Injection Detection
        # Check payload and query parameters
        all_text = payload + " " + json.dumps(req.get("query_params", {}))
        if sql_model.predict(all_text):
            threats.append("SQL_INJECTION")

        # 2. DDoS / Flooding Detection
        # Increment request count for this IP in a 60-second window
        key = f"rate_limit:{ip}"
        count = await self.redis.incr(key)
        if count == 1:
            await self.redis.expire(key, 60)

        if ddos_model.predict(count):
            threats.append("DDOS_ATTACK")

        # 3. Geolocation Threat
        # Simulation: For IP starting with "10." or "192.", consider normal (India coordinates)
        # For public IPs, randomly test anomalous coordinates
        lat, lon = 20.0, 77.0  # Default normal
        if ip == "8.8.8.8" or ip == "attacker_ip": # Simulation triggers
            lat, lon = 48.0, 14.0 # Anomalous (Europe)

        if geo_model.predict(lat, lon):
            threats.append("GEOLOCATION_ANOMALY")

        # 4. Shadow API Discovery
        if shadow_api_model.predict(path):
            threats.append("SHADOW_API_DISCOVERED")

        # 5. Time-Based Stealth Attacks
        # Store timestamp per IP
        ts_key = f"timestamps:{ip}"
        await self.redis.rpush(ts_key, str(req.get("timestamp")))
        # Keep only last 5
        await self.redis.ltrim(ts_key, -5, -1)
        timestamps = await self.redis.lrange(ts_key, 0, -1)
        ts_floats = [float(t) for t in timestamps]

        if time_based_model.predict(ts_floats):
            threats.append("STEALTH_ATTACK")

        # --- Aggregation and Response ---
        if threats:
            await self.redis.incr("stat_suspicious")

            # Check Dependency Attack Risk if a key component is targeted
            cascading_risk = dependency_model.predict_risk_propagation(path)

            # Trigger Response Agent
            await self.response_agent.mitigate(req, threats, cascading_risk)

        return threats
