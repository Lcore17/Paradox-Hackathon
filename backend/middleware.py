import json
import time
from typing import Callable
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import redis.asyncio as redis
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

class SecurityMonitoringMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.redis_client = redis.from_url(REDIS_URL)

    async def dispatch(self, request: Request, call_next: Callable):
        start_time = time.time()

        # Capture basic request details
        request_data = {
            "method": request.method,
            "path": request.url.path,
            "timestamp": start_time,
            "client_ip": request.client.host if request.client else "unknown",
            "user_agent": request.headers.get("user-agent", "unknown"),
            "token": request.headers.get("authorization", "none"),
            "query_params": dict(request.query_params)
        }

        # Handle body reading
        try:
            body = await request.body()
            request_data["payload"] = body.decode("utf-8") if body else ""
        except Exception:
            request_data["payload"] = ""

        # Make the body available for the actual route handlers
        async def receive():
            return {"type": "http.request", "body": body}
        request._receive = receive

        # Let the request pass through to get the response
        response = await call_next(request)

        # Add response info
        request_data["status_code"] = response.status_code
        request_data["processing_time"] = time.time() - start_time

        # Push to Redis Stream asynchronously
        await self.redis_client.xadd("api_traffic_stream", {"data": json.dumps(request_data)})

        return response
