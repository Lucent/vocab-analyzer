# Bluesky MTLD Analyzer

Analyzes lexical diversity of Bluesky accounts using MTLD (Measure of Textual Lexical Diversity). MTLD estimates vocabulary variety by counting how many words you string together on average before fewer than 72% are unique.

## What it does

- Fetches recent posts from Bluesky accounts
- Computes MTLD scores using lemmatized tokens
- Caches results and displays a sortable leaderboard
- Queue system for background processing

## Deploy

```bash
git submodule update --init
cp .env.example .env   # add your Cloudflare tunnel token
docker compose up -d --build
```

Served through the Cloudflare tunnel; the app itself listens on port 5000 inside the compose network.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # includes the spacy model
cd public && python app.py
```
