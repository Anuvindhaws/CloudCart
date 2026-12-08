
$ErrorActionPreference = "Stop"

$Namespace = "cloudcart-testing"
$OverlayPath = "k8s/overlays/testing"

Write-Host "`nStarting CloudCart Testing Deployment..." -ForegroundColor Cyan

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

Write-Host "All Kubernetes deployments are ready." -ForegroundColor Green

# Step 5: Verify application health using port-forward
$Services = @(
    "product-service",
    "inventory-service",
    "order-service",
    "notification-service"
)

$HealthPorts = @{
    "product-service"      = 18101
    "inventory-service"    = 18102
    "order-service"        = 18103
    "notification-service" = 18104
}

foreach ($Service in $Services) {
    $LocalPort = $HealthPorts[$Service]

    Write-Host "`nChecking health: $Service" -ForegroundColor Cyan

    $PortForward = Start-Process kubectl `
        -ArgumentList "port-forward svc/$Service ${LocalPort}:8000 -n $Namespace" `
        -PassThru `
        -WindowStyle Hidden

    try {
        $Healthy = $false

        for ($Attempt = 1; $Attempt -le 15; $Attempt++) {
            Start-Sleep -Seconds 1

            if ($PortForward.HasExited) {
                throw "Port-forward failed for $Service."
            }

            try {
                $HealthResponse = Invoke-RestMethod `
                    -Uri "http://localhost:$LocalPort/health" `
                    -TimeoutSec 2

                if ($HealthResponse.status -eq "UP") {
                    $Healthy = $true
                    break
                }
            }
            catch {
                # Retry while port-forward becomes ready
            }
        }

        if (-not $Healthy) {
            throw "Health check failed: $Service"
        }

        Write-Host "$Service is healthy." -ForegroundColor Green
    }
    finally {
        if (-not $PortForward.HasExited) {
            Stop-Process -Id $PortForward.Id -Force
        }
    }
}

# Step 6: Display final Pod status
Write-Host "`nFinal Pod Status:" -ForegroundColor Cyan

kubectl get pods -n $Namespace

if ($LASTEXITCODE -ne 0) {
    throw "Unable to retrieve Pod status."
}

Write-Host "`nCloudCart Testing Deployment Completed Successfully!" -ForegroundColor Green