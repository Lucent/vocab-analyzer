# goat is the only compiled dependency; build it in a throwaway stage
FROM golang:alpine AS goat
RUN CGO_ENABLED=0 go install github.com/bluesky-social/goat@latest

# 3.13 is the newest Python taaled works on (3.14 breaks it)
FROM python:3.13-slim
COPY --from=goat /go/bin/goat /usr/local/bin/goat
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

WORKDIR /app
EXPOSE 80
# default access format but with the tunnel's Cf-Connecting-Ip header in place of %(h)s (the tunnel container's IP)
CMD ["gunicorn", "-w", "1", "--threads", "4", "-b", "0.0.0.0:80", "--access-logfile", "-", "--error-logfile", "-", "--access-logformat", "%({cf-connecting-ip}i)s %(l)s %(u)s %(t)s \"%(r)s\" %(s)s %(b)s \"%(f)s\" \"%(a)s\"", "app:app"]
