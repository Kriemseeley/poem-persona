# 使用轻量级的 Nginx 镜像
FROM nginx:alpine

# 仅将构建好的静态前端文件复制到 Nginx 的默认目录
COPY ./frontend /usr/share/nginx/html

# 为了处理跨域或者优化缓存，可以根据需要自定义 nginx.conf（如果后续需要的话可以挂载）
# COPY nginx.conf /etc/nginx/nginx.conf

# 暴露 80 端口
EXPOSE 80

# 前台运行 Nginx
CMD ["nginx", "-g", "daemon off;"]
