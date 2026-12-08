FROM mcr.microsoft.com/playwright/python:v1.55.0-noble
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg xvfb pulseaudio pulseaudio-utils dbus-x11 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY scripts ./scripts
COPY docker-entrypoint.sh .
RUN chmod +x docker-entrypoint.sh
RUN mkdir -p /data/recordings /data/browser-profile /app/secrets
ENTRYPOINT ["/app/docker-entrypoint.sh"]
