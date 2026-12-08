
$ErrorActionPreference = "Stop"

$Namespace = "cloudcart-testing"
$OverlayPath = "k8s/overlays/testing"

Write-Host "Starting CloudCart Testing Deployment..." -ForegroundColor Cyan

# Step 1: Verify Kubernetes context
$Context = kubectl config current-context

if ($LASTEXITCODE -ne 0) {
    throw "Unable to read Kubernetes context."
}

if ($Context -ne "kind-cloudcart-testing") {
    throw "Wrong Kubernetes context: $Context"
}

Write-Host "Kubernetes context verified: $Context" -ForegroundColor Green

# Step 2: Validate Kustomize configuration
kubectl kustomize $OverlayPath | Out-Null

if ($LASTEXITCODE -ne 0) {
    throw "Kustomize validation failed."
}

Write-Host "Kustomize validation passed." -ForegroundColor Green

# Step 3: Deploy testing environment
kubectl apply -k $OverlayPath

if ($LASTEXITCODE -ne 0) {
    throw "Kubernetes deployment failed."
}

Write-Host "Kubernetes manifests applied." -ForegroundColor Green

# Step 4: Verify deployment rollout
$Deployments = @(
    "product-service",
    "inventory-service",
    "order-service",
    "notification-service"
)

foreach ($Deployment in $Deployments) {
    kubectl rollout status "deployment/$Deployment" `
        -n $Namespace `
        --timeout=120s

    if ($LASTEXITCODE -ne 0) {
        throw "Deployment verification failed: $Deployment"
    }
}

Write-Host "All CloudCart deployments are healthy!" -ForegroundColor Green

# Step 5: Display final pod status
kubectl get pods -n $Namespace

Write-Host "CloudCart Testing Deployment Completed Successfully!" -ForegroundColor Green