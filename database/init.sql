-- 设置客户端字符集
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 删除旧数据库（如果需要完全重新初始化）
-- DROP DATABASE IF EXISTS knowledge_cards;

-- 创建数据库
CREATE DATABASE IF NOT EXISTS knowledge_cards DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE knowledge_cards;

-- 如果表已存在，先删除旧数据
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS card_tags;
DROP TABLE IF EXISTS tags;
DROP TABLE IF EXISTS cards;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

-- 创建用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 创建卡片表
CREATE TABLE IF NOT EXISTS cards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_title (title),
    INDEX idx_created_at (created_at),
    INDEX idx_updated_at (updated_at),
    FULLTEXT INDEX idx_content (content)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 创建标签表
CREATE TABLE IF NOT EXISTS tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 创建卡片-标签关联表
CREATE TABLE IF NOT EXISTS card_tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    card_id INT NOT NULL,
    tag_id INT NOT NULL,
    UNIQUE KEY unique_card_tag (card_id, tag_id),
    FOREIGN KEY (card_id) REFERENCES cards(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    INDEX idx_card_id (card_id),
    INDEX idx_tag_id (tag_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入示例数据
-- 插入示例用户 (密码都是: password123，已加密)
INSERT INTO users (username, email, password) VALUES
('demo', 'demo@example.com', '$2b$10$rKvXYzqFGwGfL8h9HvvL3.qN0qYxL5Y5QZxK5Y8Y5Y8Y5Y8Y5Y8Y5e'),
('admin', 'admin@example.com', '$2b$10$rKvXYzqFGwGfL8h9HvvL3.qN0qYxL5Y5QZxK5Y8Y5Y8Y5Y8Y5Y8Y5e');

-- 插入示例卡片（关联到demo用户，user_id=1）
INSERT INTO cards (user_id, title, content) VALUES
(1, 'JavaScript ES6特性', 'ES6引入了许多新特性，包括箭头函数、模板字符串、解构赋值、Promise等。这些特性大大提升了JavaScript的开发效率和代码可读性。'),
(1, 'Docker容器化技术', 'Docker是一个开源的容器化平台，可以将应用程序及其依赖打包到轻量级、可移植的容器中。容器提供了一致的运行环境，简化了部署流程。'),
(1, 'RESTful API设计原则', 'RESTful API设计应遵循资源导向、统一接口、无状态、可缓存等原则。使用标准的HTTP方法（GET、POST、PUT、DELETE）进行CRUD操作。'),
(1, 'MySQL数据库优化', '数据库优化包括索引优化、查询优化、表结构优化等方面。合理使用索引可以大幅提升查询性能，但也要避免过度索引。'),
(1, 'Vue.js响应式原理', 'Vue.js通过数据劫持和发布-订阅模式实现响应式系统。使用Object.defineProperty（Vue 2）或Proxy（Vue 3）来监听数据变化。');

INSERT INTO tags (name) VALUES
('JavaScript'), ('前端开发'), ('ES6'),
('Docker'), ('容器化'), ('DevOps'),
('API'), ('RESTful'), ('后端开发'),
('MySQL'), ('数据库'), ('性能优化'),
('Vue.js'), ('响应式编程');

INSERT INTO card_tags (card_id, tag_id) VALUES
(1, 1), (1, 2), (1, 3),
(2, 4), (2, 5), (2, 6),
(3, 7), (3, 8), (3, 9),
(4, 10), (4, 11), (4, 12),
(5, 1), (5, 2), (5, 13), (5, 14);

-- 查看示例数据
SELECT 'Database initialized successfully!' AS message;
SELECT COUNT(*) AS card_count FROM cards;
SELECT COUNT(*) AS tag_count FROM tags;
