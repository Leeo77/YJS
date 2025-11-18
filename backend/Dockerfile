# 依赖构建阶段
FROM node:18-alpine3.19 AS deps
WORKDIR /app

# 安装构建依赖
RUN apk add --no-cache python3 make g++

# 配置 npm 使用淘宝镜像
RUN npm config set registry https://registry.npmmirror.com

# 复制 package 文件
COPY package*.json ./

# 安装生产依赖（在容器内编译）
RUN npm install --only=production

# 生产运行阶段
FROM node:18-alpine3.19 AS runner
WORKDIR /app

# 设置环境变量
ENV NODE_ENV=production

# 创建非 root 用户
RUN addgroup -g 1001 -S nodejs && \
    adduser -S nodejs -u 1001

# 从 deps 阶段复制编译好的 node_modules
COPY --from=deps --chown=nodejs:nodejs /app/node_modules ./node_modules

# 复制源代码
COPY --chown=nodejs:nodejs . .

# 切换到非 root 用户
USER nodejs

# 暴露端口
EXPOSE 3000

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD node -e "require('http').get('http://localhost:3000/health', (r) => {process.exit(r.statusCode === 200 ? 0 : 1)})"

# 启动命令
CMD ["node", "src/index.js"]
