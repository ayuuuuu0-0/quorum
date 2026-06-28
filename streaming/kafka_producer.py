import json
import logging
from typing import Any, Dict, Optional
from kafka import KafkaProducer
from core.config import settings

logger = logging.getLogger(__name__)

class TrajectoryProducer:
    """TrajectoryProducer publishes agent decisions/actions to a Kafka topic."""

    def __init__(self, bootstrap_servers: Optional[str] = None, topic: Optional[str] = None):
        self.bootstrap_servers = bootstrap_servers or settings.KAFKA_BROKER
        self.topic = topic or settings.KAFKA_TOPIC
        self._producer: Optional[KafkaProducer] = None

    def get_producer(self) -> Optional[KafkaProducer]:
        """Lazy initialization of the KafkaProducer with error protection."""
        if self._producer is None:
            try:
                self._producer = KafkaProducer(
                    bootstrap_servers=self.bootstrap_servers,
                    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                    request_timeout_ms=5000,
                    max_block_ms=5000
                )
            except Exception as e:
                logger.warning(f"Could not connect to Kafka at {self.bootstrap_servers}: {e}")
                self._producer = None
        return self._producer

    def publish_event(self, event_type: str, data: Dict[str, Any]) -> bool:
        """Publish a trajectory log event to the Kafka topic."""
        producer = self.get_producer()
        if not producer:
            logger.warning("Kafka producer not active. Skipping event publish.")
            return False
            
        payload = {
            "event_type": event_type,
            "data": data
        }
        try:
            future = producer.send(self.topic, value=payload)
            # Optionally block for confirmation in dev environment
            future.get(timeout=2)
            return True
        except Exception as e:
            logger.error(f"Failed to publish event to Kafka: {e}")
            return False

    def close(self) -> None:
        if self._producer is not None:
            try:
                self._producer.close(timeout=2)
            except Exception:
                pass
            self._producer = None
