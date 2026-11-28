# The server's image: Node.js runs the TypeScript sources itself; a client starts it with `docker run -i --rm <image>`.
FROM node:24-slim
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json* ./
RUN if [ -f package-lock.json ]; then npm ci --omit=dev; else npm install --omit=dev; fi && npm cache clean --force
COPY src ./src
USER node
ENTRYPOINT ["node", "src/main.ts"]
