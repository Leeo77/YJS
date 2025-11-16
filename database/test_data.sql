-- 设置字符集
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

DELETE FROM card_tags;
DELETE FROM cards;
DELETE FROM tags;
ALTER TABLE cards AUTO_INCREMENT = 1;
ALTER TABLE tags AUTO_INCREMENT = 1;
ALTER TABLE card_tags AUTO_INCREMENT = 1;

-- 确保 demo 用户存在（如已存在则忽略错误）
-- INSERT IGNORE INTO users (id, username, email, password) VALUES
-- (1, 'demo', 'demo@example.com', '$2b$10$rKvXYzqFGwGfL8h9HvvL3.qN0qYxL5Y5QZxK5Y8Y5Y8Y5Y8Y5Y8Y5e');

INSERT INTO tags (id, name) VALUES
(1, '前端开发'),
(2, '后端开发'),
(3, '数据库'),
(4, '算法'),
(5, 'Vue'),
(6, 'Node.js'),
(7, 'MySQL'),
(8, '安全'),
(9, '测试'),
(10, 'K8s'),
(11, 'Docker'),
(12, 'DevOps'),
(13, 'AI'),
(14, 'Python'),
(15, 'JavaScript');

INSERT INTO cards (id, user_id, title, content) VALUES
(1, 5, 'Vue3响应式原理', 'Vue3使用Proxy实现响应式系统，相比Vue2的Object.defineProperty性能更优，代码更简洁。'),
(2, 5, 'Node.js异步编程', 'Node.js支持多种异步编程模式，包括回调函数、Promise和async/await等。'),
(3, 5, 'MySQL索引优化', '合理使用索引可以大幅提升查询性能，常见索引类型有BTree和Hash索引。'),
(4, 5, 'JWT认证机制', 'JWT通过签名保证数据完整性，常用于前后端分离架构的用户认证。'),
(5, 5, 'K8s Pod生命周期', 'Pod包含多个容器，生命周期包括Pending、Running、Succeeded、Failed等阶段。'),
(6, 5, 'Docker镜像构建', 'Dockerfile支持多阶段构建，可以有效减少最终镜像体积。'),
(7, 5, 'DevOps实践', 'CI/CD自动化部署流程，可以提升开发效率和系统稳定性。'),
(8, 5, 'AI基础概念', '人工智能包括机器学习、深度学习、自然语言处理等多个领域。'),
(9, 5, 'Python数据分析', 'Pandas和NumPy是常用的Python数据分析库，支持高效的数据处理。'),
(10, 5, 'JavaScript闭包', '闭包是函数与其词法作用域的组合，常用于封装私有变量。');

INSERT INTO card_tags (card_id, tag_id) VALUES
(1, 5), (1, 1),
(2, 6), (2, 2),
(3, 7), (3, 3),
(4, 8), (4, 2),
(5, 10), (5, 2),
(6, 11), (6, 2),
(7, 12), (7, 2),
(8, 13), (8, 14),
(9, 14), (9, 3),
(10, 15), (10, 1);