import json
import logging
import time
from typing import Dict, Any, List
from models.risk_scoring import risk_model

logger = logging.getLogger(__name__)

class ResponseAgent:
    def __init__(self, redis_client):
        self.redis = redis_client

    async def mitigate(self, req: Dict[str, Any], threats: List[str], cascading_risk: List[str]):
        ip = req.get("client_ip")
        path = req.get("path")

        # 1. Action taken (Simulated firewall/WAF block)
        action_taken = "ALERT_ONLY"

        if "SQL_INJECTION" in threats or "DDOS_ATTACK" in threats:
            # Block the IP in Redis
            await self.redis.set(f"blocked_ip:{ip}", "1", ex=3600)  # Block for 1 hour
            await self.redis.incr("stat_blocked")
            action_taken = "IP_BLOCKED"

        # 2. Update Risk Score for the Endpoint
        # Let's say we track total attacks per endpoint
        attacks_key = f"attacks_on:{path}"
        attack_count = await self.redis.incr(attacks_key)

        # Determine parameters for Risk Model
        # (simulating sensitivity and auth based on path string)
        sensitivity = 9 if "payment" in path or "auth" in path else 3
        auth_required = "token" in req and req["token"] != "none"
        anomalies = len(threats)

        new_risk_score = risk_model.predict_score(attack_count, sensitivity, auth_required, anomalies)
        await self.redis.hset("api_risk_scores", path, str(new_risk_score))

        # 3. Generate Security Report
        prevention_tips = self._get_prevention_tips(threats)

        report = {
            "attack_type": ", ".join(threats),
            "target_api": path,
            "source_ip": ip,
            "timestamp": time.time(),
            "detection_methods": "AI Ensemble Models",
            "action_taken": action_taken,
            "cascading_risk": cascading_risk,
            "recommended_prevention": prevention_tips,
            "payload_snippet": req.get("payload", "")[:100]
        }

        # Push report to dashboard alerts list
        await self.redis.lpush("recent_alerts", json.dumps(report))
        await self.redis.ltrim("recent_alerts", 0, 99) # Keep latest 100

        logger.warning(f"Threat Mitigated: {action_taken} against {ip} for {threats}")

    def _get_prevention_tips(self, threats: List[str]) -> List[str]:
        tips = []
        if "SQL_INJECTION" in threats:
            tips.extend(["Use prepared SQL statements", "Validate input parameters"])
        if "DDOS_ATTACK" in threats:
            tips.extend(["Implement rate limiting", "Deploy DDoS protection layer (e.g. Cloudflare)"])
        if "SHADOW_API_DISCOVERED" in threats:
            tips.extend(["Update API documentation", "Restrict internal routes via API Gateway"])
        if not tips:
            tips.append("Review access logs and monitor activity")
        return tips
