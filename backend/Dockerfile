FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.lock .
RUN --mount=type=secret,id=ca,target=/tmp/ca.pem if [ -f /tmp/ca.pem ]; then export PIP_CERT=/tmp/ca.pem; fi; pip install --no-cache-dir -r requirements.lock
COPY app app
COPY alembic alembic
COPY alembic.ini start.sh ./
ENV HOME=/tmp/aq-home
RUN chmod -R a+rX app alembic alembic.ini start.sh && mkdir -p /tmp/aq-home && chown 10001 /tmp/aq-home
USER 10001
HEALTHCHECK --interval=30s --timeout=3s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\", \"8000\")}/health', timeout=2)"
CMD ["sh", "start.sh"]
