#!/bin/bash

##############################################
# 知识卡片系统开机自启动脚本
# 用途：华为云ECS自启动前后端服务（非Docker模式）
# 作者：Leeo77
# 日期：2025-12-03
##############################################

# 设置错误时退出
set -e

# 日志文件
LOG_FILE="/var/log/knowledge-cards-autostart.log"
PROJECT_DIR="/home/your_username/YJS"  # 修改为实际项目路径

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "=========================================="
log "开始启动知识卡片系统..."
log "=========================================="

# 检查项目目录
if [ ! -d "$PROJECT_DIR" ]; then
    log "错误: 项目目录不存在: $PROJECT_DIR"
    exit 1
fi

cd "$PROJECT_DIR"

# 加载环境变量
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    log "环境变量已加载"
fi

# 等待网络就绪
log "等待网络连接..."
sleep 10

# 检查数据库连接
log "检查数据库连接..."
max_retry=5
retry_count=0
while [ $retry_count -lt $max_retry ]; do
    if mysql -h "${DB_HOST:-192.168.0.210}" -P "${DB_PORT:-3306}" -u "${DB_USER:-root}" -p"${DB_PASSWORD}" -e "SELECT 1" > /dev/null 2>&1; then
        log "数据库连接成功"
        break
    else
        retry_count=$((retry_count + 1))
        log "数据库连接失败，重试 $retry_count/$max_retry..."
        sleep 5
    fi
done

if [ $retry_count -eq $max_retry ]; then
    log "错误: 数据库连接失败，请检查RDS配置"
    exit 1
fi

# 启动后端服务
log "启动后端服务..."
cd "$PROJECT_DIR/backend"

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    log "安装后端依赖..."
    npm install --production
fi

# 停止旧进程（如果存在）
pkill -f "node.*src/index.js" || true
sleep 2

# 使用 nohup 启动后端
nohup npm start > /var/log/knowledge-cards-backend.log 2>&1 &
BACKEND_PID=$!
log "后端服务已启动，PID: $BACKEND_PID"

# 等待后端启动
sleep 5

# 检查后端是否正常运行
if ps -p $BACKEND_PID > /dev/null; then
    log "后端服务运行正常"
else
    log "错误: 后端服务启动失败"
    exit 1
fi

# 启动前端服务
log "启动前端服务..."
cd "$PROJECT_DIR/frontend"

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    log "安装前端依赖..."
    npm install
fi

# 检查是否需要构建
if [ ! -d "dist" ]; then
    log "构建前端项目..."
    npm run build
fi

# 停止旧的前端进程
pkill -f "npm.*serve" || true
pkill -f "serve.*dist" || true
sleep 2

# 使用 serve 或 http-server 启动前端（如果已安装）
if command -v serve &> /dev/null; then
    nohup serve -s dist -l "${FRONTEND_PORT:-8080}" > /var/log/knowledge-cards-frontend.log 2>&1 &
    FRONTEND_PID=$!
    log "前端服务已启动（serve），PID: $FRONTEND_PID"
elif command -v http-server &> /dev/null; then
    nohup http-server dist -p "${FRONTEND_PORT:-8080}" > /var/log/knowledge-cards-frontend.log 2>&1 &
    FRONTEND_PID=$!
    log "前端服务已启动（http-server），PID: $FRONTEND_PID"
else
    log "警告: 未找到 serve 或 http-server，使用 npm run serve"
    nohup npm run serve > /var/log/knowledge-cards-frontend.log 2>&1 &
    FRONTEND_PID=$!
    log "前端服务已启动（npm），PID: $FRONTEND_PID"
fi

sleep 3

# 检查前端是否正常运行
if ps -p $FRONTEND_PID > /dev/null; then
    log "前端服务运行正常"
else
    log "警告: 前端服务可能启动失败，请检查日志"
fi

# 健康检查
log "执行健康检查..."
sleep 5

if curl -f http://localhost:3000/health > /dev/null 2>&1; then
    log "✓ 后端健康检查通过"
else
    log "✗ 后端健康检查失败"
fi

if curl -f http://localhost:8080 > /dev/null 2>&1; then
    log "✓ 前端健康检查通过"
else
    log "✗ 前端健康检查失败"
fi

log "=========================================="
log "知识卡片系统启动完成！"
log "后端地址: http://localhost:3000"
log "前端地址: http://localhost:8080"
log "后端日志: /var/log/knowledge-cards-backend.log"
log "前端日志: /var/log/knowledge-cards-frontend.log"
log "=========================================="

exit 0