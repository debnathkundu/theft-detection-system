# Kubernetes Deployment Guide for Azure AKS

## Prerequisites

- Azure CLI installed and configured
- kubectl installed
- Access to Azure Container Registry (ACR)
- AKS cluster created with CPU and GPU node pools

## Step 1: Configure Azure

```bash
# Login to Azure
az login

# Set subscription
az account set --subscription <your-subscription-id>

# Get AKS credentials
az aks get-credentials --resource-group theft-detection-rg --name theft-detection-aks
```

## Step 2: Build and Push Docker Images

```bash
# Login to ACR
az acr login --name yourregistry

# Build and push POS Integration Service
cd services/pos-integration-service
docker build -t yourregistry.azurecr.io/pos-integration-service:v1.0 .
docker push yourregistry.azurecr.io/pos-integration-service:v1.0

# Build and push Video Retrieval Service
cd ../video-retrieval-service
docker build -t yourregistry.azurecr.io/video-retrieval-service:v1.0 .
docker push yourregistry.azurecr.io/video-retrieval-service:v1.0
```

## Step 3: Update Configuration

Edit `secrets.yaml` and update with your actual values:

- Database connection string
- JWT secret key
- API keys
- Azure Storage connection string

**IMPORTANT:** Do not commit secrets to Git!

## Step 4: Deploy to Kubernetes

```bash
# Apply namespace and secrets
kubectl apply -f infrastructure/kubernetes/secrets.yaml

# Deploy POS Integration Service
kubectl apply -f infrastructure/kubernetes/pos-integration-deployment.yaml

# Deploy Video Retrieval Service
kubectl apply -f infrastructure/kubernetes/video-retrieval-deployment.yaml

# Deploy autoscaling
kubectl apply -f infrastructure/kubernetes/hpa.yaml

# Verify deployments
kubectl get pods -n theft-detection
kubectl get services -n theft-detection
```

## Step 5: Verify Deployment

```bash
# Check pod status
kubectl get pods -n theft-detection

# Check logs
kubectl logs -n theft-detection deployment/pos-integration-service --tail=100

# Check service endpoints
kubectl get services -n theft-detection

# Port forward for testing (optional)
kubectl port-forward -n theft-detection service/pos-integration-service 8001:8001
```

## Step 6: Configure Ingress (Optional)

Create an ingress controller to expose services externally:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: theft-detection-ingress
  namespace: theft-detection
spec:
  rules:
    - host: api.theftdetection.com
      http:
        paths:
          - path: /api/v1/pos
            pathType: Prefix
            backend:
              service:
                name: pos-integration-service
                port:
                  number: 8001
          - path: /api/v1/transactions
            pathType: Prefix
            backend:
              service:
                name: video-retrieval-service
                port:
                  number: 8002
```

## Monitoring

```bash
# Watch pod metrics
kubectl top pods -n theft-detection

# View HPA status
kubectl get hpa -n theft-detection

# Describe service
kubectl describe service pos-integration-service -n theft-detection
```

## Troubleshooting

### Pods not starting

```bash
# Check pod events
kubectl describe pod <pod-name> -n theft-detection

# Check logs
kubectl logs <pod-name> -n theft-detection
```

### Database connection errors

```bash
# Verify secrets
kubectl get secrets -n theft-detection
kubectl describe secret theft-detection-secrets -n theft-detection

# Test connection from pod
kubectl exec -it <pod-name> -n theft-detection -- /bin/sh
```

### Rolling Updates

```bash
# Update image
kubectl set image deployment/pos-integration-service \
  pos-integration-service=yourregistry.azurecr.io/pos-integration-service:v1.1 \
  -n theft-detection

# Check rollout status
kubectl rollout status deployment/pos-integration-service -n theft-detection

# Rollback if needed
kubectl rollout undo deployment/pos-integration-service -n theft-detection
```

## Cleanup

```bash
# Delete all resources
kubectl delete namespace theft-detection
```
