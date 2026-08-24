"""FastAPI app that serves Obsidian vaults' iCal feeds to Apple Calendar.

Run with: uv run uvicorn iobserver.app:app --host 0.0.0.0 --port 8791

Each entry in FEEDS (see config.py) becomes its own route at
/{name}.ical, so multiple vaults/workflows can be served side by side.
Reachable locally (127.0.0.1) and, if TAILSCALE_IP is set, from any
device on the same tailnet (e.g. a phone) — see docker-compose.yml.
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

from iobserver.config import FEEDS
from iobserver.ical import strip_tags

app = FastAPI(title="iObserver")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/{name}.ical")
def get_calendar(name: str) -> Response:
    source = FEEDS.get(name)
    if source is None:
        raise HTTPException(
            status_code=404, detail=f"No feed configured named {name!r}"
        )
    path = Path(source)
    if not path.exists():
        raise HTTPException(
            status_code=404, detail="Calendar not generated yet"
        )
    body = strip_tags(path.read_text(encoding="utf-8"))
    return Response(content=body, media_type="text/calendar; charset=utf-8")
