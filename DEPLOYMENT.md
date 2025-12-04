# Kubernetes Deployment Guide

Complete step-by-step guide to deploy the Flask + MongoDB application on Kubernetes.

---

## 📋 Prerequisites

Before starting, ensure you have:

- [ ] **Docker** installed and running
- [ ] **Minikube** installed ([Installation Guide](https://minikube.sigs.k8s.io/docs/start/))
- [ ] **kubectl** CLI installed ([Installation Guide](https://kubernetes.io/docs/tasks/tools/))

---

## 🚀 Deployment Steps

### Step 1: Start Minikube

```powershell
# Start Minikube cluster
minikube start

# Verify cluster is running
kubectl cluster-info
```

### Step 2: Configure Docker Environment

Point your terminal's Docker client to Minikube's Docker daemon:

**Windows PowerShell:**
```powershell
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
```

**Windows CMD:**
```cmd
@FOR /f "tokens=*" %i IN ('minikube -p minikube docker-env --shell cmd') DO @%i
```

### Step 3: Build Docker Image

```powershell
# Build the Flask application image
docker build -t flask-mongodb-app:latest .

# Verify image was created
docker images | Select-String flask-mongodb-app
```

### Step 4: Enable Metrics Server (Required for HPA)

```powershell
minikube addons enable metrics-server
```

### Step 5: Deploy Kubernetes Resources

Apply manifests in the correct order:

```powershell
# 1. Create Secret (MongoDB credentials)
kubectl apply -f k8s/mongo-secret.yaml

# 2. Create Persistent Volume Claim
kubectl apply -f k8s/mongo-pvc.yaml

# 3. Create MongoDB Service
kubectl apply -f k8s/mongo-service.yaml

# 4. Deploy MongoDB StatefulSet
kubectl apply -f k8s/mongo-statefulset.yaml

# 5. Wait for MongoDB to be ready
kubectl rollout status statefulset/mongodb

# 6. Deploy Flask Application
kubectl apply -f k8s/flask-deployment.yaml

# 7. Create Flask Service (LoadBalancer)
kubectl apply -f k8s/flask-service.yaml

# 8. Create Horizontal Pod Autoscaler
kubectl apply -f k8s/flask-hpa.yaml
```

**One-liner alternative:**
```powershell
kubectl apply -f k8s/
```

### Step 6: Verify Deployment

```powershell
# Check all resources
kubectl get all

# Check pods are running
kubectl get pods

# Check services
kubectl get svc

# Check HPA
kubectl get hpa

# Check PVC is bound
kubectl get pvc
```

**Expected output:**
```
NAME                             READY   STATUS    RESTARTS   AGE
pod/flask-app-xxx-yyy            1/1     Running   0          1m
pod/flask-app-xxx-zzz            1/1     Running   0          1m
pod/mongodb-0                    1/1     Running   0          2m

NAME                    TYPE           CLUSTER-IP      EXTERNAL-IP   PORT(S)
service/flask-service   LoadBalancer   10.x.x.x        <pending>     80:xxxxx/TCP
service/mongo-service   ClusterIP      None            <none>        27017/TCP

NAME                        REFERENCE              TARGETS   MINPODS   MAXPODS
horizontalpodautoscaler.autoscaling/flask-hpa   Deployment/flask-app   x%/70%    2         5
```

### Step 7: Access the Application

**Option A: Minikube Tunnel (Recommended)**

```powershell
# In a new terminal, run:
minikube tunnel
```

Then get the external IP:
```powershell
kubectl get svc flask-service
```

Access: `http://<EXTERNAL-IP>/`

**Option B: Minikube Service URL**

```powershell
minikube service flask-service --url
```

---

## 🔍 Verification Commands

### Test Endpoints

```powershell
# Set your external IP
$env:FLASK_URL = "http://<EXTERNAL-IP>"

# Test root endpoint
curl $env:FLASK_URL/

# Test health endpoint
curl $env:FLASK_URL/health

# Insert data
curl -X POST -H "Content-Type: application/json" -d '{"name":"test","value":123}' $env:FLASK_URL/data

# Retrieve data
curl $env:FLASK_URL/data
```

### View Logs

```powershell
# Flask app logs
kubectl logs -l app=flask-app --tail=50

# MongoDB logs
kubectl logs -l app=mongodb --tail=50

# Follow logs in real-time
kubectl logs -f deployment/flask-app
```

### Check Pod Details

```powershell
# Describe Flask pod
kubectl describe pod -l app=flask-app

# Describe MongoDB pod
kubectl describe pod -l app=mongodb
```

---

## 📊 Testing Autoscaling

### Load Test

```powershell
# Terminal 1: Watch HPA
kubectl get hpa flask-hpa --watch

# Terminal 2: Watch pods
kubectl get pods -l app=flask-app --watch

# Terminal 3: Generate load
kubectl run load-test --image=busybox --restart=Never -- /bin/sh -c "while true; do wget -q -O- http://flask-service/; done"
```

### Expected Behavior

1. **Initial State**: 2 pods (minReplicas)
2. **Under Load**: CPU rises above 70%, HPA triggers scale-up
3. **Scaling**: Pods increase up to 5 (maxReplicas)
4. **After Load**: CPU drops, pods scale back to 2

### Cleanup Load Test

```powershell
kubectl delete pod load-test
```

---

## 🧹 Cleanup

### Delete All Resources

```powershell
# Delete all resources in k8s folder
kubectl delete -f k8s/

# Or delete individually
kubectl delete hpa flask-hpa
kubectl delete svc flask-service
kubectl delete deployment flask-app
kubectl delete statefulset mongodb
kubectl delete svc mongo-service
kubectl delete pvc mongo-pvc
kubectl delete secret mongo-secret
```

### Stop Minikube

```powershell
minikube stop
```

### Delete Minikube Cluster

```powershell
minikube delete
```

---

## 🔧 Troubleshooting

### Pod Stuck in Pending

```powershell
kubectl describe pod <pod-name>
```

Common causes:
- PVC not bound → Check storage provisioner
- Insufficient resources → Check node capacity

### Flask Can't Connect to MongoDB

```powershell
# Check MongoDB is running
kubectl get pods -l app=mongodb

# Check secret exists
kubectl get secret mongo-secret

# Test connection from Flask pod
kubectl exec -it deployment/flask-app -- sh -c "wget -O- mongo-service:27017"
```

### HPA Shows `<unknown>` for CPU

```powershell
# Verify metrics-server is running
kubectl get pods -n kube-system | Select-String metrics-server

# If not enabled
minikube addons enable metrics-server

# Wait and check again
kubectl get hpa flask-hpa
```

### Image Pull Error

```powershell
# Ensure you're using Minikube's Docker
& minikube -p minikube docker-env --shell powershell | Invoke-Expression

# Rebuild image
docker build -t flask-mongodb-app:latest .

# Verify imagePullPolicy is IfNotPresent
kubectl describe deployment flask-app | Select-String -Pattern imagepull
```

---

## 📝 Quick Reference

| Command | Description |
|---------|-------------|
| `kubectl get all` | View all resources |
| `kubectl get pods -w` | Watch pods in real-time |
| `kubectl logs -f <pod>` | Stream pod logs |
| `kubectl exec -it <pod> -- sh` | Shell into pod |
| `kubectl describe <resource> <name>` | Detailed info |
| `kubectl port-forward svc/flask-service 8080:80` | Local port forward |
| `minikube dashboard` | Open K8s dashboard |
