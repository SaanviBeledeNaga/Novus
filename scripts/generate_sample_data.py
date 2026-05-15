"""
scripts/generate_sample_data.py — Generate synthetic enterprise documents and IT tickets.

Creates:
  - data/documents/*.md  (Kubernetes, Docker, FastAPI, Python, Kafka SOPs)
  - data/tickets/it_tickets.csv (200 synthetic IT support tickets)

Run: python scripts/generate_sample_data.py
"""
import csv
import random
from pathlib import Path

DOCS_DIR = Path("data/documents")
TICKETS_DIR = Path("data/tickets")
DOCS_DIR.mkdir(parents=True, exist_ok=True)
TICKETS_DIR.mkdir(parents=True, exist_ok=True)

DOCUMENTS = {
    "kubernetes_operations.md": """# Kubernetes Operations Guide

## Overview
Kubernetes (K8s) is an open-source container orchestration platform for automating deployment,
scaling, and management of containerized applications.

## Core Concepts
- **Pod**: The smallest deployable unit in Kubernetes, containing one or more containers.
- **Deployment**: Manages a ReplicaSet to ensure a specified number of Pod replicas are running.
- **Service**: An abstract way to expose an application running on a set of Pods as a network service.
- **Namespace**: Provides a mechanism for isolating groups of resources within a single cluster.
- **ConfigMap**: Used to store non-confidential configuration data in key-value pairs.
- **Secret**: Similar to ConfigMap but used for sensitive data like passwords and tokens.

## Restarting a Pod
To restart a specific pod, delete it and let the Deployment controller recreate it:
```bash
kubectl delete pod <pod-name> -n <namespace>
```

To restart all pods in a deployment:
```bash
kubectl rollout restart deployment/<deployment-name> -n <namespace>
```

## Scaling a Deployment
```bash
kubectl scale deployment/<deployment-name> --replicas=3 -n <namespace>
```

## Viewing Logs
```bash
kubectl logs <pod-name> -n <namespace>
kubectl logs <pod-name> -n <namespace> --previous   # Previous container logs
kubectl logs -f <pod-name> -n <namespace>           # Follow/stream logs
```

## Debugging CrashLoopBackOff
1. Check pod events: `kubectl describe pod <pod-name> -n <namespace>`
2. Check logs: `kubectl logs <pod-name> --previous`
3. Common causes: misconfigured environment variables, missing secrets, resource limits exceeded
4. Check resource limits: `kubectl get pod <pod-name> -o yaml | grep -A5 resources`

## Health Checks
Kubernetes uses liveness and readiness probes:
- **Liveness**: Determines if container should be restarted.
- **Readiness**: Determines if container can receive traffic.

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 30
  periodSeconds: 10
readinessProbe:
  httpGet:
    path: /ready
    port: 8080
  initialDelaySeconds: 5
  periodSeconds: 5
```

## Node Management
```bash
kubectl get nodes                          # List all nodes
kubectl describe node <node-name>          # Node details
kubectl cordon <node-name>                 # Mark node unschedulable
kubectl drain <node-name> --ignore-daemonsets  # Evict pods before maintenance
kubectl uncordon <node-name>               # Re-enable scheduling
```

## Persistent Volumes
- **PersistentVolume (PV)**: Cluster-wide storage resource.
- **PersistentVolumeClaim (PVC)**: User request for storage.
- **StorageClass**: Defines the type of storage (SSD, HDD, network).

## Troubleshooting Common Issues
### OOMKilled
Pod is killed due to exceeding memory limit. Increase the memory limit in the pod spec:
```yaml
resources:
  limits:
    memory: "512Mi"
    cpu: "500m"
```

### ImagePullBackOff
Cannot pull the container image. Check:
1. Image name and tag are correct
2. Registry credentials (imagePullSecrets) are configured
3. Network connectivity to the registry
""",

    "docker_guide.md": """# Docker Operations Guide

## Overview
Docker is a platform for developing, shipping, and running applications in containers.
Containers package an application with all its dependencies for consistent environments.

## Core Concepts
- **Image**: Read-only template with instructions for creating a Docker container.
- **Container**: Runnable instance of an image.
- **Dockerfile**: Text file with commands to assemble a Docker image.
- **Registry**: Repository for Docker images (Docker Hub, ECR, GCR).
- **Volume**: Persistent data storage mechanism for containers.
- **Network**: Virtual network allowing container communication.

## Essential Commands

### Images
```bash
docker pull <image>:<tag>              # Pull image from registry
docker build -t <name>:<tag> .         # Build from Dockerfile
docker push <registry>/<image>:<tag>   # Push to registry
docker images                          # List local images
docker rmi <image>                     # Remove image
docker image prune -f                  # Remove unused images
```

### Containers
```bash
docker run -d -p 8080:8080 --name myapp <image>  # Run in background
docker ps                              # List running containers
docker ps -a                           # List all containers
docker stop <container>                # Stop container
docker start <container>               # Start stopped container
docker restart <container>             # Restart container
docker rm <container>                  # Remove container
docker logs <container> -f             # Stream logs
docker exec -it <container> /bin/bash  # Interactive shell
```

## Writing a Production Dockerfile
```dockerfile
# Multi-stage build for Python application
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Docker Compose
```yaml
version: '3.8'
services:
  app:
    build: .
    ports: ["8000:8000"]
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/mydb
    depends_on:
      - db
  db:
    image: postgres:15
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```

## Troubleshooting
### Container keeps restarting
```bash
docker logs <container> --tail 50
docker inspect <container>
```

### Port already in use
```bash
netstat -tulpn | grep <port>
kill -9 <PID>
```

### Disk space issues
```bash
docker system df                    # Show disk usage
docker system prune -a -f           # Remove all unused resources
```
""",

    "fastapi_best_practices.md": """# FastAPI Development Guide

## Overview
FastAPI is a modern, high-performance Python web framework for building APIs.
It is based on standard Python type hints and provides automatic documentation.

## Key Features
- **Fast**: One of the fastest Python frameworks, on par with NodeJS and Go.
- **Automatic docs**: Swagger UI at /docs, ReDoc at /redoc.
- **Type safety**: Full editor support, autocomplete, error checking.
- **Async**: Native async/await support.
- **Validation**: Automatic request/response validation with Pydantic.

## Basic Application Structure
```python
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel

app = FastAPI(title="My API", version="1.0.0")

class Item(BaseModel):
    name: str
    price: float

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/items", response_model=Item)
async def create_item(item: Item):
    return item
```

## Dependency Injection
```python
from fastapi import Depends

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users")
async def get_users(db = Depends(get_db)):
    return db.query(User).all()
```

## Error Handling
```python
from fastapi import HTTPException

@app.get("/item/{item_id}")
async def get_item(item_id: int):
    item = db.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
```

## Background Tasks
```python
from fastapi import BackgroundTasks

def send_email(email: str):
    # Long-running task
    pass

@app.post("/send")
async def send(background_tasks: BackgroundTasks, email: str):
    background_tasks.add_task(send_email, email)
    return {"message": "Email will be sent"}
```

## Middleware
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Performance Tips
1. Use async functions for I/O bound operations
2. Use connection pooling for databases (SQLAlchemy async)
3. Cache expensive computations with lru_cache or Redis
4. Set appropriate response_model to limit data serialization
5. Use streaming responses for large payloads
""",

    "python_sop.md": """# Python Development SOP

## Code Style
- Follow PEP 8 guidelines
- Use Black for auto-formatting: `black .`
- Use isort for imports: `isort .`
- Type hints required for all public functions
- Docstrings required for all classes and public methods

## Virtual Environments
```bash
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\\Scripts\\activate.bat   # Windows
pip install -r requirements.txt
```

## Testing
```bash
pytest tests/ -v
pytest tests/ --cov=src --cov-report=html
```

## Logging Best Practices
```python
import logging
logger = logging.getLogger(__name__)

# Good
logger.info("Processing %d items", count)
logger.error("Failed to connect: %s", exc)

# Bad
print(f"Processing {count} items")
logger.info(f"Processing {count} items")  # f-strings defer evaluation
```

## Exception Handling
```python
# Always catch specific exceptions
try:
    result = risky_operation()
except ValueError as exc:
    logger.error("Invalid value: %s", exc)
    raise
except ConnectionError as exc:
    logger.error("Connection failed: %s", exc)
    raise RuntimeError("Service unavailable") from exc
```

## Performance
- Use generators for large datasets
- Profile with cProfile: `python -m cProfile -s cumtime script.py`
- Use numpy/pandas for numerical operations
- Async I/O for network and disk operations

## Security
- Never hardcode credentials — use environment variables
- Validate all external input with Pydantic or marshmallow
- Use parameterized queries for database operations
- Keep dependencies updated: `pip-audit`
""",

    "kafka_guide.md": """# Apache Kafka Operations Guide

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
""",
}


TICKET_CATEGORIES = ["network", "authentication", "deployment", "database", "performance", "storage", "security", "kubernetes", "docker", "application"]
PRIORITIES = ["low", "medium", "high", "critical"]
STATUSES = ["open", "in_progress", "resolved", "closed"]

TICKET_TEMPLATES = [
    ("Cannot connect to VPN", "network", "User reports VPN connection fails with timeout error.",
     "Reset VPN client configuration and updated routing tables. Cleared DNS cache on client machine."),
    ("Kubernetes pod in CrashLoopBackOff", "kubernetes", "Production pod keeps restarting every 30 seconds.",
     "Found misconfigured environment variable POSTGRES_HOST pointing to wrong endpoint. Updated ConfigMap and restarted deployment."),
    ("Docker image pull fails in CI/CD", "docker", "Pipeline fails at docker pull step with authentication error.",
     "Registry credentials expired. Rotated ECR access keys and updated Jenkins credentials store."),
    ("Database connection pool exhausted", "database", "Application throwing 'connection pool exhausted' errors under load.",
     "Increased max_connections in PostgreSQL config from 100 to 300. Also implemented connection pooling via PgBouncer."),
    ("API latency spike above 5 seconds", "performance", "Users reporting slow API responses during business hours.",
     "Identified N+1 query issue in /users endpoint. Added select_related() and database index on user_id column."),
    ("SSL certificate expired", "security", "HTTPS requests failing with SSL_ERROR_RX_RECORD_TOO_LONG.",
     "Renewed Let's Encrypt certificate using certbot. Set up auto-renewal cron job."),
    ("Disk usage at 95% on app server", "storage", "Monitoring alert for high disk usage on prod-app-01.",
     "Cleaned up old Docker images (docker system prune -a). Archived and compressed log files older than 30 days."),
    ("Password reset emails not delivered", "authentication", "Users not receiving password reset email links.",
     "SMTP relay server IP was blacklisted. Switched to AWS SES and whitelisted sending domain."),
    ("Kafka consumer group lag increasing", "deployment", "Consumer group lag for order-processor growing by 10k/min.",
     "Scaled consumer group from 2 to 8 instances. Lag cleared within 20 minutes."),
    ("FastAPI service 502 Bad Gateway", "application", "Nginx returning 502 for all requests to API service.",
     "Uvicorn process had crashed silently. Added supervisor process manager and health check endpoint. Restarted service."),
]


def generate_tickets(n: int = 200) -> list[dict]:
    import random
    from datetime import datetime, timedelta

    tickets = []
    for i in range(1, n + 1):
        template = random.choice(TICKET_TEMPLATES)
        title, category, desc, resolution = template
        priority = random.choice(PRIORITIES)
        status = random.choice(STATUSES)
        created = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 365))
        resolved = created + timedelta(hours=random.randint(1, 72)) if status in ("resolved", "closed") else None

        tickets.append({
            "ticket_id": f"TKT-{i:04d}",
            "title": f"{title} #{i}",
            "description": desc,
            "category": category,
            "priority": priority,
            "status": status,
            "resolution": resolution if status in ("resolved", "closed") else "",
            "created_at": created.strftime("%Y-%m-%d %H:%M"),
            "resolved_at": resolved.strftime("%Y-%m-%d %H:%M") if resolved else "",
        })
    return tickets


def main():
    # Write documents
    for filename, content in DOCUMENTS.items():
        path = DOCS_DIR / filename
        path.write_text(content, encoding="utf-8")
        print(f"Created: {path}")

    # Write tickets CSV
    tickets = generate_tickets(200)
    csv_path = TICKETS_DIR / "it_tickets.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=tickets[0].keys())
        writer.writeheader()
        writer.writerows(tickets)
    print(f"Created: {csv_path} ({len(tickets)} tickets)")
    print("\nSample data generation complete!")


if __name__ == "__main__":
    main()
