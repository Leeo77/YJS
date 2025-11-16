# 用户认证功能升级说明

## 概述
本次更新将原有的单用户知识卡片管理应用升级为支持多用户的系统，每个用户只能看到和管理自己的知识卡片。

## 主要变更

### 1. 数据库变更

#### 新增用户表 (users)
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

#### 修改卡片表 (cards)
- 新增字段：`user_id INT NOT NULL`
- 新增外键：关联到 users 表
- 新增索引：`idx_user_id`

#### 测试数据
- 用户1: demo / password123
- 用户2: admin / password123

### 2. 后端变更

#### 新增依赖
- `jsonwebtoken@9.0.2` - JWT token生成和验证
- `bcrypt@5.1.1` - 密码加密

#### 新增文件
- `backend/src/middleware/auth.js` - JWT认证中间件
- `backend/src/routes/auth.js` - 认证相关API路由

#### 新增API端点
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息
- `PUT /api/auth/password` - 修改密码

#### 修改的API路由
所有现有API端点都添加了JWT认证：
- `/api/cards/*` - 卡片相关API
- `/api/tags/*` - 标签相关API
- `/api/search` - 搜索API
- `/api/graph/*` - 知识图谱API

所有查询都自动过滤当前登录用户的数据。

#### 环境变量
新增配置项：
- `JWT_SECRET` - JWT签名密钥
- `JWT_EXPIRES_IN` - Token过期时间（默认7天）

### 3. 前端变更

#### 新增文件
- `frontend/src/stores/auth.js` - 认证状态管理 (Pinia store)
- `frontend/src/views/Login.vue` - 登录页面
- `frontend/src/views/Register.vue` - 注册页面

#### 修改文件
- `frontend/src/router/index.js` - 添加路由守卫，保护需要登录的页面
- `frontend/src/App.vue` - 添加用户菜单和退出登录功能

#### 新增路由
- `/login` - 登录页面（公开）
- `/register` - 注册页面（公开）

其他路由均需要登录才能访问。

#### Token管理
- Token存储在 `localStorage`
- 自动添加到 API 请求的 `Authorization` header
- 登录状态自动持久化

### 4. 部署配置变更

#### Docker Compose
在 `backend` 服务的环境变量中新增：
```yaml
JWT_SECRET: your-production-jwt-secret-key-change-this
JWT_EXPIRES_IN: 7d
```

#### Kubernetes
在 `k8s/configmap.yaml` 中：
- ConfigMap 新增：`JWT_EXPIRES_IN: "7d"`
- Secret 新增：`JWT_SECRET: "your-production-jwt-secret-key-change-this"`

## 使用说明

### 本地开发

1. **安装依赖**
```powershell
# 后端
cd backend
npm install

# 前端
cd frontend
npm install
```

2. **配置环境变量**
复制 `backend/.env.example` 到 `backend/.env` 并配置：
```env
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production
JWT_EXPIRES_IN=7d
```

3. **初始化数据库**
```powershell
# 使用 MySQL 客户端执行 database/init.sql
mysql -u root -p < database/init.sql
```

4. **启动应用**
```powershell
.\start-local.ps1
```

5. **首次使用**
- 访问 http://localhost:5173
- 自动跳转到登录页面
- 点击"立即注册"创建新账户
- 或使用测试账户：
  - 用户名: `demo` 密码: `password123`
  - 用户名: `admin` 密码: `password123`

### Docker 部署

1. **设置JWT密钥**
在 `docker-compose.yml` 中修改：
```yaml
JWT_SECRET: your-production-jwt-secret-key-change-this
```

2. **启动容器**
```powershell
docker-compose up -d
```

3. **访问应用**
http://localhost:8080

### Kubernetes 部署

1. **设置JWT密钥**
在 `k8s/configmap.yaml` 的 Secret 中修改：
```yaml
JWT_SECRET: "your-production-jwt-secret-key-change-this"
```

2. **部署到集群**
```powershell
.\deploy-k8s.ps1
```

3. **访问应用**
根据 Service 配置的外部IP访问

## 安全注意事项

### 生产环境必须修改的配置：

1. **JWT_SECRET**
   - 必须使用强随机字符串
   - 建议使用32位以上的随机字符串
   - 生成命令：`node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`

2. **数据库密码**
   - docker-compose.yml 和 k8s/configmap.yaml 中的 `DB_PASSWORD`
   - MySQL 的 `MYSQL_ROOT_PASSWORD`

3. **CORS配置**
   - 修改 `CORS_ORIGIN` 为实际的前端域名

4. **密码策略**
   - 当前最小密码长度为6位
   - 建议根据安全要求调整 `backend/src/routes/auth.js` 中的验证规则

## API 使用示例

### 注册
```bash
curl -X POST http://localhost:3000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "password": "password123"
  }'
```

### 登录
```bash
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo",
    "password": "password123"
  }'
```

响应：
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "demo",
    "email": "demo@example.com"
  }
}
```

### 访问受保护的API
```bash
curl -X GET http://localhost:3000/api/cards \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 测试建议

1. **功能测试**
   - 注册新用户
   - 登录/登出
   - 创建卡片（确认只能看到自己的卡片）
   - 使用另一个账户登录，确认看不到其他用户的卡片

2. **安全测试**
   - 尝试不带 token 访问受保护的 API
   - 尝试使用过期的 token
   - 尝试修改其他用户的卡片ID

3. **压力测试**
   - 更新 JMeter 测试计划以包含登录步骤
   - 测试多用户并发访问

## 常见问题

### Q: 如何重置数据库？
A: 重新执行 `database/init.sql` 会删除所有表并重新创建，包括测试用户。

### Q: Token 过期后会怎样？
A: 前端会自动检测401响应并跳转到登录页面。

### Q: 可以同时在多个设备登录吗？
A: 可以。每个设备有独立的 token，互不影响。

### Q: 如何修改 token 过期时间？
A: 修改环境变量 `JWT_EXPIRES_IN`，支持的格式：
   - `60` (60秒)
   - `2h` (2小时)
   - `7d` (7天)
   - `30d` (30天)

## 升级路径

如果从旧版本升级，需要：

1. **备份现有数据**
```sql
mysqldump -u root -p knowledge_cards > backup.sql
```

2. **更新数据库结构**
```sql
-- 添加 users 表
CREATE TABLE users (...);

-- 修改 cards 表
ALTER TABLE cards ADD COLUMN user_id INT NOT NULL;
ALTER TABLE cards ADD FOREIGN KEY (user_id) REFERENCES users(id);
```

3. **数据迁移**
如果有现有卡片数据，需要创建一个默认用户并将所有卡片关联到该用户：
```sql
INSERT INTO users (username, email, password) 
VALUES ('default', 'default@example.com', '$2b$10$...');

UPDATE cards SET user_id = 1;  -- 假设默认用户的ID是1
```

4. **更新应用代码**
   - 拉取最新代码
   - 安装新依赖
   - 配置环境变量
   - 重启应用

## 技术栈总结

- **认证方式**: JWT (JSON Web Token)
- **密码加密**: bcrypt (10轮加盐)
- **Session管理**: 无状态 (Stateless)
- **Token存储**: localStorage (前端)
- **认证Header**: `Authorization: Bearer <token>`
- **Token过期**: 可配置，默认7天

## 后续优化建议

1. **添加刷新Token机制** - 无需重新登录即可续期
2. **添加邮箱验证** - 注册时发送验证邮件
3. **添加忘记密码功能** - 通过邮件重置密码
4. **添加OAuth登录** - 支持第三方登录（GitHub, Google等）
5. **添加用户头像** - 支持上传和显示头像
6. **添加用户设置页** - 修改个人信息、偏好设置等
7. **添加登录日志** - 记录登录时间、IP地址等
8. **添加双因素认证** - 提高账户安全性
