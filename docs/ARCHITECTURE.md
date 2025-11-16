# 架构设计文档

## 系统架构

### 整体架构图
```
┌─────────────────────────────────────────────────────────────┐
│                         用户层                               │
│                    (Web Browser)                            │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      负载均衡层                              │
│              (CCE LoadBalancer / ELB)                       │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        ▼                         ▼
┌──────────────┐          ┌──────────────┐
│   前端服务    │          │   后端服务    │
│  (Frontend)  │          │  (Backend)   │
│              │          │              │
│  Vue.js 3    │◄────────►│  Node.js     │
│  Nginx       │          │  Express     │
│  (2-8副本)   │          │  (3-10副本)  │
└──────────────┘          └───────┬──────┘
                                  │
                          ┌───────┴────────┐
                          ▼                ▼
                   ┌──────────┐    ┌──────────┐
                   │  MySQL   │    │  Redis   │
                   │ (主/从)   │    │  (缓存)   │
                   └──────────┘    └──────────┘
```

## 技术栈详解

### 前端技术栈
- **Vue.js 3**: 渐进式JavaScript框架
- **Element Plus**: UI组件库
- **D3.js**: 数据可视化（知识图谱）
- **Axios**: HTTP客户端
- **Vue Router**: 路由管理
- **Pinia**: 状态管理

### 后端技术栈
- **Node.js**: JavaScript运行时
- **Express**: Web框架
- **MySQL**: 关系型数据库
- **mysql2**: MySQL驱动
- **Express Validator**: 请求验证

### 基础设施
- **Docker**: 容器化
- **Kubernetes**: 容器编排
- **Nginx**: Web服务器/反向代理
- **Helm**: Kubernetes包管理（可选）

## 数据库设计

### ER图
```
┌────────────┐         ┌──────────────┐         ┌────────────┐
│   cards    │         │  card_tags   │         │    tags    │
├────────────┤         ├──────────────┤         ├────────────┤
│ id (PK)    │◄───────►│ card_id (FK) │◄───────►│ id (PK)    │
│ title      │         │ tag_id (FK)  │         │ name       │
│ content    │         └──────────────┘         └────────────┘
│ created_at │
│ updated_at │
└────────────┘
```

### 表结构

#### cards表
```sql
CREATE TABLE cards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_title (title),
    INDEX idx_created_at (created_at),
    FULLTEXT INDEX idx_content (content)
);
```

#### tags表
```sql
CREATE TABLE tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    INDEX idx_name (name)
);
```

#### card_tags表
```sql
CREATE TABLE card_tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    card_id INT NOT NULL,
    tag_id INT NOT NULL,
    UNIQUE KEY unique_card_tag (card_id, tag_id),
    FOREIGN KEY (card_id) REFERENCES cards(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
);
```

## API设计

### RESTful API端点

#### 卡片管理
```
GET    /api/cards          获取卡片列表（分页）
GET    /api/cards/:id      获取单个卡片
POST   /api/cards          创建卡片
PUT    /api/cards/:id      更新卡片
DELETE /api/cards/:id      删除卡片
```

#### 标签管理
```
GET    /api/tags                获取所有标签
GET    /api/tags/:name/cards    根据标签获取卡片
```

#### 搜索
```
GET    /api/search?q=keyword    全文搜索
```

#### 知识图谱
```
GET    /api/graph              获取全局图谱
GET    /api/graph/card/:id     获取卡片关联图谱
```

### 请求/响应示例

#### 创建卡片
**请求**
```json
POST /api/cards
Content-Type: application/json

{
  "title": "Docker入门",
  "content": "Docker是一个容器化平台...",
  "tags": ["Docker", "容器化", "DevOps"]
}
```

**响应**
```json
{
  "id": 123,
  "message": "Card created successfully"
}
```

#### 获取卡片列表
**请求**
```
GET /api/cards?page=1&limit=20
```

**响应**
```json
{
  "data": [
    {
      "id": 1,
      "title": "JavaScript ES6特性",
      "content": "ES6引入了许多新特性...",
      "tags": ["JavaScript", "ES6"],
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 100
  }
}
```

## 部署架构

### Kubernetes资源配置

#### Deployment
- **Backend**: 3-10副本（HPA自动伸缩）
- **Frontend**: 2-8副本（HPA自动伸缩）
- **MySQL**: 1副本（StatefulSet）

#### Service
- **frontend**: LoadBalancer（公网访问）
- **backend**: ClusterIP（内部访问）
- **mysql**: ClusterIP（内部访问）

#### HPA配置
```yaml
# Backend HPA
minReplicas: 3
maxReplicas: 10
metrics:
  - CPU: 70%
  - Memory: 80%

# Frontend HPA
minReplicas: 2
maxReplicas: 8
metrics:
  - CPU: 70%
  - Memory: 80%
```

### 资源配置

#### Backend Pod
```yaml
resources:
  requests:
    memory: "256Mi"
    cpu: "250m"
  limits:
    memory: "512Mi"
    cpu: "500m"
```

#### Frontend Pod
```yaml
resources:
  requests:
    memory: "128Mi"
    cpu: "100m"
  limits:
    memory: "256Mi"
    cpu: "200m"
```

## 性能优化

### 前端优化
1. **代码分割**: 路由懒加载
2. **资源压缩**: Gzip压缩
3. **缓存策略**: 静态资源缓存
4. **CDN加速**: 静态资源CDN

### 后端优化
1. **数据库连接池**: 最大10个连接
2. **查询优化**: 使用索引
3. **响应压缩**: Gzip中间件
4. **健康检查**: 轻量级端点

### 数据库优化
1. **索引策略**: 
   - title列索引（频繁查询）
   - 全文索引（搜索）
   - 外键索引（关联查询）
2. **查询优化**: 避免N+1查询
3. **连接池**: 复用连接

## 安全设计

### 应用安全
1. **CORS**: 配置允许的源
2. **Helmet**: HTTP安全头
3. **输入验证**: Express Validator
4. **SQL注入防护**: 参数化查询

### 基础设施安全
1. **Network Policy**: Pod间网络隔离
2. **RBAC**: Kubernetes权限控制
3. **Secret管理**: 敏感信息加密
4. **镜像扫描**: 定期扫描漏洞

## 监控和日志

### 监控指标
- **应用指标**: 请求量、响应时间、错误率
- **系统指标**: CPU、内存、网络
- **业务指标**: 卡片数量、用户活跃度

### 日志收集
- **应用日志**: Morgan日志中间件
- **系统日志**: Kubernetes日志
- **审计日志**: 操作记录

## 容灾和备份

### 高可用
- **多副本部署**: 避免单点故障
- **健康检查**: 自动重启故障Pod
- **自动伸缩**: 应对流量峰值

### 数据备份
- **定期备份**: 每日备份数据库
- **备份存储**: 云存储服务
- **恢复测试**: 定期验证备份

## 持续集成/持续部署

### CI/CD流程
```
代码提交 → 自动测试 → 构建镜像 → 推送仓库 → 部署到K8s → 健康检查
```

### 部署策略
- **滚动更新**: 零停机部署
- **金丝雀发布**: 灰度发布
- **回滚机制**: 快速回滚

## 扩展性设计

### 水平扩展
- **无状态设计**: 应用层无状态
- **负载均衡**: Service自动分发
- **数据库**: 读写分离、分库分表

### 功能扩展
- **插件系统**: 支持第三方插件
- **API版本**: 向后兼容
- **微服务拆分**: 按需拆分服务

## 成本优化

### 资源优化
- **合理配额**: 按需分配资源
- **自动伸缩**: 闲时缩容
- **资源池化**: 共享基础资源

### 运维优化
- **自动化**: 减少人工干预
- **监控告警**: 提前发现问题
- **容量规划**: 避免资源浪费
