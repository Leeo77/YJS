# 知识卡片系统压力测试

本目录包含用于测试知识卡片系统性能的Python脚本和工具。

## 🚀 功能特性

### 核心功能
- ✅ 支持多种API端点的并发测试
- ✅ 模拟真实用户行为  
- ✅ 详细的性能指标统计
- ✅ 自动身份认证和会话管理
- ✅ JSON格式的测试报告（包含原始数据）

### 可视化增强
- 🆕 **双图表系统**: 主控制面板 + 独立趋势分析
- 🆕 **高密度数据优化**: 专为高并发和长时间测试设计
- 🆕 **详细统计面板**: 完整的性能评级和分析
- 🆕 **多维度图表**: 散点图、热力图、箱线图、百分位数趋势

### 测试工具
- 📊 `stress_test.py` - 基础压力测试（含可视化）
- 🎨 `enhanced_stress_test.py` - 增强版测试（美化界面）
- 📈 `trend_analyzer.py` - 独立趋势分析器
- 🔧 `simple_test.py` - 简化版快速测试

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行基础测试

```bash
# 基础压力测试
python stress_test.py

# 增强版压力测试（推荐）
python enhanced_stress_test.py

# 快速测试
python simple_test.py
```

### 3. 独立趋势分析

```bash
# 首先运行压力测试生成报告
python enhanced_stress_test.py --users 50 --duration 120

# 然后使用趋势分析器分析结果
python trend_analyzer.py test_report_20241215_143022.json

# 调整分析精度（更多时间窗口）
python trend_analyzer.py test_report_20241215_143022.json --bins 300
```

### 4. 自定义测试参数

```bash
# 增强版测试 - 完整参数示例
python enhanced_stress_test.py \
  --users 100 \
  --duration 300 \
  --ramp-up 30 \
  --url http://10.135.28.99:3000

# 基础测试参数
python stress_test.py -u 30 -d 60 --url http://localhost:3000

# 趋势分析器参数
python trend_analyzer.py report.json --bins 500 --no-outliers
```

## 📊 测试报告类型

### 1. 主控制面板 (Dashboard)
- 响应时间分布直方图
- 按端点的成功率对比
- 平均响应时间对比
- 简化响应时间趋势
- HTTP状态码分布饼图  
- 性能摘要统计面板

### 2. 详细趋势分析 (Trend Analysis)
- 完整响应时间散点图（所有请求）
- 滑动窗口平均趋势（含置信区间）
- 分时段箱线图
- 百分位数趋势（P50, P75, P90, P95, P99）
- 响应时间密度热力图
- 详细统计信息面板

## 🎯 使用场景

### 基础性能测试
```bash
python enhanced_stress_test.py --users 20 --duration 60
```
适用于：日常性能检查、功能验证

### 高并发压力测试
```bash
python enhanced_stress_test.py --users 200 --duration 600 --ramp-up 60
```
适用于：生产环境评估、容量规划

### 详细趋势分析
```bash
python trend_analyzer.py test_report_xxx.json --bins 300
```
适用于：性能问题诊断、趋势分析、异常检测

```bash
# 50个并发用户，测试120秒
python stress_test.py --users 50 --duration 120

# 使用公网IP地址测试（替换为您的实际公网IP）
python stress_test.py --url http://10.135.28.99:3000

# 使用华为云ECS公网IP示例
python stress_test.py --url http://123.456.789.123:3000

# 设置渐进启动时间
python stress_test.py --users 100 --ramp-up 15

# 完整测试示例（高负载）
python stress_test.py --url http://YOUR_PUBLIC_IP:3000 --users 100 --duration 300 --ramp-up 30
```

## 公网IP测试配置

### 🌐 获取公网IP

```bash
# 方法1: 使用curl
curl https://api.ipify.org

# 方法2: 使用PowerShell
Invoke-RestMethod https://api.ipify.org

# 方法3: 访问网站
# 浏览器打开: https://www.whatismyip.com/
```

### ⚙️ 服务器配置

如果要使用公网IP进行测试，需要确保：

1. **后端服务监听所有接口**

   ```javascript
   // 确保backend/src/index.js中：
   app.listen(PORT, '0.0.0.0', () => {
       console.log(`服务器运行在 http://0.0.0.0:${PORT}`);
   });
   ```
2. **防火墙开放端口**

   ```bash
   # Windows防火墙
   netsh advfirewall firewall add rule name="NodeJS-3000" dir=in action=allow protocol=TCP localport=3000

   # 华为云安全组规则
   # 在华为云控制台添加入方向规则：协议TCP，端口3000，源地址0.0.0.0/0
   ```
3. **CORS配置更新**

   ```bash
   # 修改backend/.env文件
   CORS_ORIGIN=*
   # 或指定具体的测试来源
   CORS_ORIGIN=http://localhost:8080,http://your-test-machine-ip:8080
   ```

### 🚀 使用示例

```bash
# 假设您的公网IP是 123.456.789.123
python stress_test.py --url http://123.456.789.123:3000 --users 50 --duration 120

# 如果使用华为云ECS，替换为实际的弹性公网IP
python stress_test.py --url http://your-ecs-public-ip:3000 --users 30 --duration 60
```

## 测试功能

### 📊 全面的API测试

- **用户认证**: 登录、获取用户信息
- **核心功能**: 卡片列表、标签管理、搜索功能
- **系统健康**: 健康检查接口

### 📈 性能指标

- **响应时间**: 平均、最小、最大、P95、P99
- **吞吐量**: 每秒请求数 (RPS)
- **成功率**: 各接口成功率统计
- **并发性能**: 多用户并发访问测试

### 📋 测试报告

- **JSON报告**: 详细的性能数据和统计信息
- **可视化图表**: 6种不同维度的性能图表
- **实时监控**: 测试过程中的实时日志

## 参数说明

| 参数       | 简写 | 默认值                | 说明                     |
| ---------- | ---- | --------------------- | ------------------------ |
| --users    | -u   | 20                    | 并发用户数               |
| --duration | -d   | 60                    | 测试持续时间(秒)         |
| --url      |      | http://localhost:3000 | 服务器地址（支持公网IP） |
| --ramp-up  |      | 5                     | 渐进启动时间(秒)         |

## 输出文件

### 测试报告 (JSON)

- 文件名: `test_report_YYYYMMDD_HHMMSS.json`
- 包含详细的统计数据和性能指标

### 可视化图表 (PNG)

- 文件名: `test_report_YYYYMMDD_HHMMSS.png`
- 包含6个关键性能图表:
  1. **响应时间分布** - 直方图显示响应时间分布情况
  2. **各接口成功率** - 柱状图对比各API成功率
  3. **平均响应时间对比** - 各接口性能对比
  4. **响应时间趋势** - 时间序列显示性能变化
  5. **HTTP状态码分布** - 饼图显示请求结果分布
  6. **性能指标汇总** - 关键指标总览

## 测试策略

### 🚀 渐进式加载

- 用户不会同时启动，而是在ramp-up时间内逐渐增加
- 避免系统瞬时过载，更接近真实场景

### 🔄 真实用户行为模拟

- 每个请求之间有1-3秒的随机等待
- 模拟真实用户的浏览行为

### 🔐 认证处理

- 自动获取JWT令牌
- 为需要认证的接口自动添加Authorization头

## 性能基准

### 良好性能指标

- **平均响应时间**: < 200ms
- **P95响应时间**: < 500ms
- **成功率**: > 99%
- **吞吐量**: > 100 RPS

### 警告指标

- **平均响应时间**: 200-500ms
- **P95响应时间**: 500-1000ms
- **成功率**: 95-99%

### 需要优化

- **平均响应时间**: > 500ms
- **P95响应时间**: > 1000ms
- **成功率**: < 95%

## 故障排除

### 常见问题

1. **连接失败**

   ```
   确保后端服务已启动
   检查服务器地址是否正确
   验证网络连接
   ```
2. **认证失败**

   ```
   确认demo用户存在
   检查密码是否为123456
   验证JWT配置正确
   ```
3. **依赖包错误**

   ```bash
   pip install --upgrade -r requirements.txt
   ```

## 扩展测试

### 添加新的测试接口

在 `get_test_endpoints()` 函数中添加新的接口配置:

```python
{
    "name": "新接口名称",
    "path": "/api/new-endpoint",
    "method": "POST",
    "data": {"key": "value"},
    "auth_required": True
}
```

### 自定义测试场景

修改 `user_session()` 方法来实现特定的用户行为模式。

---

**注意**: 运行压力测试前，请确保:

1. 后端服务正在运行
2. 数据库连接正常
3. 有足够的系统资源
4. 已安装所有依赖包
