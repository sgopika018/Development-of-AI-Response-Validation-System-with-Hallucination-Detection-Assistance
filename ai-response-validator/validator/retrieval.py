"""Wikipedia evidence retrieval via the public MediaWiki API (no API key needed)."""
import requests
from functools import lru_cache
from . import config
from .models import Evidence
from .text_utils import split_sentences, overlap, tokens

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "AIResponseValidator/1.0 (educational project)"}


class RetrievalError(RuntimeError):
    pass


def chunk(text, words=90):
    chunks, cur, n = [], [], 0
    for s in split_sentences(text):
        w = len(s.split())
        if cur and n + w > words:
            chunks.append(" ".join(cur)); cur, n = [], 0
        cur.append(s); n += w
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def _get(params, timeout=10):
    try:
        r = requests.get(API, params={**params, "format": "json"}, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError) as e:
        raise RetrievalError(f"Wikipedia request failed: {e}") from e


@lru_cache(maxsize=512)
def _fetch(claim, pages, top):
    data = _get({"action": "query", "list": "search", "srsearch": claim, "srlimit": pages})
    hits = data.get("query", {}).get("search", [])
    scored = []
    for h in hits:
        page = _get({"action": "query", "prop": "extracts|info", "inprop": "url", "explaintext": 1,
                     "exchars": 12000, "pageids": h["pageid"]})
        p = next(iter(page.get("query", {}).get("pages", {}).values()), None)
        if not p or not p.get("extract"):
            continue
        title_bonus = 0.2 if tokens(p["title"]) & tokens(claim) else 0.0
        for c in chunk(p["extract"]):
            scored.append(Evidence(p["title"], p.get("fullurl", ""), c, overlap(claim, c) + title_bonus))
    scored.sort(key=lambda e: e.similarity, reverse=True)
    return tuple(scored[:top])


class WikipediaRetriever:
    def __init__(self, pages=None, top=None):
        self.pages = pages or config.WIKI_PAGES
        self.top = top or config.TOP_PASSAGES

    def retrieve(self, claim):
        # copies so cached objects are not mutated by the verifier
        return [Evidence(**e.__dict__) for e in _fetch(claim, self.pages, self.top)]
