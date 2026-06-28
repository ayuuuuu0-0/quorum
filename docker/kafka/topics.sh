#!/bin/sh

# Wait for Kafka to start up
echo "Waiting for Kafka to be ready..."
# Use kafka-topics tool to create the topic
kafka-topics.sh --bootstrap-server localhost:9092 --create --if-not-exists --topic quorum-trajectories --replication-factor 1 --partitions 1

echo "Kafka topic 'quorum-trajectories' created successfully."
