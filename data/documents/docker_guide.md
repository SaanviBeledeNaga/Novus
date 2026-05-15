# Docker Operations Guide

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
