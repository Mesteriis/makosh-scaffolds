# syntax=docker/dockerfile:1
# Built from the repository root (docker compose -f docker/compose.yaml).
# Pin the base images by digest before a release: docker buildx imagetools inspect <image>.
{{#web}}
FROM node:24-slim AS web
WORKDIR /web
COPY src/frontend/package*.json ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi
COPY src/frontend/ ./
RUN npm run build

{{/web}}
FROM golang:1.27 AS build
WORKDIR /src
COPY src/service/go.mod ./
RUN go mod download
COPY src/service/ ./
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/{{binary}} ./cmd/{{binary}}

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/{{binary}} /{{binary}}
{{#web}}
COPY --from=web /web/dist /web
{{/web}}
ENV ADDR=0.0.0.0:8080
{{#web}}
ENV WEB_DIR=/web
{{/web}}
EXPOSE 8080
USER 65532:65532
ENTRYPOINT ["/{{binary}}"]
