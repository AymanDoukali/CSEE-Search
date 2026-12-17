# ---------- Build stage ----------
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
# VITE_API_BASE is read at build-time if used in code; default is /api
ARG VITE_API_BASE=/api
ENV VITE_API_BASE=$VITE_API_BASE
RUN npm run build

# ---------- Runtime stage ----------
FROM nginx:1.27-alpine
# Copy nginx config
COPY nginx.conf /etc/nginx/nginx.conf
# Copy static assets
COPY --from=builder /app/dist /usr/share/nginx/html

# Healthcheck: static file should exist
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
    CMD wget -q -O - http://localhost/ || exit 1
