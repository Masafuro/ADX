# Non-root isolated build123d MCP server container (x86_64 Linux)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib

# Minimal shared libraries required by OpenCASCADE (OCP) on Debian slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglu1-mesa \
    libxrender1 \
    libxext6 \
    libx11-6 \
    libglib2.0-0 \
    libexpat1 \
    && rm -rf /var/lib/apt/lists/*

# Create unprivileged user (uid/gid 1000)
RUN groupadd -g 1000 caduser \
    && useradd -m -u 1000 -g 1000 -s /bin/bash caduser

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /app/requirements.txt

COPY runner.py server.py /app/
COPY viewer /app/viewer

RUN mkdir -p /work/jobs /work/inputs /tmp/matplotlib \
    && chown -R 1000:1000 /app /work /tmp/matplotlib

USER 1000:1000

EXPOSE 3031

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "3031", "--log-level", "info"]
