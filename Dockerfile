FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

COPY pyproject.toml README.md ./
COPY app ./app
COPY adapters ./adapters
COPY agent ./agent
COPY business ./business
COPY conversation ./conversation
COPY evaluation ./evaluation
COPY guardrails ./guardrails
COPY models ./models
COPY rag ./rag
COPY tools ./tools
RUN pip install --no-cache-dir ".[agent]"

EXPOSE 8001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]

