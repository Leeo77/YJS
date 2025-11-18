# 使用多阶段构建
FROM node:18-alpine3.19 as build-stage

WORKDIR /app

# 复制 package.json 和 node_modules（已在本地安装）
COPY package*.json ./
COPY node_modules ./node_modules

# 复制源代码并构建
COPY . .
RUN npm run build

# 生产阶段
FROM nginx:alpine

# 复制构建产物
COPY --from=build-stage /app/dist /usr/share/nginx/html

# 复制nginx配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
