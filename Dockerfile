FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock && \
    useradd --uid 10001 --create-home appuser && \
    mkdir -p /app/.local && chown appuser:appuser /app/.local
COPY secure_app/ ./secure_app/
COPY data/ ./data/
COPY scripts/serve_container.py ./serve_container.py
USER 10001:10001
EXPOSE 8001
CMD ["python", "serve_container.py"]
