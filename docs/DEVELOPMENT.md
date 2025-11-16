# 开发说明文档

## 项目概述

这是一个完整的知识卡片管理系统，包含以下核心功能：

### ✨ 核心功能
1. **创建/编辑知识卡片** - 富文本内容管理
2. **智能标签分类** - 自动和手动标签管理
3. **全文搜索** - 基于MySQL全文索引的搜索功能
4. **知识图谱可视化** - 基于D3.js的交互式关系图

### 🎯 技术要求达成情况

✅ **完整的功能及界面**
- 前端使用Vue 3 + Element Plus构建完整UI
- 后端提供完整的RESTful API
- 每个前端UI元素都有对应的后端处理逻辑

✅ **数据库支持**
- MySQL 8.0关系型数据库
- 完整的数据库schema设计
- 支持Docker部署和云数据库

✅ **Docker镜像**
- 后端Dockerfile（多阶段构建）
- 前端Dockerfile（Nginx生产部署）
- docker-compose.yml本地开发环境

✅ **负载均衡和CCE部署**
- Kubernetes Deployment配置
- Service配置（LoadBalancer）
- 多副本部署支持

✅ **分布式部署和弹性伸缩**
- HPA（水平自动伸缩）配置
- 支持3-10个后端副本
- 支持2-8个前端副本
- 基于CPU和内存的自动伸缩

✅ **压力测试**
- JMeter测试计划（低/中/高负载）
- Python分析脚本
- 图表化结果展示

## 项目结构

```
YJS/
├── backend/                    # 后端服务
│   ├── src/
│   │   ├── index.js           # 入口文件
│   │   ├── config/
│   │   │   └── database.js    # 数据库连接
│   │   └── routes/            # API路由
│   │       ├── cards.js       # 卡片管理
│   │       ├── tags.js        # 标签管理
│   │       ├── search.js      # 搜索功能
│   │       └── graph.js       # 知识图谱
│   ├── Dockerfile             # 后端镜像
│   ├── package.json           # 依赖配置
│   └── .env.example           # 环境变量示例
│
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── main.js           # 入口文件
│   │   ├── App.vue           # 根组件
│   │   ├── router/           # 路由配置
│   │   ├── api/              # API客户端
│   │   └── views/            # 页面组件
│   │       ├── CardList.vue  # 卡片列表
│   │       ├── TagList.vue   # 标签管理
│   │       └── KnowledgeGraph.vue  # 知识图谱
│   ├── Dockerfile            # 前端镜像
│   ├── nginx.conf            # Nginx配置
│   ├── package.json          # 依赖配置
│   └── vue.config.js         # Vue配置
│
├── database/                  # 数据库
│   └── init.sql              # 初始化脚本
│
├── k8s/                      # Kubernetes配置
│   ├── configmap.yaml        # 配置映射
│   ├── deployment.yaml       # 部署配置
│   ├── service.yaml          # 服务配置
│   ├── hpa.yaml             # 自动伸缩
│   ├── pvc.yaml             # 持久化存储
│   └── README.md            # 部署指南
│
├── stress-test/              # 压力测试
│   ├── test-plan.jmx        # JMeter测试计划
│   ├── analyze_results.py   # 结果分析脚本
│   └── README.md            # 测试指南
│
├── scripts/                  # 脚本工具
│   ├── start-local.ps1      # 本地启动脚本
│   └── deploy-k8s.ps1       # K8s部署脚本
│
├── docs/                     # 文档
│   └── ARCHITECTURE.md      # 架构设计文档
│
├── docker-compose.yml        # Docker Compose配置
├── README.md                 # 项目说明
├── QUICKSTART.md            # 快速启动指南
└── DEVELOPMENT.md           # 本文件
```

## 快速开始

### 1. 本地开发环境

**使用Docker Compose（推荐）**
```powershell
# 启动所有服务
docker-compose up -d

# 访问应用
# 前端: http://localhost:8080
# 后端: http://localhost:3000
```

**或使用PowerShell脚本**
```powershell
.\scripts\start-local.ps1
```

### 2. 手动开发

**后端开发**
```powershell
cd backend
npm install
Copy-Item .env.example .env
# 修改.env配置数据库连接
npm run dev
```

**前端开发**
```powershell
cd frontend
npm install
npm run serve
```

## 核心功能实现

### 1. 卡片管理（CRUD）

**后端实现**: `backend/src/routes/cards.js`
- GET /api/cards - 分页查询
- GET /api/cards/:id - 获取单个
- POST /api/cards - 创建
- PUT /api/cards/:id - 更新
- DELETE /api/cards/:id - 删除

**前端实现**: `frontend/src/views/CardList.vue`
- 卡片列表展示（响应式网格）
- 创建/编辑对话框
- 标签选择器
- 删除确认

### 2. 智能标签分类

**后端实现**: `backend/src/routes/tags.js`
- 标签自动创建（ON DUPLICATE KEY UPDATE）
- 标签使用计数
- 按标签筛选卡片

**前端实现**: `frontend/src/views/TagList.vue`
- 标签云展示
- 大小根据使用频率动态调整
- 点击标签查看相关卡片

### 3. 全文搜索

**后端实现**: `backend/src/routes/search.js`
- MySQL LIKE模糊搜索
- 支持标题、内容、标签搜索
- 相关性排序

**前端实现**: `CardList.vue` 中的搜索框
- 实时搜索
- 结果高亮
- 搜索历史

### 4. 知识图谱可视化

**后端实现**: `backend/src/routes/graph.js`
- 全局图谱数据
- 卡片关联图谱
- 节点和边数据结构

**前端实现**: `frontend/src/views/KnowledgeGraph.vue`
- D3.js力导向图
- 节点拖拽交互
- 缩放和平移
- 双模式（全局/单卡片）

## 数据库设计

### 表结构

**cards表** - 存储卡片信息
```sql
- id: 主键
- title: 标题（索引）
- content: 内容（全文索引）
- created_at: 创建时间
- updated_at: 更新时间
```

**tags表** - 存储标签
```sql
- id: 主键
- name: 标签名（唯一索引）
```

**card_tags表** - 多对多关系
```sql
- id: 主键
- card_id: 卡片ID（外键）
- tag_id: 标签ID（外键）
- 联合唯一索引(card_id, tag_id)
```

### 查询优化

1. **索引策略**
   - title列建立B-tree索引（频繁查询）
   - content列建立FULLTEXT索引（全文搜索）
   - 外键自动建立索引

2. **连接池**
   - 最大10个连接
   - 启用keepalive

3. **查询优化**
   - 使用GROUP_CONCAT减少N+1查询
   - 分页查询避免大量数据传输

## Docker部署

### 构建镜像

**后端镜像**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
EXPOSE 3000
CMD ["npm", "start"]
```

**前端镜像**（多阶段构建）
```dockerfile
# 构建阶段
FROM node:18-alpine as build-stage
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# 生产阶段
FROM nginx:alpine
COPY --from=build-stage /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
```

### Docker Compose

```yaml
services:
  mysql:    # 数据库
  backend:  # 后端API（依赖mysql）
  frontend: # 前端应用（依赖backend）
```

## Kubernetes部署

### 资源清单

1. **ConfigMap** - 配置管理
2. **Secret** - 敏感信息（数据库密码）
3. **PVC** - 持久化存储（MySQL数据）
4. **Deployment** - 应用部署
5. **Service** - 服务暴露
6. **HPA** - 自动伸缩

### 部署步骤

```powershell
# 1. 构建镜像
docker build -t your-registry/backend:v1.0 ./backend
docker build -t your-registry/frontend:v1.0 ./frontend

# 2. 推送镜像
docker push your-registry/backend:v1.0
docker push your-registry/frontend:v1.0

# 3. 部署到K8s
kubectl apply -f k8s/

# 4. 查看状态
kubectl get all
```

**或使用自动化脚本**
```powershell
.\scripts\deploy-k8s.ps1 -Registry "your-registry" -Version "v1.0"
```

### 弹性伸缩配置

**后端HPA**
```yaml
minReplicas: 3
maxReplicas: 10
metrics:
  - CPU: 70%
  - Memory: 80%
```

**前端HPA**
```yaml
minReplicas: 2
maxReplicas: 8
metrics:
  - CPU: 70%
  - Memory: 80%
```

## 压力测试

### 测试场景

1. **低负载**: 10并发用户
2. **中等负载**: 50并发用户
3. **高负载**: 100并发用户

### 运行测试

```powershell
cd stress-test

# 运行JMeter测试
jmeter -n -t test-plan.jmx -l results.jtl -e -o report

# 分析结果
python analyze_results.py results.jtl custom-report

# 查看报告
Start-Process custom-report/index.html
```

### 性能指标

- **响应时间**: P50、P90、P95、P99
- **吞吐量**: 每秒请求数
- **成功率**: 应 > 99%
- **资源使用**: CPU、内存

## 开发规范

### 代码风格

**JavaScript/Vue**
- 使用ES6+语法
- 2空格缩进
- 分号结尾
- 驼峰命名

**SQL**
- 大写关键字
- 表名小写下划线
- 字段名小写下划线

### Git提交规范

```
feat: 新功能
fix: 修复bug
docs: 文档更新
style: 代码格式
refactor: 重构
test: 测试相关
chore: 构建/工具相关
```

### API规范

- RESTful风格
- 统一响应格式
- 合理的HTTP状态码
- 输入验证

## 调试技巧

### 后端调试

```powershell
# 查看日志
docker-compose logs -f backend

# 进入容器
docker exec -it knowledge-cards-backend sh

# 测试API
Invoke-RestMethod -Uri http://localhost:3000/api/cards
```

### 前端调试

- Chrome DevTools
- Vue DevTools扩展
- Network面板查看API请求
- Console查看错误

### 数据库调试

```powershell
# 进入MySQL
docker exec -it knowledge-cards-mysql mysql -uroot -p

# 查看慢查询
SHOW FULL PROCESSLIST;

# 分析查询
EXPLAIN SELECT * FROM cards WHERE title LIKE '%test%';
```

## 常见问题

### Q: 端口被占用
```powershell
# 查看占用进程
netstat -ano | findstr "3000"

# 结束进程
Stop-Process -Id <PID>
```

### Q: Docker服务未启动
```powershell
# 启动Docker Desktop
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```

### Q: 数据库连接失败
1. 检查MySQL容器状态
2. 验证环境变量配置
3. 检查网络连接

### Q: 前端构建失败
1. 清除node_modules重新安装
2. 检查Node版本（需要14+）
3. 检查package.json依赖

## 最佳实践

### 开发环境
- 使用Docker Compose统一环境
- 配置热重载提高效率
- 使用环境变量管理配置

### 生产环境
- 使用多阶段构建减小镜像
- 配置健康检查
- 启用日志收集
- 定期备份数据

### 性能优化
- 使用连接池
- 添加缓存层
- 优化数据库查询
- 启用Gzip压缩

## 扩展开发

### 添加新功能

1. **后端添加API**
   - 在routes目录创建路由文件
   - 实现业务逻辑
   - 在index.js注册路由

2. **前端添加页面**
   - 在views目录创建组件
   - 在router配置路由
   - 调用API接口

3. **数据库添加表**
   - 编写migration脚本
   - 更新init.sql
   - 重启数据库

### 集成第三方服务

- **Redis缓存**: 提升查询性能
- **Elasticsearch**: 更强大的搜索
- **OSS存储**: 支持图片上传
- **消息队列**: 异步任务处理

## 贡献指南

1. Fork项目
2. 创建特性分支
3. 提交代码
4. 创建Pull Request

## 技术支持

- 项目文档: README.md
- 架构设计: docs/ARCHITECTURE.md
- K8s部署: k8s/README.md
- 压力测试: stress-test/README.md

## License

MIT License
