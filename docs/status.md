# Source status registry

Maintained manually. Update the `last checked` column whenever a source
is exercised in a run, and flip statuses with a one-line reason. History
of pivotal changes lives in `docs/agent.md`.

| Source | Status | Role | Last checked | Notes |
| --- | --- | --- | --- | --- |
| en.wikiquote.org API | live | EN quote bank (section-aware parse) | 2026-12-29 | 429s under bursts; project already retries |
| ja/zh.wikiquote.org API | live | CJK aphorisms (translated via MyMemory) | 2026-12-29 | |
| api.mymemory.translated.net | live | CJK→EN translation | 2026-12-29 | free tier, polite delay in place |
| www.onestoicquote.com/api/quote | live | Stoic feed primary (daily per UTC date) | 2026-12-29 | classical Stoics; skip `source.status` disputed/misattributed |
| stoic.tekloon.net/stoic-quote | live | Stoic feed fallback (random) | 2026-12-29 | mixes modern interpreters; `@` debris stripped |
| zenquotes.io/api/random | live | guaranteed 1 quote | 2026-12-29 | |
| type.fit/api/quotes | degraded | guaranteed 1 quote (best effort) | 2026-12-29 | serves only 5 quotes (was ~1.6k); typically 0/1 fresh |
| www.humanconcepts.in/api/v1 | live | scripture slot 1 (wired in) | 2026-12-29 | CC0; curated tradition slugs only; context line kept in label |
| api.urantia.dev/scriptures/dhammapada | live | scripture slot (wired in) | 2026-12-29 | Müller 1881, random 1..414 |
| api.urantia.dev/scriptures/tao-te-ching | live | scripture slot (wired in) | 2026-12-29 | Legge 1891, random chapter |
| bible.helloao.org/api (BSB) | live | scripture slot (wired in) | 2026-12-29 | curated USFM books: PSA/PRO/ECC/JOB/JHN/JAS/ROM |
| api.alquran.cloud/v1 (en.sahih) | live | scripture slot (wired in) | 2026-12-29 | curated surah list; whole-surah fetch + random ayah |
| www.sefaria.org/api/v3 | live (verified) | candidate: Pirkei Avot (Phase 4) | 2026-12-29 | check per-version license (some CC-BY-NC) |
| cdn.jsdelivr.net gh/fawazahmed0/hadith-api | live (verified) | candidate: hadith (Phase 4, stretch) | 2026-12-29 | transmission-chain filter needed |
| vedicscriptures.github.io | live | scripture slot (wired in): Gita + Rigveda | 2026-12-29 | Gita uses `siva.et` English (devotional-use license); Rigveda `en` = Griffith, public domain; Upanishads Sanskrit-only |
| verbaipsa.org/api/v1/sanskrit/yogasutra | live | scripture slot (wired in): Yoga Sutras | 2026-12-29 | Woods 1914 English, Public Domain Mark |
| thesatanictemple.com (static) | live | scripture slot (wired in): 7 tenets | 2026-12-29 | embedded text, verified against site; no API exists |
| en.wikiquote.org/wiki/Anton_LaVey | live | LaVey quotes via config authors | 2026-12-29 | Satanic Bible excerpts; same Wikiquote pipeline |
| mantrilo.com | rejected | — | 2026-12-29 | requires API key |
| widegita.com | rejected | — | 2026-12-29 | API returned empty fields |
| stoic-quotes.com | dead | — | 2026-12-29 | `402 DEPLOYMENT_DISABLED` everywhere |
| api.quotable.io | dead | — | 2026-12-29 | DNS gone |
| philosophy-quotes-api.glitch.me | dead | — | 2026-12-29 | Glitch platform shut down |
