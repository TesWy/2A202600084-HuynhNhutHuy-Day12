FROM python:3.11-slim AS builder
WORKDIR /install
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY app/ ./app/
COPY utils/ ./utils/
RUN adduser --disabled-password --gecos "" --uid 1001 appuser
USER appuser
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen('http://localhost:' + os.getenv('PORT','8080') + '/health')"
CMD ["sh", "-c", "uvicorn app.main_secure:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]
