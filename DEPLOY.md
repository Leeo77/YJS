# 📦 Docker 部署指南

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone <your-repo-url>
cd YJS
```

### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env:修改 DB_PASSWORD、JWT_SECRET、DEEPSEEK_API_KEY
```

### 3. 启动服务
```bash
docker-compose up -d --build
```

### 4. 访问应用
- **前端**: http://localhost:8080
- **后端**: http://localhost:3000
- **演示账号**: `demo` / `123456`

## 📋 常用命令

```bash
# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f [service-name]

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 完全清除(含数据卷)
docker-compose down -v
```

## 🔧 核心配置

### 服务架构
```
Frontend(Nginx:80) → Backend(Node:3000) → MySQL(3306 → 本地3307)
```

### 端口映射
- Frontend: `80` → Nginx 静态文件
- Backend: `3000` → Node.js API
- MySQL: `3307:3306` → 避免本地端口冲突

### 数据持久化
- MySQL 数据保存在 Docker 卷 `mysql_data`
- 执行 `docker-compose down -v` 会删除所有数据

### DNS 配置
Backend 已配置 DNS (8.8.8.8, 114.114.114.114) 用于 DeepSeek API 访问。

## 🌐 华为云 ECS 部署

### 1. 安装 Docker
```bash
# Ubuntu
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker && sudo systemctl enable docker

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 配置防火墙
```bash
# 开放端口
sudo firewall-cmd --permanent --add-port=8080/tcp
sudo firewall-cmd --reload
```
**华为云安全组**: 添加入站规则开放 `8080` 端口。

### 3. 生产环境配置
修改 `.env`:
```bash
DB_PASSWORD=YourStrongPassword123!
JWT_SECRET=<新生成的密钥>
CORS_ORIGIN=http://your-ecs-ip:8080
```

修改 `docker-compose.yml` (使用域名时):
```yaml
frontend:
  ports:
    - "80:80"  # HTTP
```

### 4. HTTPS 配置(推荐)
```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx -y

# 自动配置 SSL
sudo certbot --nginx -d your-domain.com
```

## 🔍 故障排查

### MySQL 容器重启
```bash
docker-compose logs mysql
docker-compose down -v && docker-compose up -d
```

### 后端无法连接数据库
```bash
docker-compose ps  # 检查健康状态
docker-compose exec backend nc -zv mysql 3306
```

### 前端 API 错误
```bash
curl http://localhost:3000/api/health
docker-compose logs frontend
```

### 数据库初始化未执行
```bash
# 删除数据卷重新初始化
docker-compose down -v && docker-compose up -d

# 或手动执行
docker-compose exec mysql mysql -uroot -pxdd7766 knowledge_cards < database/init.sql
```

## 📊 数据备份

```bash
# 备份数据库
docker-compose exec mysql mysqldump -uroot -pxdd7766 knowledge_cards > backup.sql

# 恢复数据库
docker-compose exec -T mysql mysql -uroot -pxdd7766 knowledge_cards < backup.sql
```

## 🔐 安全建议

1. ✅ 使用强密码(至少 16 位)
2. ✅ 生产环境启用 HTTPS
3. ⚠️ 不对外暴露 MySQL 端口(删除 `3307:3306` 映射)
4. ⚠️ 定期备份数据库

---

**祝部署顺利!** 🎉
