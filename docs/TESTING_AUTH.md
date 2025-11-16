# 用户认证功能测试指南

## 快速测试步骤

### 1. 启动应用

#### 方式一：使用启动脚本
```powershell
.\start-local.ps1
```

#### 方式二：手动启动
```powershell
# 终端1 - 启动后端
cd backend
npm run dev

# 终端2 - 启动前端
cd frontend
npm run dev
```

### 2. 测试用户注册

1. 浏览器访问 http://localhost:5173
2. 应该自动跳转到登录页面 `/login`
3. 点击"立即注册"
4. 填写注册信息：
   - 用户名：testuser
   - 邮箱：test@example.com
   - 密码：test123456
   - 确认密码：test123456
5. 点击"注册"
6. 注册成功后应该自动登录并跳转到首页

### 3. 测试创建卡片

1. 在首页点击"创建卡片"
2. 填写卡片信息：
   - 标题：测试卡片1
   - 内容：这是我的第一张卡片
   - 标签：测试, Vue.js
3. 保存卡片
4. 确认卡片显示在列表中

### 4. 测试用户隔离

1. 点击右上角的用户菜单
2. 点击"退出登录"
3. 使用另一个测试账户登录：
   - 用户名：demo
   - 密码：password123
4. 确认看不到 testuser 创建的卡片
5. 创建新卡片确认只能看到自己的数据

### 5. 测试所有功能

#### 卡片管理
- ✅ 创建卡片
- ✅ 查看卡片列表（只显示自己的）
- ✅ 编辑卡片
- ✅ 删除卡片

#### 标签管理
- ✅ 查看标签列表（只显示自己使用的标签）
- ✅ 点击标签查看相关卡片

#### 搜索功能
- ✅ 搜索自己的卡片
- ✅ 确认搜索结果中没有其他用户的卡片

#### 知识图谱
- ✅ 查看自己的知识图谱
- ✅ 确认图谱中只有自己的卡片和标签

## API 测试

### 使用 curl 测试

#### 1. 注册
```bash
curl -X POST http://localhost:3000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"apitest","email":"api@test.com","password":"123456"}'
```

#### 2. 登录
```bash
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"demo","password":"password123"}'
```

保存返回的 token。

#### 3. 获取卡片（需要认证）
```bash
curl -X GET http://localhost:3000/api/cards \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

#### 4. 创建卡片（需要认证）
```bash
curl -X POST http://localhost:3000/api/cards \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{"title":"API测试卡片","content":"通过API创建","tags":["API","测试"]}'
```

### 使用 Postman 测试

1. 导入请求集合：
   - 新建 Collection: "知识卡片API"
   
2. 配置环境变量：
   - `base_url`: http://localhost:3000
   - `token`: (登录后设置)

3. 添加请求：
   - POST {{base_url}}/api/auth/register
   - POST {{base_url}}/api/auth/login (保存token到环境变量)
   - GET {{base_url}}/api/auth/me
   - GET {{base_url}}/api/cards
   - POST {{base_url}}/api/cards
   - PUT {{base_url}}/api/cards/:id
   - DELETE {{base_url}}/api/cards/:id

4. 在需要认证的请求中添加 Header：
   - Key: Authorization
   - Value: Bearer {{token}}

## 安全测试

### 1. 测试未授权访问
```bash
# 不带token访问受保护的API，应该返回 401
curl -X GET http://localhost:3000/api/cards
```

预期结果：
```json
{"error":"未提供认证令牌"}
```

### 2. 测试无效token
```bash
# 使用无效token，应该返回 401
curl -X GET http://localhost:3000/api/cards \
  -H "Authorization: Bearer invalid_token"
```

预期结果：
```json
{"error":"无效的认证令牌"}
```

### 3. 测试跨用户操作
1. 使用用户A登录并创建一张卡片，记录卡片ID
2. 使用用户B的token尝试修改用户A的卡片
3. 应该返回 404 或修改失败

## 性能测试

### 更新 JMeter 测试计划

在原有的压力测试中添加登录步骤：

1. 添加"HTTP请求" - 登录
   - 方法：POST
   - 路径：/api/auth/login
   - Body: {"username":"demo","password":"password123"}

2. 添加"JSON提取器" - 提取token
   - Variable name: token
   - JSON Path: $.token

3. 在后续请求中添加 HTTP Header Manager
   - Name: Authorization
   - Value: Bearer ${token}

4. 运行测试验证性能

## 常见问题排查

### 问题1：无法注册 - "用户名已存在"
**解决**：使用不同的用户名，或删除数据库中的测试数据

### 问题2：登录后立即跳转回登录页
**解决**：检查浏览器控制台，可能是token保存失败或API请求失败

### 问题3：看到其他用户的数据
**解决**：检查后端路由是否正确添加了 `user_id` 过滤

### 问题4：401 Unauthorized 错误
**解决**：
1. 检查 token 是否正确存储在 localStorage
2. 检查 API 请求是否包含 Authorization header
3. 检查 JWT_SECRET 环境变量是否配置

### 问题5：CORS 错误
**解决**：检查后端 `.env` 文件中的 `CORS_ORIGIN` 是否设置为前端地址

## 测试检查清单

### 后端功能
- [ ] 用户注册成功
- [ ] 密码正确加密（bcrypt）
- [ ] 登录返回有效的JWT token
- [ ] Token验证中间件工作正常
- [ ] 所有受保护的路由需要认证
- [ ] 数据按用户正确隔离

### 前端功能
- [ ] 登录页面显示正常
- [ ] 注册页面显示正常
- [ ] 表单验证工作正常
- [ ] Token正确保存到localStorage
- [ ] 路由守卫正确跳转
- [ ] 退出登录清除token
- [ ] 用户菜单显示当前用户名

### 用户体验
- [ ] 页面跳转流畅
- [ ] 错误消息友好
- [ ] 加载状态显示
- [ ] 按钮点击后有反馈

### 安全性
- [ ] 密码不以明文传输
- [ ] 密码在数据库中加密存储
- [ ] Token过期后自动跳转登录
- [ ] 无法访问其他用户的数据
- [ ] SQL注入防护
- [ ] XSS防护

## 下一步

测试通过后，可以：

1. 更新 README.md 添加用户认证说明
2. 更新压力测试脚本
3. 构建 Docker 镜像测试
4. 部署到 Kubernetes 测试
5. 编写单元测试和集成测试
