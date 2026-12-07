# HANGAR

A range board for SpaceX and Tesla: **stated ambition against measured reality.**

Both companies run on public promises with dates attached. The interesting
question is never what they said, it is what happened to what they said. HANGAR
puts the promises and the measurements on one page and lets them argue.

xAI, X, Neuralink and The Boring Company are covered too, but lightly: their
news, their claims and their sites. None of them publishes anything the page
can measure, so their claims sit on the board as "deadline passed — outcome
unverified" rather than being scored.

```
python run.py             # refresh what has gone stale, then render
python run.py --force     # refresh everything, ignoring cache age
python run.py --render    # rebuild the page from cache; no network at all
```

Output is `docs/index.html`, one self-contained file.

## Periodic, not continuous

The browser never calls an API. A scheduled job fetches, writes JSON to `data/`,
commits it, and the page reads static files. This is not an optimisation — it is
forced by Launch Library's free tier of **15 requests per hour** — but it also
means the page works offline and the refresh job and the page are fully
decoupled.

Every source declares its own `max_age` in `hangar/cache.py`, so one cron at
`0 */2 * * *` produces several different refresh rates:

| Source | max_age | Why |
|---|---|---|
| News RSS | 2h | 22 feeds; the rate GRUDGE has run at for months |
| Launch Library | 2h | 4 calls per run, under the 15/hour ceiling |
| Yahoo quotes | 2h | free, no key |
| CelesTrak | 6h | upstream itself only updates every 2h |
| SATCAT Starlink re-entries (`reentries`) | 1d | large file; decay dates post daily |
| supercharge.info | 7d | large payload, changes slowly |
| SATCAT + GCAT catalogue (`orbits`) | 7d | time-lapse; published to `docs/orbits.json` |
| CelesTrak `active` elements (`fleet`) | 7d | time-lapse end state; published to `docs/fleet.json` |

Three failure modes are handled distinctly, because conflating them is how a
dashboard lies:

- **Fetch failed** → keep the previous payload, record the error, mark the panel
  stale. An empty panel is indistinguishable from a quiet news day.
- **Upstream unchanged** → CelesTrak answers a repeat request with HTTP 403 and
  "GP data has not updated". That is a courtesy, not an error, and must not mark
  a healthy source broken.
- **Still fresh** → skip the call entirely.

## The commitments board

Three kinds of row, never mixed:

- **TRACKED** — curated in `data/targets.json`. Each carries the statement, who
  said it, when, a source URL, and a `metric` key that resolves against live
  data, so status is *computed*. This register is deliberately never populated
  from recollection; a row without a source does not belong in it.
- **CLAIMED** — detected automatically from headlines: a commitment verb, plus a
  time horizon, plus one of the two companies, minus anything reading as
  speculation, named third-party forecasts (Wedbush, Cathie Wood, ...), and
  retrospectives whose date is already past. One story syndicated to several
  outlets is one claim; the badge counts distinct outlets. These are candidates,
  shown as what somebody said, cited and linked — never as verified fact.
- **Nothing else.** No target is ever invented.

The **promise horizon** puts every dated row on one square-root time axis, one
lane per topic, with a NOW line. A deadline behind NOW is ringed red as
"deadline passed — outcome unverified", never as missed: the page has no
evidence either way.

Zero LLM calls anywhere in the pipeline, matching GRUDGE and clintrialist-report:
deterministic and free.

### Sourcing

Musk states most targets on X before any outlet reports them, so a claim from the
post itself outranks the same claim from coverage of it. X needs a real browser,
which GitHub Actions cannot cheaply provide, so collection is decoupled: an
optional local task writes `data/x_posts.json` and `hangar/xfeed.py` reads it.
When that file is missing or stale the board falls back to reported claims **and
says so on the page**. A silent downgrade from primary to second-hand sourcing
would be worse than an absent panel.

## Honest numbers

Several places where the obvious rendering would mislead, and what is done
instead:

- **Launch cadence** — the oldest month is truncated by where the sample ends, so
  it is dropped; the current month is incomplete, so it is kept but flagged.
- **Starlink by launch year** — counts only satellites *still in orbit*, so it is
  survivorship-biased and understates past years. Labelled as what it is. The
  unbiased series accumulates in `data/history.json` from the first run.
- **Tesla Q4** — never filed as its own quarterly XBRL fact. Derived as
  FY − (Q1+Q2+Q3) and marked as derived.
- **People in space** — Launch Library counts Starman, the mannequin in the
  Roadster. He is separated out rather than discarded; a Tesla in solar orbit
  belongs on this page, just not in the headcount.
- **SPCX** — listed June 2026. The price series does not cover a full earnings
  cycle, so technical levels drawn from it are weak evidence.
- **The countdown** — Launch Library reports how precisely a NET date is actually
  known. The clock never shows finer resolution than the data supports: a
  month-precision NET does not get a ticking seconds readout. The final-24-hour
  bar appears only for minute-or-better precision.
- **Quotes "today"** — computed from the prior session's close in the series.
  Yahoo's `chartPreviousClose` is the close before the *chart range* opens, a
  year ago at `range=1y`; using it made a one-year change read as a daily one.
- **The globe** — Starlink positions are propagated in the browser from the
  CelesTrak element sets for a 600-satellite sample: two-body motion plus J2
  node and perigee drift, not SGP4. Checked against SGP4 on 20 satellites:
  median error ~11 km at epoch and at +24 h, ~43 km at +72 h; low-altitude
  satellites where drag dominates reach thousands of km by +72 h. At globe
  scale a pixel is ~40 km. The caption says it is not SGP4 and that the clock
  runs at ×60 unless switched to real time.
- **The close-up** — clicking a pad or facility on the globe (or `/` →
  "Zoom → …") turns the globe to it and hands over to Esri satellite imagery.
  Facility pins come from OpenStreetMap features or Wikipedia, checked
  2026-10-08, to within ~200 m. Rows pinned only by address or nearby place say
  so and open at a lower zoom. Imagery capture dates vary by site and can
  predate construction, and the card says so.

## The globe time-lapse

The hero globe opens as a time-lapse from Sputnik 1 (1957-10-04) to today:
each launch rises from its site, its payloads join the sky, and decayed ones
drop out on their decay date. It then hands over to the live globe. Colour is
the owner group (SpaceX, rest of US, USSR/Russia, everyone else - only three
hues stay distinguishable on a scatter, so the rest is neutral and the hover
card names the owner). Shape is purpose, from GCAT's mission category; a
defense-class payload counts as military unless it is navigation. Pause, then
hover or click a satellite for its card; expand for a full-window globe with
wheel and pinch zoom.

What it is and is not:

- **Payloads only**, Earth orbit only: debris, rocket bodies and departed probes
  are excluded. 27,606 payloads, 20,087 still up (2026-10-26).
- **Historical positions are illustrative.** Each satellite flies its real
  inclination, apogee and perigee, but node and phase are synthetic because free
  element archives do not reach back to 1957. Near the present, operating
  satellites use real element sets (two-body + J2, not SGP4).
- **Altitude is compressed above 1,000 km** so GPS and the geostationary ring fit.
- "Satellites up" includes defunct ones still in orbit.

The two orbit datasets are separate files, not inlined, and refresh weekly - see
[decisions/0001](decisions/0001-orbit-data-hybrid.md) for the git-growth trade.
Preview locally with `python -m http.server -d docs`; `file://` cannot fetch them.

## External requests

The data is inlined except the two orbit files above, which the page fetches
from its own origin. The one data API called from the browser is CelesTrak's
`active` group, to upgrade the globe's end state to live elements; on failure
(including CelesTrak's 403 for a repeat request within its 2-hour cycle) the
committed copy is kept and the caption says which is shown. It also loads, from CDNs:
Leaflet and its basemap tiles (range map), Esri World Imagery tiles (globe
close-up, only when a site is clicked), d3-geo, d3-array and topojson-client
(globe), the `world-atlas` 110m coastline file (globe), and Google Fonts. Every
one fails soft: the panel that needed it says so and the rest of the page is
unaffected.

## Layout

`hangar/` — `cache` (age gating, status ledger) · `fetcher` `feeds` `scorer`
`topics` (news) · `launches` `constellation` `financials` (data clients) ·
`targets` `xfeed` `history` (the board) · `render` + `templates/` (the page).

Built from house patterns: the feed layer is ported from
`02-Maintain/clintrialist-report`, the cron from `02-Maintain/GRUDGE`, the
single-file renderer from `02-Maintain/portfolio-dashboard`, and the embedded
Leaflet map from `02-Maintain/dads80th/includes/lifemap.html`.
