"""Additional English quote feeds (zenquotes.io, type.fit, stoic fallback)."""
from __future__ import annotations

import json
import re
import urllib.request

from .config import USER_AGENT


def _get_json(url: str, timeout: float):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_zenquotes(count: int) -> list[tuple[str, str]]:
    """Random quotes from zenquotes.io (no key required)."""
    try:
        data = _get_json(f"https://zenquotes.io/api/random/{int(count)}", timeout=10)
        return [(item.get("q"), item.get("a")) for item in data if item.get("q")]
    except Exception:
        return []


def fetch_typefit() -> list[tuple[str, str]]:
    """Full static quote dataset from type.fit; cached in memory per run."""
    try:
        data = _get_json("https://type.fit/api/quotes", timeout=10)
        return [(item.get("text"), item.get("author")) for item in data if item.get("text")]
    except Exception:
        return []


def fetch_stoic_quotes(count: int = 6) -> list[tuple[str, str]]:
    """Classical Stoic quotes ('daily stoic' style feeds).

    Primary feed: onestoicquote.com — the day's quote for recent UTC days
    (classical Stoics only, quotes flagged disputed/misattributed skipped).
    Fallback: stoic.tekloon.net (random quotes; repeats in history are
    filtered by the caller, so this over-fetches on purpose).
    """
    out: list[tuple[str, str]] = []
    seen: set[str] = set()

    def remember(text, author):
        text = re.sub(r"[@#]\s*$", "", (text or "").strip()).strip()
        if text and text not in seen:
            seen.add(text)
            out.append((text, author or "Stoic"))

    import datetime

    today = datetime.date.today()
    for days_back in range(14):
        day = (today - datetime.timedelta(days=days_back)).isoformat()
        try:
            item = _get_json(
                f"https://www.onestoicquote.com/api/quote?date={day}", timeout=10
            )
        except Exception:
            continue
        status = (item.get("source") or {}).get("status", "unverified")
        if status in ("disputed", "misattributed"):
            continue
        remember(item.get("quote"), item.get("author"))
    for _ in range(8):
        if len(out) >= count:
            break
        try:
            item = _get_json("https://stoic.tekloon.net/stoic-quote", timeout=10)
            data = item.get("data", {})
            remember(data.get("quote"), data.get("author"))
        except Exception:
            break
    return out


def fetch_stoic_api() -> tuple[str, str] | None:
    """Last-resort fallback: today's quote from onestoicquote.com."""
    try:
        data = _get_json("https://www.onestoicquote.com/api/quote", timeout=5)
        return (data.get("quote"), data.get("author") or "Stoic")
    except Exception:
        return None