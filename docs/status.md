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
| stoic-quotes.com | dead | — | 2026-12-29 | `402 DEPLOYMENT_DISABLED` everywhere |
| api.quotable.io | dead | — | 2026-12-29 | DNS gone |
| philosophy-quotes-api.glitch.me | dead | — | 2026-12-29 | Glitch platform shut down |
| humanconcepts.in/api/v1 | live (verified) | candidate: cross-tradition quotes | 2026-12-29 | CC0, 24 traditions, context lines; not yet wired in |
| api.urantia.dev/scriptures | live (verified) | candidate: Dhammapada, Tao Te Ching | 2026-12-29 | public domain; not yet wired in |
| bible.helloao.org/api | live (verified) | candidate: Bible (BSB etc.) | 2026-12-29 | static CDN; not yet wired in |
| api.midvash.com/v1 | live (verified) | candidate: Bible (118 versions) | 2026-12-29 | not yet wired in |
| api.alquran.cloud/v1 | live (verified) | candidate: Qur'an | 2026-12-29 | not yet wired in |
| cdn.jsdelivr.net gh/fawazahmed0/* | live (verified) | candidate: Qur'an + Hadith static files | 2026-12-29 | hadiths need filtering (transmission chains) |
| www.sefaria.org/api/v3 | live (verified) | candidate: Tanakh/Talmud | 2026-12-29 | check per-version license (some CC-BY-NC) |
