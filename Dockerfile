# ---------- FRONTEND BUILD ----------
FROM node:20 AS frontend
WORKDIR /app/frontend
COPY frontend/ .
RUN npm install && npm run build

# ---------- FINAL IMAGE ----------
FROM python:3.11

WORKDIR /app

# Install system deps
RUN apt-get update && apt-get install -y nginx supervisor nodejs npm

# Copy backend
COPY backend/ ./backend

# Copy frontend (Next.js standalone)
COPY --from=frontend /app/frontend/.next/standalone ./
COPY --from=frontend /app/frontend/.next/static ./.next/static
COPY --from=frontend /app/frontend/public ./public

# Copy configs
COPY nginx/nginx.conf /etc/nginx/nginx.conf
COPY supervisord.conf /app/supervisord.conf

# Install backend deps
RUN pip install --no-cache-dir -r backend/requirements.txt

# Cloud Run port
EXPOSE 8080

CMD ["supervisord", "-c", "/app/supervisord.conf"]