# 个人知识卡片管理应用

```bash
docker-compose logs -f backend # 查看后端日志

docker exec -it knowledge-cards-mysql /bin/sh # 进入docker命令行

docker-compose down # 停止所有容器

docker-compose up -d # 开启所有容器

docker builder prune -f # 清除缓存

mysql -uroot -p # 命令行进入数据库
```

## 项目简介

一个功能完整的**多用户**知识卡片管理系统，支持用户注册、登录、创建、编辑、搜索和可视化知识卡片。每个用户只能看到和管理自己的知识卡片。

## 核心功能

1. **用户认证** - 注册、登录、JWT认证、用户隔离
2. **创建/编辑知识卡片** - 支持富文本内容
3. **智能标签分类** - 自动和手动标签管理
4. **全文搜索** - 基于关键词的全文检索
5. **知识图谱可视化** - 基于D3.js的关系图展示

## 技术栈

- **前端**: Vue.js 3 + Element Plus + Pinia
- **后端**: Node.js + Express + JWT + bcrypt
- **数据库**: MySQL 8.0
- **容器化**: Docker + Docker Compose
- **编排**: Kubernetes (CCE)
- **压力测试**: Apache JMeter

## 认证系统

- **认证方式**: JWT (JSON Web Token)
- **密码加密**: bcrypt (10轮加盐)
- **Token存储**: localStorage
- **Token过期**: 7天（可配置）
- **数据隔离**: 每个用户只能访问自己的数据

## 项目结构

```
├── backend/           # 后端服务
│   ├── src/          # 源代码
│   ├── Dockerfile    # 后端镜像
│   └── package.json  # 依赖配置
├── frontend/          # 前端应用
│   ├── src/          # 源代码
│   ├── Dockerfile    # 前端镜像
│   └── package.json  # 依赖配置
├── database/          # 数据库配置
│   └── init.sql      # 初始化脚本
├── k8s/              # Kubernetes配置
│   ├── deployment.yaml
│   ├── service.yaml
│   └── hpa.yaml
├── stress-test/       # 压力测试
│   └── test-plan.jmx
└── docker-compose.yml # 本地开发环境
```

## 快速开始

### 本地开发（推荐）

```powershell
# 使用启动脚本（Windows）
.\start-local.ps1

# 或手动启动
# 终端1 - 后端
cd backend
npm install
npm run dev

# 终端2 - 前端
cd frontend
npm install
npm run dev

# 访问应用
# 前端: http://localhost:5173
# 后端: http://localhost:3000
```

### Docker部署

```bash
# 启动所有服务
docker-compose up -d

# 访问应用
# 前端: http://localhost:8080
# 后端: http://localhost:3000

# 首次使用测试账户
# 用户名: demo, 密码: password123
# 或点击"立即注册"创建新账户
```

### 生产部署（CCE/Kubernetes）

```bash
# 1. 修改配置
# 编辑 k8s/configmap.yaml 设置 JWT_SECRET

# 2. 构建镜像
docker build -t knowledge-cards-backend:latest ./backend
docker build -t knowledge-cards-frontend:latest ./frontend

# 3. 部署到Kubernetes
kubectl apply -f k8s/

# 4. 查看服务状态
kubectl get pods
kubectl get svc
```

### 压力测试

```bash
# 使用JMeter运行测试（需要先更新测试计划以包含登录）
jmeter -n -t stress-test/test-plan.jmx -l results.jtl -e -o report/
```

## 首次使用

1. **访问应用**

   - 浏览器打开 http://localhost:5173（开发）或 http://localhost:8080（Docker）
2. **注册账户**

   - 点击"立即注册"
   - 填写用户名、邮箱和密码
   - 或使用测试账户：
     - 用户名: `demo` 密码: `password123`
     - 用户名: `admin` 密码: `password123`
3. **开始使用**

   - 创建第一张知识卡片
   - 添加标签进行分类
   - 使用搜索功能
   - 查看知识图谱

## 环境变量配置

### 后端 (backend/.env)

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=root123
DB_NAME=knowledge_cards

# 服务器配置
PORT=3000
CORS_ORIGIN=http://localhost:5173

# JWT认证配置（必须设置）
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production
JWT_EXPIRES_IN=7d
```

**⚠️ 生产环境必须修改：**

- `JWT_SECRET` - 使用强随机字符串
- `DB_PASSWORD` - 使用强密码
- `CORS_ORIGIN` - 设置为实际前端域名

### 前端 (frontend/.env)

```env
VITE_API_URL=http://localhost:3000/api
```

## API文档

### 认证相关

- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息
- `PUT /api/auth/password` - 修改密码

### 卡片管理（需要登录）

- `GET /api/cards` - 获取卡片列表
- `POST /api/cards` - 创建卡片
- `GET /api/cards/:id` - 获取单个卡片
- `PUT /api/cards/:id` - 更新卡片
- `DELETE /api/cards/:id` - 删除卡片

### 标签管理（需要登录）

- `GET /api/tags` - 获取标签列表
- `GET /api/tags/:name/cards` - 获取标签下的卡片

### 搜索和图谱（需要登录）

- `GET /api/search?q=关键词` - 搜索卡片
- `GET /api/graph` - 获取知识图谱数据

## 开发指南

### 目录说明

- `backend/` - 后端API服务
- `frontend/` - 前端Vue应用
- `database/` - 数据库初始化脚本
- `k8s/` - Kubernetes部署配置
- `stress-test/` - JMeter压力测试
- `docs/` - 完整文档

### 相关文档

- [快速开始指南](./QUICKSTART.md)
- [开发指南](./DEVELOPMENT.md)
- [部署指南](./DELIVERY.md)
- [架构设计](./ARCHITECTURE.md)
- [用户认证升级说明](./USER_AUTH_UPGRADE.md)
- [认证功能测试指南](./TESTING_AUTH.md)

## 架构特点

### 前端架构

- Vue 3 Composition API
- Pinia 状态管理
- Vue Router 路由守卫
- Axios 拦截器自动添加Token
- Element Plus UI组件库

### 后端架构

- Express RESTful API
- JWT无状态认证
- bcrypt密码加密
- MySQL连接池
- 请求验证中间件

### 安全特性

- ✅ JWT Token认证
- ✅ bcrypt密码加密（10轮加盐）
- ✅ SQL注入防护（参数化查询）
- ✅ XSS防护（输入验证）
- ✅ CORS配置
- ✅ 用户数据隔离

### 扩展性

- ✅ 水平扩展（无状态设计）
- ✅ Kubernetes HPA自动扩缩容
- ✅ MySQL主从复制（可选）
- ✅ Redis缓存（可选）

## 性能指标

### 自动扩缩容配置

- **后端**：CPU 70%触发，3-10个副本
- **前端**：CPU 70%触发，2-8个副本

### 压力测试结果

详见 `stress-test/` 目录的测试报告

## 常见问题

### 1. 无法登录？

- 检查用户名和密码是否正确
- 检查后端服务是否正常运行
- 检查浏览器控制台错误信息

### 2. Token过期？

- 默认7天过期，可修改 `JWT_EXPIRES_IN`
- 过期后需要重新登录

### 3. 看不到数据？

- 每个用户只能看到自己的数据
- 确认已登录正确的账户

### 4. Docker部署失败？

- 检查端口是否被占用
- 检查环境变量是否正确配置
- 查看容器日志：`docker logs <container_name>`

## 贡献指南

欢迎提交 Issue 和 Pull Request

## License

MIT

## 更新日志

### v2.0.0 (2024-01-XX)

- ✨ 新增用户认证系统（注册、登录、JWT）
- ✨ 新增用户数据隔离
- ✨ 新增用户菜单和退出登录
- 🔒 密码bcrypt加密
- 🔒 所有API添加JWT认证
- 📝 完善文档

### v1.0.0 (2024-01-XX)

- ✨ 基础知识卡片管理功能
- ✨ 标签分类系统
- ✨ 全文搜索
- ✨ D3.js知识图谱
- 🐳 Docker容器化
- ☸️ Kubernetes部署
- 📊 JMeter压力测试
