# PowerShell脚本：本地环境快速启动

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "知识卡片系统 - 本地环境启动" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Docker是否运行
Write-Host "1. 检查Docker..." -ForegroundColor Yellow
try {
    docker ps | Out-Null
    Write-Host "✓ Docker运行正常" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker未运行，正在启动..." -ForegroundColor Yellow
    Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    Write-Host "等待Docker启动..." -ForegroundColor Cyan
    Start-Sleep -Seconds 30
}

# 检查端口占用
Write-Host "`n2. 检查端口占用..." -ForegroundColor Yellow
$ports = @(3000, 8080, 3306)
$portsInUse = @()

foreach ($port in $ports) {
    $connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($connection) {
        $portsInUse += $port
    }
}

if ($portsInUse.Count -gt 0) {
    Write-Host "⚠ 以下端口被占用: $($portsInUse -join ', ')" -ForegroundColor Yellow
    $continue = Read-Host "是否继续? (Y/n)"
    if ($continue -eq 'n' -or $continue -eq 'N') {
        exit 0
    }
} else {
    Write-Host "✓ 所有端口可用" -ForegroundColor Green
}

# 启动Docker Compose
Write-Host "`n3. 启动服务..." -ForegroundColor Yellow
docker-compose up -d

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ 服务启动成功" -ForegroundColor Green
} else {
    Write-Host "✗ 服务启动失败" -ForegroundColor Red
    exit 1
}

# 等待服务就绪
Write-Host "`n4. 等待服务就绪..." -ForegroundColor Yellow
Write-Host "这可能需要30-60秒..." -ForegroundColor Cyan

$maxRetries = 30
$retryCount = 0
$backendReady = $false

while ($retryCount -lt $maxRetries -and !$backendReady) {
    try {
        $response = Invoke-WebRequest -Uri http://localhost:3000/health -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            $backendReady = $true
        }
    } catch {
        Start-Sleep -Seconds 2
        $retryCount++
        Write-Host "  等待中... ($retryCount/$maxRetries)" -ForegroundColor Gray
    }
}

if ($backendReady) {
    Write-Host "✓ 后端服务就绪" -ForegroundColor Green
} else {
    Write-Host "⚠ 后端服务可能未就绪，请检查日志" -ForegroundColor Yellow
}

# 显示服务状态
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "服务启动完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`n📊 服务状态:" -ForegroundColor Yellow
docker-compose ps

Write-Host "`n🔗 访问地址:" -ForegroundColor Yellow
Write-Host "  前端应用: " -NoNewline; Write-Host "http://localhost:8080" -ForegroundColor Green
Write-Host "  后端API:  " -NoNewline; Write-Host "http://localhost:3000/api" -ForegroundColor Green
Write-Host "  健康检查: " -NoNewline; Write-Host "http://localhost:3000/health" -ForegroundColor Green

Write-Host "`n📝 常用命令:" -ForegroundColor Yellow
Write-Host "  查看日志: docker-compose logs -f" -ForegroundColor Cyan
Write-Host "  停止服务: docker-compose down" -ForegroundColor Cyan
Write-Host "  重启服务: docker-compose restart" -ForegroundColor Cyan
Write-Host "  查看状态: docker-compose ps" -ForegroundColor Cyan

# 询问是否打开浏览器
Write-Host ""
$openBrowser = Read-Host "是否在浏览器中打开应用? (Y/n)"
if ($openBrowser -ne 'n' -and $openBrowser -ne 'N') {
    Start-Process http://localhost:8080
    Write-Host "✓ 浏览器已打开" -ForegroundColor Green
}

Write-Host "`n✨ 启动完成！开始使用吧！" -ForegroundColor Green
