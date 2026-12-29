# Implementation plan — iteration 2: repetition control & scripture sources

Status: **implemented** (Phases 1–3 shipped 2026-12-29; Phase 4 stretch items
open). Discovery findings this builds on: `docs/discovery.md`.

## Goal recap

1. **Repetition**: repeats are acceptable after ~180 days – 1 year, never on a
   daily/weekly cadence. Today's JSONL history has no timestamps, so "how long
   ago was this shown?" is unanswerable — that's the core gap.
2. **Sources**: integrate the keyless scripture/wisdom APIs verified in
   discovery (Human Concepts, Urantia Dhammapada/TTC, Bible, Qur'an, Sefaria).

---

## Part 1 — Repetition: SQLite-backed history with cooldown

### Why SQLite (stdlib `sqlite3`) over JSONL+timestamps

- JSONL has no primary key — it accumulated duplicate lines while the loader
  was broken, and each line grows forever.
- Cooldown is a query (`shown_at >= cutoff`), not a load-everything scan.
- `times_shown` counter + per-source stats become trivial (`--stats` flag).
- Still zero pip dependencies; single file `data/history.db` (gitignored).

### Schema

```sql
CREATE TABLE IF NOT EXISTS shown (
  key         TEXT PRIMARY KEY,   -- quote_key(text): normalized fingerprint
  text        TEXT NOT NULL,
  author      TEXT,
  source      TEXT,
  work        TEXT,               -- e.g. "The Trial (1920)", "Qur'an 2:255"
  shown_at    INTEGER NOT NULL,   -- unix epoch of last show
  times_shown INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_shown_at ON shown(shown_at);
```

Insert semantics: `INSERT … ON CONFLICT(key) DO UPDATE SET shown_at=:now,
times_shown=times_shown+1` — so a re-shown quote after cooldown refreshes its
timestamp instead of growing rows.

### Cooldown rule

- `SELECT key FROM shown WHERE shown_at >= :now - cooldown` builds the exclude
  set. Default `cooldown_days = 180` in `config.toml`, CLI-overridable
  (`--cooldown-days`).
- Effect: any repeat inside 180 days is blocked (covers daily/weekly), repeats
  after the window are allowed — matching the stated tolerance.
- Rows older than the cooldown stay in the DB (history/audit) but stop
  participating in selection. Optional `--vacuum-history` later to prune.

### Migration (JSONL → SQLite)

- On first run with no `history.db`, import `data/history.jsonl`.
- Legacy lines are `key<TAB>author` with **no timestamp**; import with
  `shown_at = file mtime` as best estimate. Conservative alternative
  (open question): import at `now` — safer against accidental repeats, but
  blocks the whole legacy pool for 180 days. **Decision: use file mtime; the
  existing `--reset-history` stays as the escape hatch.**
- JSONL is then left untouched (archive); new writes go to SQLite only.

### New CLI surface

- `--stats`: print per-source counts, DB size, quotes aging out of cooldown
  in the next 30 days, and the oldest/newest entries.
- `--cooldown-days N`: per-run override.
- `--reset-history` extends to `DELETE FROM shown` (recreate file).

### Tests / verification

1. Fresh DB: two runs in a row share zero keys (existing behavior preserved).
2. Insert a row with `shown_at = now - 200d` → quote becomes eligible again.
3. Same quote re-shown after cooldown → `times_shown` increments, row count
   unchanged (no dup-line bloat).
4. `--stats` output sanity: counts per source sum to row count.

---

## Part 2 — Scripture & wisdom sources (from discovery)

### Architecture: mirror `feeds.py` with a `scripture.py` module

Same contract as existing feeds — return `(text, author, work)` tuples;
`work` feeds the existing `Author · Work` rendering. All keyless.

| Adapter | Endpoint | Mapping | Notes |
| --- | --- | --- | --- |
| `fetch_humanconcepts(n)` | `GET /api/v1/quotes/random?limit=n` | author=`author`, work=concept title (via `/concepts/{slug}` cache), context line appended to `work` label | CC0; context lines give the "story" feel |
| `fetch_dhammapada()` | `GET urantia.dev/scriptures/dhammapada/{1..414}` | author="Buddha (tr. Müller)", work="Dhammapada {ref}" | public domain |
| `fetch_tao_te_ching()` | `GET urantia.dev/scriptures/tao-te-ching/{1..81}` | author="Laozi (tr. Legge)", work="Tao Te Ching {ch}" | public domain |
| `fetch_bible(version="BSB")` | `GET bible.helloao.org/api/BSB/{BOOK}/{ch}.simple.json` | author=book, work="Book ch:verse" | **curated book list** (Psalms, Proverbs, Ecclesiastes, Job, John, James, Sermon-on-the-Mount) to avoid genealogy/apocalypse verses; embed static book→chapter-count table to avoid extra calls |
| `fetch_quran(edition="en.sahih")` | `GET api.alquran.cloud/v1/ayah/{s}:{a}/{edition}` | work="Qur'an {s}:{a}" | embed 114 surah verse-count table; skip known-complex surahs optionally |
| `fetch_pirkei_avot()` | `GET sefaria.org/api/v3/texts/Pirkei_Avot.{c}.{m}?version=…` | work="Pirkei Avot {c}:{m}" | ethics-focused tractate; **verify public-domain version name** before shipping (some English versions are CC-BY-NC) |
| hadith (stretch) | jsDelivr `eng-bukhari` | — | many entries are transmission chains ("transmitted by al-Zuhri…"); needs a chain-text filter — defer to stretch phase |

### Batch composition (v2)

```
2 × Stoic feed            (guaranteed, as today)
1 × zenquotes.io          (guaranteed)
1 × type.fit              (guaranteed, best effort)
N × scripture/wisdom      (NEW, default N=2: humanconcepts, dhammapada/ttc,
                           bible, quran rotated randomly)
rest × Wikiquote EN/CJK   (fill)
```

- Config section:

```toml
[sources.scripture]
enabled = true
quota = 2
# rotate across: humanconcepts, dhammapada, tao, bible, quran
adapters = ["humanconcepts", "dhammapada", "tao", "bible", "quran"]
```

- CLI: `--no-scripture` mirror of `--no-other-sources`.
- Courtesy delays (existing `REQUEST_DELAY`) between scripture calls; one
  random draw per adapter per run keeps request volume trivial.

### Tests / verification per adapter

- curl each adapter once, assert text length + `work` label formatting.
- Full run with `--count 10`: expect composition lines on stderr
  (`[ok] Scripture (bible): 1/1 reserved`) and `Qur'an 2:255`-style labels.
- Repeat control: run twice consecutively; scripture draws must not repeat
  (SQLite cooldown) even though Bible/Quran draws are random-within-corpus.

---

## Phasing

| Phase | Scope | Exit criteria |
| --- | --- | --- |
| 1 | SQLite history + cooldown + migration + `--stats` | tests 1–4 above pass; legacy history imported |
| 2 | `scripture.py` with humanconcepts + dhammapada + tao | composition stderr shows 2 scripture slots filled; no repeats in double-run |
| 3 | Bible + Qur'an adapters (curated randomization) | work labels render; courtesy delays respected |
| 4 | Pirkei Avot (license-verified) + hadith chain-filter (stretch) | only if license/quality verified |
| 5 | Docs: README source table, `docs/status.md` statuses, `docs/agent.md` decision entry | docs match shipped behavior |

## Open questions — resolved 2026-12-29

1. Legacy import timestamp: **file mtime** (user: "it just needs to work").
2. Cooldown scope: **global 180 days only**; per-source overrides deferred
   until real runs show starvation.
3. Archaic English (Müller's Dhammapada, KJV-class register): **accepted**
   (user: "old english is fine").

## Shipped state (Phases 1–3)

- `history.py`: `History` class — SQLite `data/history.db` (schema in doc
  above, minus the unused `work` column), `fresh_keys()` cooldown query,
  one-time JSONL migration (mtime estimate, meta-table marker so `--reset`
  doesn't re-import), `record()` upserts with `times_shown` bump, `stats()`.
- `cli.py`: `--cooldown-days`, `--stats`, `--no-scripture`; stoic feed now
  over-fetches (7 daily + 4 random candidates) so history-filtered slots
  still fill; fallback quote is recorded too.
- `scripture.py`: five adapters (humanconcepts, dhammapada, tao, bible,
  quran) — curated tradition list (no modern self-help), curated Bible books
  (USFM codes, wisdom/gospel only), curated Qur'an surahs, 25–400 char
  window, reference-rich author labels (`Psalm 23:4`, `Qur'an 94:1`).
- Wikiquote: `**` sub-bullets skipped (annotations/sources, never quotes).
- Rotation: 2 scripture slots drawn from shuffled adapters; per-adapter
  candidate over-fetch not needed (single random draw per adapter).
