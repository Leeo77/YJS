# Kubernetes部署指南

## 前置条件

1. **Kubernetes集群**: 华为云CCE或其他Kubernetes集群
2. **kubectl**: 已配置并连接到集群
3. **Docker镜像**: 已构建并推送到镜像仓库

## 构建和推送Docker镜像

### 1. 构建镜像
```bash
# 构建后端镜像
cd backend
docker build -t your-registry/knowledge-cards-backend:v1.0 .

# 构建前端镜像
cd ../frontend
docker build -t your-registry/knowledge-cards-frontend:v1.0 .
```

### 2. 推送到镜像仓库
```bash
# 登录镜像仓库（华为云SWR示例）
docker login swr.cn-north-4.myhuaweicloud.com

# 推送镜像
docker push your-registry/knowledge-cards-backend:v1.0
docker push your-registry/knowledge-cards-frontend:v1.0
```

## 部署到Kubernetes

### 1. 创建命名空间（可选）
```bash
kubectl create namespace knowledge-cards
kubectl config set-context --current --namespace=knowledge-cards
```

### 2. 配置密钥
```bash
# 修改 k8s/configmap.yaml 中的配置
# 修改 k8s/deployment.yaml 中的镜像地址

# 更新数据库密码
kubectl create secret generic backend-secret \
  --from-literal=DB_PASSWORD=your_secure_password
```

### 3. 部署数据库持久化
```bash
kubectl apply -f k8s/pvc.yaml
```

### 4. 部署ConfigMap和Secret
```bash
kubectl apply -f k8s/configmap.yaml
```

### 5. 部署应用
```bash
kubectl apply -f k8s/deployment.yaml
```

### 6. 创建服务
```bash
kubectl apply -f k8s/service.yaml
```

### 7. 配置自动伸缩
```bash
# 确保Metrics Server已安装
kubectl apply -f k8s/hpa.yaml
```

## 验证部署

### 1. 检查Pod状态
```bash
kubectl get pods
kubectl get pods -w  # 监视Pod状态变化
```

### 2. 检查服务
```bash
kubectl get svc
kubectl get svc frontend  # 获取前端服务的外部IP
```

### 3. 检查HPA
```bash
kubectl get hpa
kubectl describe hpa backend-hpa
kubectl describe hpa frontend-hpa
```

### 4. 查看日志
```bash
kubectl logs -f deployment/backend
kubectl logs -f deployment/frontend
kubectl logs -f deployment/mysql
```

## 访问应用

### 方法1: LoadBalancer（推荐）
```bash
# 获取前端服务的外部IP
kubectl get svc frontend

# 访问应用
# http://<EXTERNAL-IP>
```

### 方法2: NodePort
```bash
# 修改 k8s/service.yaml，将frontend服务类型改为NodePort
# 获取NodePort端口
kubectl get svc frontend

# 访问应用
# http://<NODE-IP>:<NODE-PORT>
```

### 方法3: Ingress（生产推荐）
创建 `k8s/ingress.yaml`:
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: knowledge-cards-ingress
  annotations:
    kubernetes.io/ingress.class: nginx
spec:
  rules:
  - host: knowledge-cards.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend
            port:
              number: 80
```

```bash
kubectl apply -f k8s/ingress.yaml
```

## 监控和维护

### 查看资源使用
```bash
kubectl top nodes
kubectl top pods
```

### 扩缩容
```bash
# 手动扩容
kubectl scale deployment backend --replicas=5
kubectl scale deployment frontend --replicas=3

# 查看自动伸缩状态
kubectl get hpa -w
```

### 滚动更新
```bash
# 更新镜像
kubectl set image deployment/backend \
  backend=your-registry/knowledge-cards-backend:v1.1

kubectl set image deployment/frontend \
  frontend=your-registry/knowledge-cards-frontend:v1.1

# 查看更新状态
kubectl rollout status deployment/backend
kubectl rollout status deployment/frontend
```

### 回滚
```bash
# 查看历史版本
kubectl rollout history deployment/backend

# 回滚到上一个版本
kubectl rollout undo deployment/backend

# 回滚到指定版本
kubectl rollout undo deployment/backend --to-revision=2
```

## 数据库管理

### 初始化数据库
```bash
# 数据库会在首次启动时自动初始化
# 如需手动初始化，可以：

# 1. 进入MySQL Pod
kubectl exec -it deployment/mysql -- bash

# 2. 连接MySQL
mysql -uroot -p

# 3. 执行初始化SQL
SOURCE /docker-entrypoint-initdb.d/init.sql;
```

### 数据备份
```bash
# 导出数据
kubectl exec deployment/mysql -- \
  mysqldump -uroot -pyour_password knowledge_cards \
  > backup-$(date +%Y%m%d).sql

# 导入数据
kubectl exec -i deployment/mysql -- \
  mysql -uroot -pyour_password knowledge_cards \
  < backup.sql
```

## 性能优化

### 1. 资源配置调优
根据实际负载调整 `deployment.yaml` 中的资源限制：
```yaml
resources:
  requests:
    memory: "256Mi"
    cpu: "250m"
  limits:
    memory: "512Mi"
    cpu: "500m"
```

### 2. HPA参数调优
调整 `hpa.yaml` 中的阈值和副本数：
```yaml
minReplicas: 3
maxReplicas: 10
averageUtilization: 70  # 调整CPU目标利用率
```

### 3. 数据库优化
- 增加连接池大小
- 配置主从复制
- 使用云数据库服务（如华为云RDS）

### 4. 缓存层
添加Redis缓存（可选）:
```bash
# 部署Redis
kubectl apply -f k8s/redis-deployment.yaml

# 修改后端代码集成Redis
```

## 故障排查

### Pod无法启动
```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
kubectl get events --sort-by=.metadata.creationTimestamp
```

### 服务无法访问
```bash
# 检查Service
kubectl get svc
kubectl describe svc frontend

# 检查Endpoints
kubectl get endpoints

# 测试Pod网络
kubectl run test-pod --image=busybox -it --rm -- wget -O- http://backend:3000/health
```

### 数据库连接问题
```bash
# 检查MySQL Pod
kubectl get pod -l app=mysql
kubectl logs deployment/mysql

# 测试连接
kubectl run mysql-client --image=mysql:8.0 -it --rm -- \
  mysql -h mysql -uroot -p
```

## 清理资源

### 删除应用
```bash
kubectl delete -f k8s/hpa.yaml
kubectl delete -f k8s/service.yaml
kubectl delete -f k8s/deployment.yaml
kubectl delete -f k8s/configmap.yaml
kubectl delete -f k8s/pvc.yaml
kubectl delete secret backend-secret
```

### 删除命名空间
```bash
kubectl delete namespace knowledge-cards
```

## 生产环境建议

1. **使用云数据库**: 使用华为云RDS MySQL代替容器化MySQL
2. **配置Ingress**: 使用域名和SSL证书
3. **启用监控**: 部署Prometheus和Grafana
4. **配置日志**: 集成ELK或云日志服务
5. **备份策略**: 定期备份数据库和配置
6. **安全加固**: 
   - 使用Network Policy
   - 配置RBAC
   - 定期更新镜像
   - 扫描安全漏洞

## 华为云CCE特定配置

### 使用SWR镜像仓库
```bash
# 创建Secret用于拉取私有镜像
kubectl create secret docker-registry swr-secret \
  --docker-server=swr.cn-north-4.myhuaweicloud.com \
  --docker-username=<username> \
  --docker-password=<password>

# 在deployment.yaml中添加
spec:
  imagePullSecrets:
  - name: swr-secret
```

### 使用ELB负载均衡
```yaml
# 在service.yaml中添加注解
metadata:
  annotations:
    kubernetes.io/elb.class: union
    kubernetes.io/elb.autocreate: '{"type":"public","bandwidth_name":"cce-bandwidth"}'
```

### 使用EVS存储卷
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mysql-pvc
spec:
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
  storageClassName: csi-disk
```

## 持续集成/持续部署

### GitLab CI/CD示例
创建 `.gitlab-ci.yml`:
```yaml
stages:
  - build
  - deploy

build:
  stage: build
  script:
    - docker build -t $REGISTRY/backend:$CI_COMMIT_SHA ./backend
    - docker push $REGISTRY/backend:$CI_COMMIT_SHA

deploy:
  stage: deploy
  script:
    - kubectl set image deployment/backend backend=$REGISTRY/backend:$CI_COMMIT_SHA
```

## 技术支持

- Kubernetes文档: https://kubernetes.io/docs/
- 华为云CCE文档: https://support.huaweicloud.com/cce/
- 项目Issues: [提交问题]
