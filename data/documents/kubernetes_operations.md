# Kubernetes Operations Guide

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
