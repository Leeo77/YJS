-- 初始化数据库并插入丰富的测试数据（单个 demo 用户）
-- 使用说明：将此文件挂载到 MySQL 容器并执行，将会清空并重建 `knowledge_cards` 数据库

-- 客户端字符集
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS knowledge_cards DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE knowledge_cards;

-- 关闭外键检查以安全删除表
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS card_tags;
DROP TABLE IF EXISTS tags;
DROP TABLE IF EXISTS cards;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

-- 用户表
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 卡片表
CREATE TABLE cards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 标签表
CREATE TABLE tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 卡片-标签关联表
CREATE TABLE card_tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    card_id INT NOT NULL,
    tag_id INT NOT NULL,
    UNIQUE KEY unique_card_tag (card_id, tag_id),
    FOREIGN KEY (card_id) REFERENCES cards(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入 demo 用户（密码：123456）
INSERT INTO users (username, email, password) VALUES 
('demo', 'demo@example.com', '$2b$10$.AgMSdH4rfQy.etUdHQdw.u9h3sEcZjcqEFbQZo/btLZWvvYlqu0K');

-- 插入标签
INSERT INTO tags (name) VALUES
('前端'),('后端'),('数据库'),('算法'),('数据结构'),('网络'),('安全'),('测试'),('性能'),('优化'),
('Vue'),('React'),('Angular'),('Node.js'),('Express'),('Koa'),('MySQL'),('Postgres'),('MongoDB'),('Redis'),
('Docker'),('Kubernetes'),('CI/CD'),('DevOps'),('AI'),('机器学习'),('深度学习'),('NLP'),('计算机视觉'),('架构设计');

-- 插入卡片
INSERT INTO cards (user_id, title, content) VALUES
(1, '前端性能优化指南', '减少重排/重绘、使用虚拟列表、按需加载资源、图片懒加载、减少长任务，使用 web workers 等。'),
(1, 'React 渐进式迁移策略', '如何在大型项目中平滑从类组件迁移到函数组件和 hooks。'),
(1, 'Vue3 Composition API 实战', '使用 Composition API 组织复杂组件逻辑，提高可复用性。'),
(1, 'Node.js 流与缓冲区', '流（streams）用于处理大文件或网络数据，避免占用过多内存。'),
(1, 'Express 中间件设计', '如何编写可复用的中间件、错误处理中间件及认证中间件。'),
(1, 'MySQL 索引使用注意事项', '选择合适索引类型、避免在低基数列上建立索引、复合索引顺序等。'),
(1, 'Postgres 与 JSONB', 'JSONB 提供高效的 JSON 存储与查询能力，适合半结构化数据场景。'),
(1, 'Redis 缓存策略', '缓存穿透、缓存雪崩、缓存击穿的防护与合理失效策略。'),
(1, 'Dockerfile 最佳实践', '尽量使用多阶段构建、指定基础镜像版本、减小镜像体积、避免在镜像中存放敏感信息。'),
(1, 'Kubernetes Pod 与 Deployment', '控制器类型、滚动更新、就绪探针与存活探针的配置。'),
(1, '持续集成 CI 流程概述', '代码质量检查、单元测试、构建镜像、发布到镜像仓库的标准流程。'),
(1, '微服务设计原则', '服务划分、接口契约、容错设计、服务发现与负载均衡。'),
(1, 'REST vs GraphQL', '两者的优点和适用场景对比，如何选择 API 设计方案。'),
(1, 'OAuth2 与 JWT 的结合', 'OAuth2 授权流程、JWT 的使用与刷新策略、安全性注意事项。'),
(1, '消息队列 RabbitMQ 用法', '工作队列、发布/订阅、确认机制与死信队列的应用场景。'),
(1, '日志与监控体系', '结构化日志、链路追踪、Prometheus + Grafana 指标监控。'),
(1, '数据库分库分表策略', '按业务或按哈希分片，读写分离与中间件选择。'),
(1, '前端安全：XSS 与 CSRF', '防护策略：输入输出编码、Content Security Policy、同源策略与 CSRF Token。'),
(1, '前端工程化：构建与打包', 'webpack/rollup/vite 的对比与生产配置优化技巧。'),
(1, 'TypeScript 实战技巧', '类型设计、泛型地图、类型守卫及与现有 JS 项目迁移策略。'),
(1, 'Nginx 反向代理与负载均衡', '配置 upstream、健康检查、缓存与 SSL 终端。'),
(1, '数据库事务与隔离级别', '事务 ACID 特性、常见隔离级别及幻读、不可重复读的说明。'),
(1, '搜索引擎 ElasticSearch 概述', '倒排索引、分片、副本、查询与聚合的基本原理。'),
(1, '持续部署到云平台', '如何安全自动化地将镜像推送到生产环境并进行回滚。'),
(1, '高并发系统限流降级', '令牌桶、漏桶算法与服务降级策略示例。'),
(1, '异步编程实战：Promise 与 async/await', '错误处理、并发控制与性能优化方法。'),
(1, 'WebSocket 与实时通信', '长连接的实现、心跳检测与消息路由策略。'),
(1, 'Graph 数据库简介', '适用于关系密集型的数据建模与遍历查询。'),
(1, '密码学基础与哈希', '对称加密与非对称加密、常用哈希函数与盐值的重要性。'),
(1, '容器安全与镜像扫描', '基础镜像尽量最小、定期扫描镜像漏洞、使用白名单策略。'),
(1, '服务熔断 Hystrix 思想', '断路器模式用于保护下游服务，避免连锁故障。'),
(1, '前端可访问性基础', '语义化标签、aria 属性与键盘导航支持。'),
(1, '性能调试工具链', 'Chrome DevTools、Lighthouse、wrk 等工具的使用场景。'),
(1, '模型压缩与加速', '深度学习模型量化、蒸馏与剪枝技术概览。'),
(1, '分布式追踪 Jaeger 使用示例', '如何在微服务中串联请求并分析延迟来源。');

-- 插入标签关联
INSERT INTO card_tags (card_id, tag_id) VALUES
(1,1),(1,9),(1,10),
(2,12),(2,1),
(3,11),(3,1),
(4,14),(4,2),
(5,14),(5,15),(5,2),
(6,17),(6,3),(6,10),
(7,18),(7,3),
(8,20),(8,3),(8,10),
(9,21),(9,24),
(10,22),(10,24),
(11,23),(11,24),
(12,30),(12,2),
(13,2),
(14,7),(14,2),
(15,2),(15,3),
(16,3),(16,9),
(17,3),(17,10),
(18,1),(18,7),
(19,1),(19,2),
(20,1),(20,2),
(21,2),(21,6),
(22,3),(22,17),
(23,3),(23,10),
(24,24),(24,23),
(25,2),(25,9),
(26,2),(26,14),
(27,6),(27,2),
(28,3),(28,19),
(29,7),(29,2),
(30,21),(30,7),
(31,2),(31,30),
(32,1),(32,8),
(33,9),(33,8),
(34,25),(34,26),
(35,24),(35,30);

-- 显示统计
SELECT '数据库初始化完成' AS status;
SELECT COUNT(*) AS 用户数 FROM users;
SELECT COUNT(*) AS 卡片数 FROM cards;
SELECT COUNT(*) AS 标签数 FROM tags;
SELECT COUNT(*) AS 标签关联数 FROM card_tags;
