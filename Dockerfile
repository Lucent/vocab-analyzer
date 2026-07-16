# goat is the only compiled dependency; build it in a throwaway stage
FROM golang:alpine AS goat
RUN CGO_ENABLED=0 go install github.com/bluesky-social/goat@latest

# 3.13 is the newest Python taaled works on (3.14 breaks it)
FROM python:3.13-slim
COPY --from=goat /go/bin/goat /usr/local/bin/goat
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

WORKDIR /app
EXPOSE 5000
CMD ["gunicorn", "-w", "1", "--threads", "4", "-b", "0.0.0.0:5000", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
