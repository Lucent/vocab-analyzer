# Bluesky MTLD Analyzer

Analyzes lexical diversity of Bluesky accounts using MTLD (Measure of Textual Lexical Diversity). MTLD estimates vocabulary variety by counting how many words you string together on average before fewer than 72% are unique.

## What it does

- Fetches recent posts from Bluesky accounts, a Substack article, or pasted text
- Computes MTLD scores using lemmatized tokens
- Caches results and displays a sortable leaderboard
- Queue system for background processing

## Deploy

```bash
git submodule update --init
cp .env.example .env   # add your Cloudflare tunnel token
docker compose up -d --build
```

Served through the Cloudflare tunnel; the app listens on `app:80` inside the compose network.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # includes the spacy model
cd public && python app.py
```

## Tests

```bash
python -m unittest discover test
```

They need only `flask` and `requests`; spaCy and the network are faked.

## License

AGPL-3.0. See [LICENSE](LICENSE).
