# Apache Kafka Operations Guide

## Overview
Apache Kafka is a distributed event streaming platform for high-performance data pipelines,
streaming analytics, data integration, and mission-critical applications.

## Core Concepts
- **Topic**: Category/feed name to which messages are published.
- **Partition**: Topics are split into partitions for parallelism.
- **Producer**: Application that publishes messages to topics.
- **Consumer**: Application that subscribes and reads messages.
- **Consumer Group**: Group of consumers that share topic consumption.
- **Broker**: Kafka server that stores and serves data.
- **Offset**: Position of a message within a partition.

## Producer Example (Python)
```python
from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers=['kafka:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

producer.send('my-topic', {'key': 'value', 'event': 'user_action'})
producer.flush()
```

## Consumer Example (Python)
```python
from kafka import KafkaConsumer
import json

consumer = KafkaConsumer(
    'my-topic',
    bootstrap_servers=['kafka:9092'],
    group_id='my-consumer-group',
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    auto_offset_reset='earliest',
)

for message in consumer:
    process(message.value)
```

## Common Operations
```bash
# List topics
kafka-topics.sh --list --bootstrap-server kafka:9092

# Create topic
kafka-topics.sh --create --topic my-topic --partitions 3 --replication-factor 2 --bootstrap-server kafka:9092

# Describe topic
kafka-topics.sh --describe --topic my-topic --bootstrap-server kafka:9092

# Consumer group lag
kafka-consumer-groups.sh --describe --group my-group --bootstrap-server kafka:9092
```

## Troubleshooting
### High consumer lag
- Increase consumer instances in the consumer group
- Increase partition count
- Optimize consumer processing logic

### Messages not consumed
- Check consumer group offset
- Verify topic name and bootstrap server
- Check consumer group is not paused

### Replication issues
- Check broker health
- Verify replication factor vs available brokers
- Check ISR (In-Sync Replicas) count
