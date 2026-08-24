"""Helpers for cleaning Obsidian markdown artifacts out of iCal text."""

import re

# Matches any Obsidian-style tag (#word) plus trailing space.
_TAG_RE = re.compile(r"#[A-Za-z0-9_/-]+\s?")


def strip_tags(text: str) -> str:
    """Remove Obsidian tags (e.g. "#task") from iCal text.

    The iCal plugin has no setting to omit tags from event titles, so
    this strips them out on the way through, collapsing any doubled-up
    whitespace left behind while preserving CRLF line endings.

    Args:
        text (str): Text to clean.

    Returns:
        str: Cleaned text.
    """
    text = _TAG_RE.sub("", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"[ \t]+\r\n", "\r\n", text)
    return text
