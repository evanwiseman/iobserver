# iObserver

FastAPI server that bridges the [iCal](https://github.com/andrewbrereton/obsidian-to-ical-plugin)
Obsidian plugin to Apple Calendar.

## Why this exists

The iCal plugin scans an Obsidian vault for `#task` lines with dates and
writes them out as an `.ical` file inside the vault. Apple Calendar's
"New Calendar Subscription" dialog refuses `file://` URLs, so it needs a
real `http://` URL to subscribe to. This app serves that file locally
over plain HTTP, and — since the plugin has no setting to omit tags from
event titles — strips Obsidian tags (like `#task`) out of the text on the
way through.

Published on loopback (this Mac) and, if `TAILSCALE_IP` is set, on this
Mac's Tailscale interface too — so a phone signed into the same tailnet
can subscribe directly, without the feed ever touching the open LAN,
the public internet, or a third-party service.

## Layout

```bash
iobserver/
  app.py     FastAPI app + routes (the entrypoint uvicorn hosts)
  config.py  env-var configuration, incl. FEEDS parsing
  ical.py    tag-stripping logic
```

## Setup

```bash
cp .env.example .env
# edit .env: set STUDY_FEED_DIR (and FEEDS) to your real vault path
```

## Running it

Requires Docker Desktop actually running (not just installed).

```bash
docker compose up -d --build
```

`restart: unless-stopped` means the container comes back on its own
whenever the Docker daemon starts — make sure Docker Desktop → Settings
→ General → "Start Docker Desktop when you log in" is enabled so that
happens automatically after a reboot too.

## Multiple vaults / workflows

Each entry in `FEEDS` becomes its own route at `/{name}.ical`. To add
another vault's feed:

1. In `.env`: add a `*_FEED_DIR` var pointing at that vault's
   `calendar-feed` folder, and append `name:/data/<name>/study.ical` to
   `FEEDS` (comma-separated).
2. In `docker-compose.yml`: add a matching `volumes:` line —
   `${YOUR_FEED_DIR}:/data/<name>:ro`.
3. `docker compose up -d --build`, then subscribe to
   `http://127.0.0.1:8791/<name>.ical` in Calendar.app.

An example second feed (`dev`) is included commented-out in both
`.env.example` and `docker-compose.yml` as a template.

## Tailscale (phones / other devices)

Calendar.app subscriptions are read-only either way — this doesn't add
editing, it just gets the phone the same *clean* text (tags stripped,
status emoji intact: 🔲 open, ✅ done, 🏃 in-progress, 🚫 cancelled).

1. Install [Tailscale](https://tailscale.com/) on this Mac and on the
   phone, sign into the same account on both.
2. `tailscale ip -4` on the Mac → set `TAILSCALE_IP` in `.env` to that.
3. `docker compose up -d --build`. The container publishes on both
   `127.0.0.1:${PORT}` and `${TAILSCALE_IP}:${PORT}` — reachable from
   tailnet devices only, never the open LAN or public internet.
4. Subscribe on the phone to `http://<TAILSCALE_IP>:8791/study.ical`.

## Development

Dependency management and dev tools run through [uv](https://docs.astral.sh/uv/).
`dev` is an optional-dependencies extra, so pull it in explicitly:

```bash
uv sync --extra dev                                    # deps + dev tools into .venv
uv run uvicorn iobserver.app:app --reload --port 8791   # run locally, outside Docker
uv run ruff check .                                     # lint
uv run ruff format .                                    # format
uv run basedpyright                                     # type check
```

## Subscribe in Calendar.app

File → New Calendar Subscription → `http://127.0.0.1:8791/study.ical`
(or `/<name>.ical` for any additional feed you've configured)
