# agent.md — decision log & working conventions

A running record of pivotal decisions, seeded from `git log`, so any agent
(or human) can backtrack why the fetcher looks the way it does. New entries
go on top; keep each entry to: **what / why / commit**.

## Decisions

### 2026-12-29 · Discovery phase: religion/psychology sources (docs/)
- Ran a web + curl discovery pass for keyless scripture/wisdom APIs; results
  in `docs/discovery.md`, registry in `docs/status.md`.
- Decision: **not integrated yet** — recommended first wire-ins are
  humanconcepts.in (cross-tradition, has narrative context per quote) and
  urantia.dev (Dhammapada/TTC), because they map cleanly onto the existing
  `(text, author, work)` shape. Bible/Quran adapters need random
  chapter/verse addressing + license checks (Sefaria versions can be CC-BY-NC).
- No commit yet (docs-only change on `feature/quote-quality`).

### cba117c · Quote quality overhaul
- **Work attribution**: Wikiquote pages carry `=== ''The Trial'' (1920) ===`
  subheadings; parser now returns `(text, work)` and output shows
  `— Franz Kafka · The Trial (1920)`. Reason: decontextualized quotes
  (e.g. "Like a dog!" he said) are meaningless without the source work.
- **Section-aware EN parsing**: skip content under Misattributed/Disputed/
  Quotes-about/References/Works/External-links sections. Reason: bullets from
  those sections leaked as quotes (a Gödel line from "Misattributed").
- **Citation filters**: `CITATION_DATE` (year inside any brackets/parens,
  e.g. `[1908]`, `(London, 1910)`, `(1 October 1945)`) + venue matcher
  (Lecture, published in, newspaper names). Reason: work-listing bullets
  ("The Atomic Bomb and the Prevention of War" in the Bulletin …) were
  surfacing as "book title quotes".
- **Stoic feed replaced**: stoic-quotes.com → `402 DEPLOYMENT_DISABLED`
  (dead); quotable.io DNS dead. New primary onestoicquote.com (classical
  Stoics, per-UTC-day, skip disputed/misattributed via `source.status`);
  fallback stoic.tekloon.net (random; strips trailing `@` debris).
- Reason: "Stoic API: 0/2 reserved" in user runs was the dead feed, not a bug.

### 451bb4b / fa765f3 / b0d5985 · Console UX (merged PR #2)
- `scripts/get-quotes.ps1` pauses with `Read-Host "Press Enter to close..."`.
  Reason: double-clicked console launcher vanished before output was readable.

### 658f239 · Source mix + repeat-prevention fix (part of PR #2)
- Batch composition guaranteed: 2 Stoic + 1 zenquotes.io + 1 type.fit
  (best effort), rest Wikiquote fill.
- **History bug**: `record_history` wrote `key<TAB>author` but
  `load_history` fingerprinted the whole line — keys never matched, so the
  repeat cache was inert. Fixed by splitting on tab. Reason: users saw
  repeats across runs (e.g. same Yogi Berra line 3× in history.jsonl).

### b7139d4 (merged as 451bb4b via PR #1) · Project genesis
- Multi-source fetcher: Wikiquote EN (+ ja/zh translated), uv packaging,
  config.toml, Windows launchers (vbs/bat/ps1), JSONL history.

## Conventions agents should keep

- Every new external source: **keyless**, public-domain or permissive license,
  verified by a live `curl` before wiring in; update `docs/status.md`.
- All sources funnel into `(text, author, source)` items, EN Wikiquote adds
  `work`; history dedup keys on normalized text only (`quote_key`).
- Filter first, apologize never: when a leak class appears in real output,
  add a targeted parser filter and verify against the offending page.
- Wikiquote etiquette: `REQUEST_DELAY` between page fetches, respect 429
  backoff (already implemented); Sefaria likewise — single refs, no bulk crawl.
