"""Runtime configuration, read from environment variables (see .env.example).

HOST binds all interfaces inside the container — the host-side
restriction to specific interfaces (loopback, Tailscale) is enforced by
the port mappings in docker-compose.yml instead.
"""

import os

HOST: str = os.environ.get("HOST", "0.0.0.0")
PORT: int = int(os.environ.get("PORT", "8791"))


def _parse_feeds(raw: str) -> dict[str, str]:
    """Parse a "name:path,name2:path2" string into {name: path}.

    Each name becomes a route at /{name}.ical. Add another entry (plus a
    matching bind mount in docker-compose.yml) for every additional
    vault/workflow that should be served.

    Args:
        raw (str): The FEEDS environment variable's raw value.

    Returns:
        dict[str, str]: Feed name to container-side .ical file path.
    """
    feeds: dict[str, str] = {}
    for entry in filter(None, (e.strip() for e in raw.split(","))):
        name, _, path = entry.partition(":")
        if not name or not path:
            raise ValueError(
                f"Malformed FEEDS entry: {entry!r} (expected 'name:path')"
            )
        feeds[name] = path
    return feeds


FEEDS: dict[str, str] = _parse_feeds(
    os.environ.get("FEEDS", "study:/data/study/study.ical")
)
