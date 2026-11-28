# syntax=docker/dockerfile:1
# Built from the repository root: the app is built with Node.js and its dist/ served by nginx as a non-root user on port
# 8080, /api/ passed to the backend service of compose.yaml, every other unknown path answered with index.html.
# Pin the base images by digest before a release: docker buildx imagetools inspect <image>.
FROM node:24-slim AS build
WORKDIR /app
COPY src/frontend/package*.json ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi
COPY src/frontend/ ./
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.30-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
