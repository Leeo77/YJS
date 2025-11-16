# 快速启动指南

## 本地开发环境（推荐）

### 使用Docker Compose一键启动

```powershell
# 1. 克隆或进入项目目录
cd d:\VS77\Course\YJS

# 2. 启动所有服务
docker-compose up -d

# 3. 查看服务状态
docker-compose ps

# 4. 查看日志
docker-compose logs -f

# 5. 等待服务启动（约30秒）
Start-Sleep -Seconds 30

# 6. 访问应用
# 前端: http://localhost:8080
# 后端API: http://localhost:3000/api
# 健康检查: http://localhost:3000/health
```

### 停止服务
```powershell
docker-compose down

# 删除数据卷（清空数据库）
docker-compose down -v
```

## 手动开发环境

### 1. 启动数据库
```powershell
# 使用Docker运行MySQL
docker run -d `
  --name knowledge-cards-mysql `
  -e MYSQL_ROOT_PASSWORD=your_secure_password `
  -e MYSQL_DATABASE=knowledge_cards `
  -p 3306:3306 `
  -v ${PWD}/database/init.sql:/docker-entrypoint-initdb.d/init.sql `
  mysql:8.0
```

### 2. 启动后端服务
```powershell
cd backend

# 安装依赖
npm install

# 复制环境变量
Copy-Item .env.example .env

# 修改.env文件中的配置
# DB_HOST=localhost

# 启动开发服务器
npm run dev
```

### 3. 启动前端应用
```powershell
cd frontend

# 安装依赖
npm install

# 复制环境变量
Copy-Item .env.example .env

# 启动开发服务器
npm run serve
```

## 生产部署

### Docker镜像构建
```powershell
# 构建后端镜像
cd backend
docker build -t knowledge-cards-backend:latest .

# 构建前端镜像
cd ../frontend
docker build -t knowledge-cards-frontend:latest .

# 验证镜像
docker images | Select-String "knowledge-cards"
```

### Kubernetes部署

#### 方法1: 使用kubectl直接部署
```powershell
# 进入k8s目录
cd k8s

# 按顺序应用配置
kubectl apply -f configmap.yaml
kubectl apply -f pvc.yaml
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f hpa.yaml

# 检查部署状态
kubectl get all
```

#### 方法2: 使用脚本一键部署
```powershell
# 执行部署脚本
.\scripts\deploy-k8s.ps1

# 查看服务外部IP
kubectl get svc frontend
```

## 验证部署

### 检查服务健康
```powershell
# 后端健康检查
Invoke-WebRequest -Uri http://localhost:3000/health

# 获取卡片列表
Invoke-WebRequest -Uri http://localhost:3000/api/cards

# 访问前端
Start-Process http://localhost:8080
```

### 查看日志
```powershell
# Docker环境
docker-compose logs backend
docker-compose logs frontend
docker-compose logs mysql

# Kubernetes环境
kubectl logs -f deployment/backend
kubectl logs -f deployment/frontend
```

## 压力测试

### 安装JMeter
```powershell
# 下载JMeter
# https://jmeter.apache.org/download_jmeter.cgi

# 设置环境变量
$env:PATH += ";C:\path\to\apache-jmeter\bin"
```

### 运行测试
```powershell
cd stress-test

# 安装Python依赖
pip install pandas matplotlib

# 运行JMeter测试
jmeter -n -t test-plan.jmx -l results.jtl -e -o report

# 生成自定义分析报告
python analyze_results.py results.jtl custom-report

# 打开报告
Start-Process custom-report/index.html
```

## 常见问题

### 端口被占用
```powershell
# 查看端口占用
netstat -ano | findstr "3000"
netstat -ano | findstr "8080"
netstat -ano | findstr "3306"

# 停止占用进程
Stop-Process -Id <PID>
```

### Docker服务未启动
```powershell
# 启动Docker Desktop
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"

# 等待Docker启动
Start-Sleep -Seconds 30
```

### 数据库连接失败
```powershell
# 检查MySQL容器状态
docker ps | Select-String "mysql"

# 重启MySQL容器
docker restart knowledge-cards-mysql

# 查看MySQL日志
docker logs knowledge-cards-mysql
```

### 前端无法连接后端
```powershell
# 检查后端服务
Invoke-WebRequest -Uri http://localhost:3000/health

# 检查CORS配置
# 确保backend/.env中的CORS_ORIGIN正确设置
```

## 开发技巧

### 热重载开发
```powershell
# 后端（使用nodemon）
cd backend
npm run dev

# 前端（Vue热重载）
cd frontend
npm run serve
```

### 数据库管理
```powershell
# 进入MySQL容器
docker exec -it knowledge-cards-mysql mysql -uroot -p

# 备份数据库
docker exec knowledge-cards-mysql `
  mysqldump -uroot -pyour_secure_password knowledge_cards `
  > backup-$(Get-Date -Format "yyyyMMdd").sql

# 恢复数据库
Get-Content backup.sql | docker exec -i knowledge-cards-mysql `
  mysql -uroot -pyour_secure_password knowledge_cards
```

### API测试
```powershell
# 使用PowerShell测试API
# 获取所有卡片
Invoke-RestMethod -Uri http://localhost:3000/api/cards

# 创建新卡片
$body = @{
    title = "测试卡片"
    content = "这是一个测试卡片"
    tags = @("测试", "示例")
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:3000/api/cards `
  -Method Post `
  -Body $body `
  -ContentType "application/json"

# 搜索卡片
Invoke-RestMethod -Uri "http://localhost:3000/api/search?q=Docker"
```

## 清理环境

### Docker环境清理
```powershell
# 停止并删除容器
docker-compose down

# 删除数据卷
docker-compose down -v

# 删除镜像
docker rmi knowledge-cards-backend knowledge-cards-frontend
```

### Kubernetes环境清理
```powershell
# 删除所有资源
kubectl delete -f k8s/hpa.yaml
kubectl delete -f k8s/service.yaml
kubectl delete -f k8s/deployment.yaml
kubectl delete -f k8s/configmap.yaml
kubectl delete -f k8s/pvc.yaml
```

## 下一步

1. ✅ 本地开发环境已就绪
2. 📖 阅读 `backend/README.md` 了解后端API
3. 📖 阅读 `frontend/README.md` 了解前端组件
4. 🚀 阅读 `k8s/README.md` 学习Kubernetes部署
5. 📊 阅读 `stress-test/README.md` 进行性能测试
6. 🎨 自定义UI和功能
7. 🔧 配置监控和日志

## 获取帮助

- 查看项目README: `README.md`
- 查看API文档: http://localhost:3000/api
- 提交问题: GitHub Issues
- 技术文档: `docs/` 目录
