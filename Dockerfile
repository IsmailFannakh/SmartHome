FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY devices/ ./devices/
COPY gateway/ ./gateway/
COPY database/ ./database/
COPY platform/ ./platform/
COPY smarthome_platform/ ./smarthome_platform/

CMD ["python", "devices/lamp.py"]
