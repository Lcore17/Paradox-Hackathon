import asyncio
import json
import logging
import os
import redis.asyncio as redis

from agents.detection import DetectionAgent
from agents.response import ResponseAgent
from agents.learning import LearningAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

class MonitoringAgent:
    def __init__(self):
        self.redis = redis.from_url(REDIS_URL)
        self.detection_agent = DetectionAgent(self.redis)
        self.learning_agent = LearningAgent(self.redis)
        self.stream_name = "api_traffic_stream"
        self.group_name = "security_monitors"
        self.consumer_name = "monitor_1"

    async def initialize_stream(self):
        try:
            await self.redis.xgroup_create(self.stream_name, self.group_name, id="0", mkstream=True)
            logger.info("Created Redis Stream Group.")
        except Exception as e:
            if "BUSYGROUP" not in str(e):
                logger.error(f"Error creating stream group: {e}")

    async def listen(self):
        await self.initialize_stream()
        logger.info("Monitoring Agent started listening to API traffic.")

        while True:
            try:
                # Read 10 items at a time
                # redis-py asyncio xreadgroup block parameter works natively
                entries = await self.redis.xreadgroup(
                    self.group_name, self.consumer_name, {self.stream_name: ">"}, count=10, block=2000
                )

                if not entries:
                    await asyncio.sleep(0.1)
                    continue

                for stream, messages in entries:
                    for message_id, message_data in messages:
                        try:
                            # Process message
                            raw_data = message_data.get(b'data')
                            if raw_data:
                                request_data = json.loads(raw_data.decode('utf-8'))

                                # 1. Update total requests counter
                                await self.redis.incr("stat_total_requests")

                                # 2. Pass to Threat Detection Agent
                                threats = await self.detection_agent.analyze(request_data)

                                # 3. Send to Learning Agent for continuous training (simulated)
                                await self.learning_agent.record(request_data, bool(threats))

                                # Acknowledge message
                                await self.redis.xack(self.stream_name, self.group_name, message_id)
                        except Exception as inner_e:
                            logger.error(f"Error processing message {message_id}: {inner_e}")

            except Exception as e:
                logger.error(f"Error reading from stream: {e}")
                await asyncio.sleep(1)

async def start_monitoring():
    agent = MonitoringAgent()
    await agent.listen()
