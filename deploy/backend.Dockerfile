FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 10012 --create-home app
COPY backend/ /app/
USER 10012:10012
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "2", "--timeout", "45", "--max-requests", "500", "--max-requests-jitter", "50"]

ARG APP_REVISION=manual
LABEL org.opencontainers.image.revision="$APP_REVISION"
