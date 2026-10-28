FROM node:22-alpine AS build
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
ARG VITE_WHATSAPP_GROUP_URL
ARG VITE_LEGAL_URL
ARG VITE_PRIVACY_URL
ARG VITE_TERMS_URL
ENV VITE_API_BASE=/api/v1 VITE_DEMO_MODE=false
RUN npm test && npm run build
FROM nginx:stable-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
