
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p uploads outputs temp

EXPOSE 5000

CMD ["gunicorn", "--workers", "1", "--threads", "1", "--timeout", "600", "-b", "0.0.0.0:5000", "app:app"]
