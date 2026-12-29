"""Scripture & contemplative-wisdom feeds (keyless, mostly public domain).

Verified live on 2026-12-29 — see docs/discovery.md. Each adapter returns
``(text, author_label)`` pairs where ``author_label`` already carries the
reference/work context (e.g. ``Psalm 23:4``, ``Qur'an 94:1``), mirroring the
Wikiquote work-attribution format.
"""
from __future__ import annotations

import random
import re

from .feeds import _get_json

# Contemplative/religious traditions on humanconcepts.in — deliberately
# excludes modern self-help concepts (dopamine-detox, 48-laws-of-power, …).
HC_CONCEPTS = [
    "bhagavad-gita",
    "tao",
    "sufism",
    "dharma",
    "tonglen",
    "maat",
    "stoicism",
    "wabi-sabi",
    "ubuntu",
    "ho-oponopono",
]

# Curated wisdom/gospel books only: random draws never land on genealogies
# or apocalyptic visions. USFM book code -> (display name, chapter count).
BIBLE_BOOKS = {
    "PSA": ("Psalms", 150),
    "PRO": ("Proverbs", 31),
    "ECC": ("Ecclesiastes", 12),
    "JOB": ("Job", 42),
    "JHN": ("John", 21),
    "JAS": ("James", 5),
    "ROM": ("Romans", 16),
}

# Qur'an surahs with strong moral/reflection content.
QURAN_SURAHS = [2, 3, 13, 14, 18, 19, 22, 24, 25, 31, 36, 39, 45, 46, 55, 57,
                59, 67, 76, 90, 91, 93, 94, 103, 107, 112]

# Bhagavad Gita chapter -> verse count (18 chapters, 700 verses).
GITA_CHAPTERS = [47, 72, 43, 42, 29, 47, 30, 28, 55, 54,
                 55, 20, 35, 27, 20, 78, 66, 47]

# Rigveda mandala -> hymn (sukta) count (10 mandalas).
RIGVEDA_MANDALAS = [191, 43, 62, 58, 87, 75, 104, 103, 114, 191]

# Yoga Sutras: pada -> sutra count (4 padas; API serves 195 stelle).
YOGA_PADAS = [51, 55, 56, 34]

# The Satanic Temple's seven fundamental tenets (published at
# thesatanictemple.com, freely quotable with attribution).
SATANIC_TENETS = [
    "One should strive to act with compassion and empathy toward all creatures in accordance with reason.",
    "The struggle for justice is an ongoing and necessary pursuit that should prevail over laws and institutions.",
    "One's body is inviolable, subject to one's own will alone.",
    "The freedoms of others should be respected, including the freedom to offend. To willfully and unjustly encroach upon the freedoms of another is to forgo one's own.",
    "Beliefs should conform to one's best scientific understanding of the world. One should take care never to distort scientific facts to fit one's beliefs.",
    "People are fallible. If one makes a mistake, one should do one's best to rectify it and resolve any harm that might have been caused.",
    "Every tenet is a guiding principle designed to inspire nobility in action and thought. The spirit of compassion, wisdom, and justice should always prevail over the written or spoken word.",
]
_ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]


def fetch_humanconcepts() -> list[tuple[str, str]]:
    """Cross-tradition quotes (CC0); the API's context line is kept as work."""
    slug = random.choice(HC_CONCEPTS)
    try:
        data = _get_json(
            f"https://humanconcepts.in/api/v1/quotes?concept={slug}&limit=50",
            timeout=10,
        )
    except Exception:
        return []
    items = data if isinstance(data, list) else data.get("quotes") or data.get("data") or []
    out = []
    for q in items:
        text = (q.get("quote") or "").strip()
        if not 25 <= len(text) <= 400:
            continue
        author = (q.get("author") or "Unknown").strip()
        context = (q.get("source") or "").strip()
        concept = q.get("concept_slug", slug).replace("-", " ").title()
        label = f"{author} · {concept}"
        if context:
            label += f" — {context}"
        out.append((text, label))
    return out


def fetch_dhammapada() -> list[tuple[str, str]]:
    """A random verse of the Dhammapada (Müller 1881, public domain)."""
    n = random.randint(1, 414)
    try:
        data = _get_json(f"https://api.urantia.dev/scriptures/dhammapada/{n}", timeout=10)
    except Exception:
        return []
    out = []
    for p in (data.get("data") or {}).get("passages", []):
        text = (p.get("text") or "").strip()
        ref = p.get("ref") or f"Dhp {n}"
        if 25 <= len(text) <= 400:
            out.append((text, f"Buddha (tr. Müller) · {ref}"))
    return out


def fetch_tao() -> list[tuple[str, str]]:
    """A random passage of the Tao Te Ching (Legge 1891, public domain)."""
    ch = random.randint(1, 81)
    try:
        data = _get_json(f"https://api.urantia.dev/scriptures/tao-te-ching/{ch}", timeout=10)
    except Exception:
        return []
    out = []
    for p in (data.get("data") or {}).get("passages", []):
        text = (p.get("text") or "").strip()
        ref = p.get("ref") or f"TTC {ch}"
        if 25 <= len(text) <= 400:
            out.append((text, f"Laozi (tr. Legge) · {ref}"))
    return out


def fetch_bible(version: str = "BSB") -> list[tuple[str, str]]:
    """A random verse from a curated wisdom/gospel book (public domain BSB)."""
    code, (book, chapters) = random.choice(list(BIBLE_BOOKS.items()))
    ch = random.randint(1, chapters)
    try:
        data = _get_json(
            f"https://bible.helloao.org/api/{version}/{code}/{ch}.simple.json",
            timeout=15,
        )
    except Exception:
        return []
    content = (data.get("chapter") or {}).get("content") or []
    out = []
    for v in content:
        if v.get("type") != "verse":
            continue
        text = " ".join((v.get("text") or "").split())
        if not 30 <= len(text) <= 400:
            continue
        out.append((text, f"{book} {ch}:{v.get('number')}"))
    return out


def fetch_quran(edition: str = "en.sahih") -> list[tuple[str, str]]:
    """A random ayah from a curated surah (Saheeh International)."""
    surah = random.choice(QURAN_SURAHS)
    try:
        data = _get_json(
            f"https://api.alquran.cloud/v1/surah/{surah}/{edition}", timeout=15
        )
    except Exception:
        return []
    ayahs = (data.get("data") or {}).get("ayahs") or []
    out = []
    for a in ayahs:
        text = " ".join((a.get("text") or "").split())
        if not 30 <= len(text) <= 400:
            continue
        out.append((text, f"Qur'an {surah}:{a.get('numberInSurah')}"))
    return out


def fetch_gita() -> list[tuple[str, str]]:
    """A random Bhagavad Gita verse (English: Swami Sivananda; fallback
    Purohit Swami), Sanskrit original + transliteration at vedicscriptures."""
    ch = random.randint(1, len(GITA_CHAPTERS))
    verse = random.randint(1, GITA_CHAPTERS[ch - 1])
    en = ""
    for _ in range(2):  # transient timeouts happen; retry once
        try:
            data = _get_json(
                f"https://vedicscriptures.github.io/bhagavad-gita/{ch}/{verse}/",
                timeout=15,
            )
        except Exception:
            continue
        en = ((data.get("siva") or {}).get("et")
              or (data.get("purohit") or {}).get("et") or "").strip()
        en = re.sub(r"^\d+\.\d+\s+", "", en)  # drop the "2.47 " field prefix
        if en:
            break
    if not 30 <= len(en) <= 400:
        return []
    return [(en, f"Vyasa (tr. Sivananda) · Bhagavad Gita {ch}:{verse}")]


def fetch_rigveda() -> list[tuple[str, str]]:
    """A random Rigveda mantra (English: Griffith, public domain)."""
    mandala = random.randint(1, len(RIGVEDA_MANDALAS))
    sukta = random.randint(1, RIGVEDA_MANDALAS[mandala - 1])
    try:
        data = _get_json(
            f"https://vedicscriptures.github.io/rigveda/{mandala}/{sukta}/",
            timeout=15,
        )
    except Exception:
        return []
    mantras = data if isinstance(data, list) else data.get("mantras") or []
    out = []
    for m in mantras:
        en = ((m.get("translations") or {}).get("en") or "").strip()
        num = m.get("number")
        if 25 <= len(en) <= 400:
            out.append((en, f"Rigveda {mandala}.{sukta}.{num} (tr. Griffith)"))
    return out


def fetch_yoga_sutra() -> list[tuple[str, str]]:
    """A random Yoga Sutra (English: J.H. Woods 1914, public domain, via
    verbaipsa.org). The API serves 195 sutras across four padas."""
    pada = random.randint(1, 4)
    n = random.randint(1, YOGA_PADAS[pada - 1])
    try:
        data = _get_json(
            f"https://verbaipsa.org/api/v1/sanskrit/yogasutra/"
            f"{pada}.{n}.sanskrit-woods-1914.json",
            timeout=15,
        )
    except Exception:
        return []
    text = (data.get("wortlaut") or "").strip()
    if not 25 <= len(text) <= 400:
        return []
    return [(text, f"Patanjali (tr. Woods) · Yoga Sutra {pada}.{n}")]


def fetch_satanic_tenets() -> list[tuple[str, str]]:
    """The Satanic Temple's seven fundamental tenets (static, published
    freely at thesatanictemple.com)."""
    i = random.randrange(len(SATANIC_TENETS))
    return [(SATANIC_TENETS[i], f"The Satanic Temple · Tenet {_ROMAN[i]}")]


# name -> (fetch function, display label for the [source] tag)
ADAPTERS: dict[str, tuple[callable, str]] = {
    "humanconcepts": (fetch_humanconcepts, "Human Concepts"),
    "dhammapada": (fetch_dhammapada, "Dhammapada (Müller)"),
    "tao": (fetch_tao, "Tao Te Ching (Legge)"),
    "bible": (fetch_bible, "Bible (BSB)"),
    "quran": (fetch_quran, "Qur'an (Saheeh Int.)"),
    "gita": (fetch_gita, "Bhagavad Gita (Sivananda)"),
    "rigveda": (fetch_rigveda, "Rigveda (Griffith)"),
    "yogasutra": (fetch_yoga_sutra, "Yoga Sutras (Woods)"),
    "satanism": (fetch_satanic_tenets, "Satanic Temple"),
}
