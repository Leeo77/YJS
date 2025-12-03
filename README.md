```Mermaid
graph TB
    %% 样式定义
    classDef user fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef cloud fill:#f9f9f9,stroke:#666,stroke-width:2px,stroke-dasharray:5 5;
    classDef k8s fill:#326ce5,stroke:#326ce5,stroke-width:2px,color:#fff;
    classDef component fill:#e3f2fd,stroke:#1565c0,stroke-width:1px;
    classDef db fill:#fff3e0,stroke:#ef6c00,stroke-width:2px;
    classDef ext fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px;

    %% 根节点
    User(("👤 用户 (User)")):::user

    %% 华为云总容器（统一方向为LR，避免嵌套TB冲突）
    subgraph HuaweiCloud["☁️ 华为云 (Huawei Cloud)"]
        direction LR
  
        %% 华为云基础服务
        ELB["⚖️ 弹性负载均衡 (ELB)<br/>公网入口 / 7层负载均衡"]:::component
        SWR[("📦 容器镜像服务 (SWR)<br/>镜像托管")]:::ext
        RDS[("🗄️ RDS for MySQL<br/>主备高可用")]:::db

        %% CCE/K8s集群（子容器）
        subgraph CCE["☸️ 云容器引擎 (CCE)"]
            direction TB
            Ingress["🌐 Ingress Controller<br/>Nginx 路由分发"]:::k8s
      
            %% 前端层
            FeSvc["Service: frontend<br/>ClusterIP"]:::k8s
            FePod["Pod: Vue.js + Nginx<br/>静态资源"]:::component
      
            %% 后端层
            BeSvc["Service: backend<br/>ClusterIP"]:::k8s
            BePod["Pod: Node.js + Express<br/>业务API"]:::component
            HPA["📈 HPA<br/>水平自动伸缩"]:::k8s
        end
    end

    %% 核心连线（简化层级，避免嵌套解析失败）
    User --> ELB
    ELB --> Ingress
    Ingress --> FeSvc
    Ingress --> BeSvc
    FeSvc --> FePod
    BeSvc --> BePod
    HPA -.-> BePod
    BePod --> RDS
    SWR -.-> FePod
    SWR -.-> BePod

    %% 强制标注容器样式（兼容低版本编辑器）
    class HuaweiCloud cloud;
```
