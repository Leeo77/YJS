# PowerShell脚本：一键部署到Kubernetes

param(
    [string]$Namespace = "knowledge-cards",
    [string]$Registry = "your-registry",
    [string]$Version = "v1.0"
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "知识卡片系统 - Kubernetes部署脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查kubectl是否安装
Write-Host "1. 检查kubectl..." -ForegroundColor Yellow
if (!(Get-Command kubectl -ErrorAction SilentlyContinue)) {
    Write-Host "错误: kubectl未安装" -ForegroundColor Red
    exit 1
}
Write-Host "✓ kubectl已安装" -ForegroundColor Green

# 检查集群连接
Write-Host "`n2. 检查Kubernetes集群连接..." -ForegroundColor Yellow
try {
    kubectl cluster-info | Out-Null
    Write-Host "✓ 集群连接正常" -ForegroundColor Green
} catch {
    Write-Host "错误: 无法连接到Kubernetes集群" -ForegroundColor Red
    exit 1
}

# 创建命名空间
Write-Host "`n3. 创建命名空间..." -ForegroundColor Yellow
kubectl get namespace $Namespace -ErrorAction SilentlyContinue | Out-Null
if ($LASTEXITCODE -ne 0) {
    kubectl create namespace $Namespace
    Write-Host "✓ 命名空间已创建: $Namespace" -ForegroundColor Green
} else {
    Write-Host "✓ 命名空间已存在: $Namespace" -ForegroundColor Green
}

# 设置当前命名空间
kubectl config set-context --current --namespace=$Namespace

# 构建Docker镜像
Write-Host "`n4. 构建Docker镜像..." -ForegroundColor Yellow
$currentDir = Get-Location

# 构建后端镜像
Write-Host "  构建后端镜像..." -ForegroundColor Cyan
Set-Location backend
docker build -t "${Registry}/knowledge-cards-backend:${Version}" .
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ 后端镜像构建成功" -ForegroundColor Green
} else {
    Write-Host "  ✗ 后端镜像构建失败" -ForegroundColor Red
    Set-Location $currentDir
    exit 1
}

# 构建前端镜像
Write-Host "  构建前端镜像..." -ForegroundColor Cyan
Set-Location ../frontend
docker build -t "${Registry}/knowledge-cards-frontend:${Version}" .
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ 前端镜像构建成功" -ForegroundColor Green
} else {
    Write-Host "  ✗ 前端镜像构建失败" -ForegroundColor Red
    Set-Location $currentDir
    exit 1
}

Set-Location $currentDir

# 推送镜像（可选，如果使用远程仓库）
$pushImages = Read-Host "`n是否推送镜像到远程仓库? (y/N)"
if ($pushImages -eq 'y' -or $pushImages -eq 'Y') {
    Write-Host "`n5. 推送镜像到仓库..." -ForegroundColor Yellow
    docker push "${Registry}/knowledge-cards-backend:${Version}"
    docker push "${Registry}/knowledge-cards-frontend:${Version}"
    Write-Host "✓ 镜像推送完成" -ForegroundColor Green
}

# 部署到Kubernetes
Write-Host "`n6. 部署到Kubernetes..." -ForegroundColor Yellow

Write-Host "  部署ConfigMap..." -ForegroundColor Cyan
kubectl apply -f k8s/configmap.yaml
Write-Host "  ✓ ConfigMap已部署" -ForegroundColor Green

Write-Host "  部署PVC..." -ForegroundColor Cyan
kubectl apply -f k8s/pvc.yaml
Write-Host "  ✓ PVC已部署" -ForegroundColor Green

Write-Host "  部署应用..." -ForegroundColor Cyan
kubectl apply -f k8s/deployment.yaml
Write-Host "  ✓ Deployment已部署" -ForegroundColor Green

Write-Host "  创建服务..." -ForegroundColor Cyan
kubectl apply -f k8s/service.yaml
Write-Host "  ✓ Service已创建" -ForegroundColor Green

Write-Host "  配置HPA..." -ForegroundColor Cyan
kubectl apply -f k8s/hpa.yaml
Write-Host "  ✓ HPA已配置" -ForegroundColor Green

# 等待Pod就绪
Write-Host "`n7. 等待Pod就绪..." -ForegroundColor Yellow
Write-Host "  这可能需要几分钟时间..." -ForegroundColor Cyan

$timeout = 300  # 5分钟超时
$elapsed = 0
$interval = 5

while ($elapsed -lt $timeout) {
    $notReady = kubectl get pods --field-selector=status.phase!=Running -o name 2>$null
    if (!$notReady) {
        Write-Host "  ✓ 所有Pod已就绪" -ForegroundColor Green
        break
    }
    Start-Sleep -Seconds $interval
    $elapsed += $interval
    Write-Host "  等待中... ($elapsed/$timeout 秒)" -ForegroundColor Gray
}

if ($elapsed -ge $timeout) {
    Write-Host "  ⚠ 超时：某些Pod可能未就绪" -ForegroundColor Yellow
}

# 显示部署状态
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "部署完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`n📊 部署状态:" -ForegroundColor Yellow
kubectl get pods
kubectl get svc

Write-Host "`n🔗 服务访问:" -ForegroundColor Yellow
$frontendSvc = kubectl get svc frontend -o jsonpath='{.status.loadBalancer.ingress[0].ip}'
if ($frontendSvc) {
    Write-Host "  前端: http://$frontendSvc" -ForegroundColor Green
} else {
    Write-Host "  前端: 等待LoadBalancer分配IP..." -ForegroundColor Yellow
    Write-Host "  运行以下命令查看: kubectl get svc frontend" -ForegroundColor Cyan
}

Write-Host "`n📝 有用的命令:" -ForegroundColor Yellow
Write-Host "  查看Pod: kubectl get pods" -ForegroundColor Cyan
Write-Host "  查看日志: kubectl logs -f deployment/backend" -ForegroundColor Cyan
Write-Host "  查看HPA: kubectl get hpa" -ForegroundColor Cyan
Write-Host "  端口转发: kubectl port-forward svc/frontend 8080:80" -ForegroundColor Cyan

Write-Host "`n✨ 部署完成！" -ForegroundColor Green
