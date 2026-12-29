# Source discovery — religion, psychology & the human mind

Findings from the 2026-12-29 discovery pass. Every endpoint marked
**verified** was actually curled on this date and returned quote-bearing JSON.
Run `curl` checks again before relying on anything marked **untested**.

## Goal

Broaden the batch beyond Stoic/philosophy quotes with:

1. scripture/parable content from the major religions (Christianity, Islam,
   Buddhism, Judaism, Taoism, Hinduism, Sufism …),
2. psychology / human-mind sources,
3. narratives ("stories"), not just aphorisms.

All candidates must be **keyless** (no signup) to match the existing feeds.

## Verified sources (live as of 2026-12-29)

### Cross-tradition (best fit — one API, many religions)

| Source | Endpoint | Notes |
| --- | --- | --- |
| Human Concepts | `GET https://humanconcepts.in/api/v1/quotes/random?limit=N` | CC0, no key, CORS open. 24 traditions, 622+ quotes (bhagavad-gita, sufism, taoism, stoicism, zen …). `/quotes/today` = deterministic daily quote. `/concepts` lists traditions; `/themes` = cross-tradition tags. **Quotes carry narrative context lines** (e.g. `"source": "before execution · 922 CE · the most famous fana utterance"`) — directly addresses the "stories need context" lesson from the Kafka fix. |

Verified response shape (`/quotes/random`):

```json
{"id":29, "concept_slug":"sufism", "quote":"I am the Truth.",
 "author":"Mansur al-Hallaj",
 "source":"before execution · 922 CE · the most famous fana utterance",
 "links":{"self":"…","page":"…","card":"…"}}
```

### Christianity — Bible

| Source | Endpoint | Notes |
| --- | --- | --- |
| Free Use Bible API | `GET https://bible.helloao.org/api/{TR}/{BOOK}/{CH}.simple.json` | Static JSON on CDN, no key/rate limit. 1500+ translations. Use public-domain ones (`BSB` verified, `license.publicDomain:true`). BOOK = USFM code (`GEN`, `PSA`, `MAT` …). `.simple.json` = plain verse strings. |
| Midvash Bible API | `GET https://api.midvash.com/v1/{version}/{book}/{chapter}/{verse}` | Verified with `kjv/john/3/16`. 118 versions/68 languages, all public-domain/free. `data.text`, `meta.copyright`. |

### Islam — Quran & Hadith

| Source | Endpoint | Notes |
| --- | --- | --- |
| AlQuran Cloud | `GET https://api.alquran.cloud/v1/ayah/{sura}:{ayah}/{edition}` | Verified: `2:255/en.sahih`. `data.text`, `data.surah.name`. 6236 ayahs, many editions. |
| fawazahmed0/quran-api | `GET https://cdn.jsdelivr.net/gh/fawazahmed0/quran-api@1/editions/{edition}/{sura}/{ayah}.min.json` | Static CDN, 440+ translations, Unlicense. Use `.min.json` with `.json` fallback. |
| fawazahmed0/hadith-api | `GET https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{edition}/{n}.min.json` | Verified: `eng-abudawud/1035`. Editions incl. `eng-bukhari`, `eng-muslim`. Caveat: many entries are transmission-chain text ("transmitted by al-Zuhri…"), not quotable sayings — filter needed. |

### Buddhism

| Source | Endpoint | Notes |
| --- | --- | --- |
| Urantia Dhammapada API | `GET https://api.urantia.dev/scriptures/dhammapada/{verse}` | Verified: `/183`. 414 passages, Muller 1881 (public domain). Returns `ref`, `divisionTitle` (chapter), `text`. Also has semantic search (`POST /scriptures/search/semantic`). |

### Taoism

| Source | Endpoint | Notes |
| --- | --- | --- |
| Urantia Tao Te Ching API | `GET https://api.urantia.dev/scriptures/tao-te-ching/{ch}` or `{ch}.{para}` | Verified: `/8`. 236 passages, Legge 1891, public domain. |

### Judaism

| Source | Endpoint | Notes |
| --- | --- | --- |
| Sefaria | `GET https://www.sefaria.org/api/v3/texts/{ref}?version=english` | Verified: `Proverbs.3.5`. Ref format `Genesis.1.1`, `Berakhot.2a`. **License nuance:** default English versions can be CC-BY-NC — check `versions[].license`; use public-domain translations (JPS 1917, etc.). Be polite: single refs, not bulk crawling (bulk export exists). |

### Sanskrit poetry & yoga (added 2026-12-29, wired in)

| Source | Endpoint | Notes |
| --- | --- | --- |
| Vedic Scriptures library | `GET https://vedicscriptures.github.io/{collection}/{c}/{v}/` | Keyless, no rate limit. Collections: bhagavad-gita (18×700), upanishads (108 works), rigveda/yajurveda/samaveda/atharvaveda. Gita ships ~9 English translations per verse (`siva.et`, `purohit.et`, … — note the `2.47 ` verse-prefix in the field). Rigveda hymns carry `translations.en` (Griffith, public domain) — real Sanskrit poetry with meter. **Upanishads & other Vedas are Sanskrit/IAST only** — would need MyMemory translation (like the CJK path) to use. |
| Verba-IPSA Yoga Sutras | `GET https://verbaipsa.org/api/v1/sanskrit/yogasutra/{pada}.{n}.sanskrit-woods-1914.json` | Keyless, Public Domain Mark. 195 sutras, 4 padas. English text in `wortlaut` (J.H. Woods 1914, public domain). Sanskrit editions (Āgāśe 1904) + German (Deussen) alongside. |

Rejected: Mantrilo (needs API key), WideGita (returned empty fields),
hatha.es yoga corpus (no plain REST endpoint found).

### Satanism (added 2026-12-29, wired in)

No keyless **API** exists for Satanic texts. Two practical routes, both wired:

1. **The Satanic Temple — seven fundamental tenets**: static adapter
   (`fetch_satanic_tenets`) with the 7 tenets embedded, labelled
   `The Satanic Temple · Tenet {I..VII}`. Published freely at
   thesatanictemple.com; verified against the live page.
2. **Anton LaVey via Wikiquote**: `Anton LaVey` added to `config.toml`
   `[authors.en]` — the existing Wikiquote parser serves his quotes
   (Satanic Bible excerpts, Eleven Satanic Rules) with zero new code.

Rejected: Satanic Bible APIs (none keyless; the book itself is © 1969).

## Dead / rejected during discovery

| Source | Status | Evidence |
| --- | --- | --- |
| philosophy-quotes-api.glitch.me | dead | Glitch platform shut down; returns Glitch 404 page (was: Jung/Watts/Nietzsche quotes) |
| stoic-quotes.com | dead | `402 DEPLOYMENT_DISABLED` on all endpoints (replaced by onestoicquote.com + stoic.tekloon.net in cba117c) |
| quotable.io | dead | DNS does not resolve |
| type.fit | degraded | API now serves only 5 quotes (was ~1.6k) |

## Gaps (no keyless API found)

- **Dedicated psychology quotes API** — nothing reliable surfaced. Current
  coverage via Wikiquote (Jung, Frankl, Fromm in `config.toml`) + zenquotes.io
  is the pragmatic answer. Re-check if one appears.
- **Religious "stories/parables" as a category** — no API serves parables as a
  browsable collection. Closest: verse-level scripture APIs above (Proverbs,
  Dhammapada verses, Gita), plus Human Concepts' per-quote narrative context.

## Recommendation for integration

1. Add a `themes.toml`-style config section mapping theme → source adapters.
2. Cheap wins first: Human Concepts (`quotes/random`) and Urantia
   (Dhammapada/TTC) — single GETs, public domain, trivially mapped to
   `(text, author, work)` like the Wikiquote work-attribution plumbing.
3. Bible/Quran: pick chapter+verse at random per call, one verse per quote
   (verse refs make great `work` labels: "Psalm 23:1", "Qur'an 2:255").
4. Keep the existing `source.status` discipline: skip disputed/misattributed
   (Human Concepts is CC0; Sefaria needs license check per version).
