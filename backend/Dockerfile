FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN --mount=type=secret,id=ca,target=/tmp/ca.pem if [ -f /tmp/ca.pem ]; then export PIP_CERT=/tmp/ca.pem; fi; pip install --no-cache-dir -r requirements.txt
COPY app app
COPY alembic alembic
COPY alembic.ini start.sh ./
ENV HOME=/tmp/aq-home
RUN chmod -R a+rX app alembic alembic.ini start.sh && mkdir -p /tmp/aq-home && chown 10001 /tmp/aq-home
USER 10001
CMD ["sh", "start.sh"]
