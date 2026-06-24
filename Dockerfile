FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY gnawbone/ gnawbone/

RUN pip install --no-cache-dir -e . && \
    pip install --no-cache-dir fastapi uvicorn

EXPOSE 8080

CMD ["gnawbone", "serve"]
