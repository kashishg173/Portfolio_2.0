FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 120 --retries 2 -r requirements.txt

COPY . .

# Run as an unprivileged user: code stays root-owned (read-only to the app),
# so even a compromised process can't modify itself or the image.
RUN useradd --system --uid 10001 --no-create-home app
USER app

EXPOSE 8080
CMD exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}
