# Flask MongoDB Kubernetes Application

A Python Flask application that connects to MongoDB, deployed on Kubernetes with autoscaling, persistent storage, and authentication.

![Python](https://img.shields.io/badge/Python-3.9-blue)
![Flask](https://img.shields.io/badge/Flask-2.0.2-green)
![MongoDB](https://img.shields.io/badge/MongoDB-latest-brightgreen)
![Kubernetes](https://img.shields.io/badge/Kubernetes-ready-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Architecture](#architecture)
- [Kubernetes Components](#kubernetes-components)
- [Q&A / Cookie Points](#qa--cookie-points)
- [Testing Scenarios](#testing-scenarios)
- [Design Choices](#design-choices)
- [Troubleshooting](#troubleshooting)
- [Author](#author)
- [License](#license)

---

## 🎯 Overview

This project demonstrates deploying a Flask application with MongoDB on Kubernetes, featuring:
- Secure MongoDB authentication
- Horizontal Pod Autoscaling (HPA)
- Persistent data storage
- Health monitoring probes
- Resource management

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| **Flask REST API** | GET/POST endpoints for data operations |
| **MongoDB Integration** | Persistent NoSQL database with authentication |
| **Kubernetes Ready** | Complete K8s manifests for deployment |
| **Autoscaling** | HPA scales from 2-5 replicas based on CPU |
| **Health Checks** | Liveness and readiness probes |
| **Security** | Non-root container, Secrets for credentials |

---

## 📁 Project Structure

```
flask-mongodb-app/
├── app.py                  # Flask application source code
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container image definition
├── .env                    # Local environment variables
├── .dockerignore           # Files excluded from Docker build
├── .gitignore              # Files excluded from Git
├── README.md               # Project documentation (this file)
├── DEPLOYMENT.md           # Kubernetes deployment guide
└── k8s/                    # Kubernetes manifests
    ├── mongo-secret.yaml       # MongoDB credentials
    ├── mongo-pvc.yaml          # Persistent storage claim
    ├── mongo-service.yaml      # MongoDB ClusterIP service
    ├── mongo-statefulset.yaml  # MongoDB StatefulSet
    ├── flask-deployment.yaml   # Flask app Deployment
    ├── flask-service.yaml      # Flask LoadBalancer service
    └── flask-hpa.yaml          # Horizontal Pod Autoscaler
```

---

## 📦 Prerequisites

- **Python** 3.8 or later
- **Docker** Desktop or Docker Engine
- **Minikube** or any Kubernetes cluster
- **kubectl** CLI tool
- **pip** for Python package management

---

## 🚀 Quick Start

### Local Development

```bash
# 1. Clone and navigate
cd flask-mongodb-app

# 2. Create virtual environment
python -m venv venv

# 3. Activate (Windows)
.\venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Start MongoDB (Docker)
docker run -d -p 27017:27017 --name mongodb mongo:latest

# 6. Run Flask app
set FLASK_APP=app.py
flask run
```

### Kubernetes Deployment

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for complete Kubernetes deployment instructions.

---

## 🔌 API Endpoints

| Method | Endpoint | Description | Example |
|--------|----------|-------------|---------|
| GET | `/` | Welcome message with timestamp | `curl http://localhost:5000/` |
| GET | `/health` | Health check (DB connection) | `curl http://localhost:5000/health` |
| GET | `/data` | Retrieve all stored data | `curl http://localhost:5000/data` |
| POST | `/data` | Insert JSON data | `curl -X POST -H "Content-Type: application/json" -d '{"key":"value"}' http://localhost:5000/data` |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Kubernetes Cluster                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐         ┌─────────────────────────────┐   │
│  │  LoadBalancer   │         │       ClusterIP Service     │   │
│  │  flask-service  │         │       mongo-service         │   │
│  │    (port 80)    │         │        (port 27017)         │   │
│  └────────┬────────┘         └──────────────┬──────────────┘   │
│           │                                  │                  │
│           ▼                                  ▼                  │
│  ┌─────────────────┐              ┌──────────────────┐         │
│  │   Deployment    │              │   StatefulSet    │         │
│  │   flask-app     │◄────────────►│     mongodb      │         │
│  │  (2-5 replicas) │   DNS        │   (1 replica)    │         │
│  └────────┬────────┘              └────────┬─────────┘         │
│           │                                 │                   │
│           ▼                                 ▼                   │
│  ┌─────────────────┐              ┌──────────────────┐         │
│  │       HPA       │              │       PVC        │         │
│  │  (CPU @ 70%)    │              │   mongo-pvc      │         │
│  └─────────────────┘              └──────────────────┘         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## ⚙️ Kubernetes Components

| Component | Resource | Purpose |
|-----------|----------|---------|
| Flask App | Deployment | Runs 2+ Flask pod replicas |
| MongoDB | StatefulSet | Single replica with stable identity |
| Flask Exposure | LoadBalancer Service | External access |
| MongoDB Network | ClusterIP (Headless) | Internal-only access |
| Credentials | Secret | Base64 encoded username/password |
| Storage | PVC | 1Gi persistent volume for MongoDB |
| Scaling | HPA | Autoscales Flask at 70% CPU |

---

## ❓ Q&A / Cookie Points

### 1. What are the benefits of using a virtual environment for Python applications?

| Benefit | Explanation |
|---------|-------------|
| **Dependency Isolation** | Each project has its own dependencies, avoiding conflicts between projects |
| **Version Control** | Different projects can use different versions of the same package |
| **Clean System** | Keeps your system Python installation clean and uncluttered |
| **Reproducibility** | `requirements.txt` exactly captures the environment for others |
| **Easy Cleanup** | Delete the `venv` folder to remove all dependencies |

### 2. How does DNS resolution work within the Kubernetes cluster?

Kubernetes uses **CoreDNS** for service discovery:

```
Service Name: mongo-service
Namespace: default

DNS Records Created:
├── mongo-service                           → ClusterIP
├── mongo-service.default                   → ClusterIP
├── mongo-service.default.svc               → ClusterIP
└── mongo-service.default.svc.cluster.local → ClusterIP

For StatefulSet pods:
└── mongodb-0.mongo-service.default.svc.cluster.local → Pod IP
```

**How Flask connects to MongoDB:**
1. Flask uses hostname `mongo-service`
2. CoreDNS resolves to ClusterIP
3. kube-proxy routes traffic to MongoDB pod
4. Connection established with authentication

### 3. What are Resource Requests and Limits?

| Type | Description | Behavior |
|------|-------------|----------|
| **Request** | Guaranteed minimum resources | Kubernetes uses this for scheduling decisions |
| **Limit** | Maximum allowed resources | CPU: throttled; Memory: OOMKilled if exceeded |

**Configuration in this project:**
```yaml
resources:
  requests:
    cpu: "0.2"      # 200 millicores guaranteed
    memory: "250Mi" # 250 MB guaranteed
  limits:
    cpu: "0.5"      # Max 500 millicores
    memory: "500Mi" # Max 500 MB (OOMKill if exceeded)
```

---

## 🧪 Testing Scenarios

### Testing Database Interactions

```powershell
# 1. Insert test data
curl -X POST -H "Content-Type: application/json" -d '{"name":"test","value":123}' http://<EXTERNAL-IP>/data

# 2. Verify data retrieval
curl http://<EXTERNAL-IP>/data

# 3. Check health endpoint
curl http://<EXTERNAL-IP>/health
```

### Testing Autoscaling (HPA)

```powershell
# 1. Install metrics-server (required for HPA)
minikube addons enable metrics-server

# 2. Watch HPA status
kubectl get hpa flask-hpa --watch

# 3. Generate load (in another terminal)
kubectl run load-generator --image=busybox --restart=Never -- /bin/sh -c "while true; do wget -q -O- http://flask-service; done"

# 4. Observe scaling
kubectl get pods -l app=flask-app --watch

# 5. Cleanup load generator
kubectl delete pod load-generator
```

**Expected Results:**
- Initial: 2 replicas (minReplicas)
- Under load: Scales up to 5 replicas (maxReplicas)
- After load: Scales back down to 2 replicas

---

## 🎨 Design Choices

### Why StatefulSet for MongoDB instead of Deployment?
- **Stable Network Identity**: Pod gets predictable name (`mongodb-0`)
- **Stable Storage**: PVC binding persists across pod restarts
- **Ordered Operations**: Proper startup/shutdown sequence

### Why Headless Service for MongoDB?
- Enables direct pod addressing (`mongodb-0.mongo-service`)
- Required for StatefulSet stable network identity
- Simple single-node setup works with either headless or ClusterIP

### Why LoadBalancer for Flask instead of NodePort?
- **Cleaner URL**: Standard port (80) vs random high port
- **Production-like**: Mimics cloud load balancer behavior
- **Minikube support**: `minikube tunnel` exposes LoadBalancer IPs

### Alternatives Considered

| Decision | Chosen | Alternative | Why Not |
|----------|--------|-------------|---------|
| DB Resource | StatefulSet | Deployment | Deployment doesn't provide stable storage/identity |
| Flask Service | LoadBalancer | NodePort | NodePort requires knowing node IP and random port |
| Auth Storage | Secret | ConfigMap | ConfigMaps are not designed for sensitive data |
| Python Server | Gunicorn | Flask Dev | Flask dev server is not production-ready |

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| Pod stuck in `Pending` | Check PVC bound: `kubectl get pvc` |
| Flask can't connect to MongoDB | Verify secret exists: `kubectl get secrets` |
| HPA shows `<unknown>` | Enable metrics-server: `minikube addons enable metrics-server` |
| Image pull error | Build image with Minikube Docker: `& minikube -p minikube docker-env --shell powershell \| Invoke-Expression` |

---

## 👤 Author

**Ayush Kumar Singh**

---

## 📄 License

This project is licensed under the MIT License.

```
MIT License

Copyright (c) 2024 Ayush Kumar Singh

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 🙏 Acknowledgments

- Flask documentation
- MongoDB documentation
- Kubernetes official docs
