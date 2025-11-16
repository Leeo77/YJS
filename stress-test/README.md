# 压力测试指南

## 环境准备

### 1. 安装Apache JMeter
```bash
# Windows
# 下载JMeter: https://jmeter.apache.org/download_jmeter.cgi
# 解压到合适的位置，并将bin目录添加到PATH

# Linux/Mac
wget https://dlcdn.apache.org//jmeter/binaries/apache-jmeter-5.6.2.tgz
tar -xzf apache-jmeter-5.6.2.tgz
export PATH=$PATH:$PWD/apache-jmeter-5.6.2/bin
```

### 2. 安装Python依赖（用于结果分析）
```bash
pip install pandas matplotlib
```

## 运行压力测试

### 本地测试（Docker环境）
```bash
# 1. 启动应用
cd ..
docker-compose up -d

# 2. 等待服务就绪
sleep 30

# 3. 运行压力测试
cd stress-test
jmeter -n -t test-plan.jmx -l results.jtl -e -o report/

# 4. 分析结果
python analyze_results.py results.jtl custom-report/
```

### Kubernetes环境测试
```bash
# 1. 获取服务外部IP
kubectl get svc frontend

# 2. 修改测试计划中的HOST变量
# 编辑 test-plan.jmx，将HOST改为实际的服务IP

# 3. 运行测试
jmeter -n -t test-plan.jmx \
  -JHOST=<your-service-ip> \
  -JPORT=80 \
  -l results-k8s.jtl \
  -e -o report-k8s/

# 4. 分析结果
python analyze_results.py results-k8s.jtl report-k8s-custom/
```

## 测试场景说明

### 1. 低负载测试（10用户）
- **并发用户**: 10
- **持续时间**: 约5分钟
- **总请求数**: ~1,500
- **目标**: 验证基本功能和性能基线

### 2. 中等负载测试（50用户）
- **并发用户**: 50
- **持续时间**: 约5分钟
- **总请求数**: ~7,500
- **目标**: 测试正常业务负载下的性能

### 3. 高负载测试（100用户）
- **并发用户**: 100
- **持续时间**: 约5分钟
- **总请求数**: ~15,000
- **目标**: 测试系统极限和弹性伸缩能力

## 测试的API端点

1. **GET /api/cards** - 获取卡片列表
2. **GET /api/search?q=Docker** - 搜索卡片
3. **GET /api/tags** - 获取标签列表
4. **GET /api/graph** - 获取知识图谱数据

## 性能指标

### 关键指标
- **响应时间**: P50、P90、P95、P99
- **吞吐量**: 每秒请求数(RPS)
- **成功率**: 应 > 99%
- **错误率**: 应 < 1%

### 预期性能目标
| 负载级别 | 并发用户 | P95响应时间 | 吞吐量(RPS) |
|---------|---------|------------|------------|
| 低负载   | 10      | < 100ms    | > 50       |
| 中等负载 | 50      | < 200ms    | > 200      |
| 高负载   | 100     | < 500ms    | > 300      |

## 资源监控

### 监控容器资源使用
```bash
# Docker环境
docker stats

# Kubernetes环境
kubectl top pods
kubectl top nodes
```

### 监控数据库性能
```bash
# 进入MySQL容器
docker exec -it knowledge-cards-mysql mysql -uroot -p

# 查看慢查询
SHOW VARIABLES LIKE 'slow_query_log';
SHOW FULL PROCESSLIST;

# 查看连接数
SHOW STATUS LIKE 'Threads_connected';
```

## 结果分析

### 查看JMeter报告
```bash
# 在浏览器中打开
# Windows
start report/index.html

# Mac/Linux
open report/index.html
```

### 查看自定义分析报告
```bash
# 运行分析脚本后，打开生成的报告
start custom-report/index.html
```

### 报告内容
1. **响应时间分布图** - 查看响应时间集中区间
2. **响应时间时序图** - 观察性能随时间变化
3. **吞吐量图** - 系统处理能力分析
4. **请求类型对比** - 各API性能对比
5. **成功率图** - 系统稳定性评估
6. **百分位响应时间** - P50、P90、P95、P99分析

## 性能优化建议

### 应用层优化
1. 启用响应压缩（已配置）
2. 添加缓存层（Redis）
3. 数据库连接池调优
4. 异步处理非关键操作

### 数据库优化
1. 添加合适的索引
2. 查询优化
3. 读写分离
4. 分库分表

### 基础设施优化
1. 增加Pod副本数
2. 配置HPA自动伸缩
3. 使用CDN加速静态资源
4. 负载均衡配置优化

## 持续监控

### Prometheus + Grafana（可选）
```bash
# 部署监控堆栈
kubectl apply -f monitoring/prometheus.yaml
kubectl apply -f monitoring/grafana.yaml
```

### 应用指标收集
- 请求延迟
- 错误率
- 吞吐量
- 资源使用率

## 故障排查

### 常见问题
1. **连接超时**: 检查网络和服务状态
2. **高错误率**: 检查应用日志和数据库连接
3. **响应缓慢**: 检查数据库查询和资源使用

### 日志查看
```bash
# Docker
docker-compose logs -f backend

# Kubernetes
kubectl logs -f deployment/backend
kubectl logs -f deployment/frontend
```

## 注意事项

1. **生产环境测试**: 应在非高峰时段进行
2. **数据备份**: 测试前备份数据库
3. **渐进式加压**: 从低负载逐步增加
4. **监控资源**: 实时关注CPU、内存、网络
5. **及时停止**: 发现异常立即停止测试
