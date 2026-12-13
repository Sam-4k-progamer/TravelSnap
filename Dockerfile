FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TRAVELSNAP_ENV=production \
    TRAVELSNAP_HOST=0.0.0.0 \
    TRAVELSNAP_COOKIE_SECURE=true \
    PORT=8000 \
    TRAVELSNAP_DATA_DIR=/app/data \
    TRAVELSNAP_DB_PATH=/app/data/travelsnap.sqlite3

WORKDIR /app
COPY backend ./backend
COPY frontend ./frontend
COPY README.md ./README.md
RUN addgroup --system travelsnap && adduser --system --ingroup travelsnap travelsnap \
    && mkdir -p /app/data /app/backups /app/logs \
    && chown -R travelsnap:travelsnap /app
USER travelsnap
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=3)"
CMD ["python", "backend/server.py"]
