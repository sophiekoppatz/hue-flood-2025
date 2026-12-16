# Reference Kraken crawler – Huế floods

Turns news, official bulletins and (approved) social posts about the Huế floods into
reviewable reference cases for satellite flood-map validation, following the Reference Kraken
workflow (project scope → source access → extraction → Python checks → human review → results).

## Run

```bash
pip install requests beautifulsoup4 lxml pillow          # + geopandas shapely for GeoPackage export
cd reference-data-crawler/Reference-Kraken_Claude
export KRAKEN_CONTACT="your-email"                       # sent in the User-Agent

python -m kraken register          # catalogue (../catalog_from_heterogeneous_sources) -> config/sources.json
python -m kraken access            # robots.txt / login / HTTP check per source -> data/access_log.csv
python -m kraken crawl --sitemaps  # feeds, ReliefWeb API, sitemaps -> article pages -> data/raw_items.jsonl
python -m kraken ingest seed/collected_2026-12-12.json   # items collected by hand / by search tools
python -m kraken build             # ledger, repost links, tickets, review table
python -m kraken export            # refuses until human decisions + map requirements exist
```

Re-running `crawl` + `build` updates tickets in place. A ticket whose evidence changed is flagged
`evidence_changed=yes`, and an earlier decision recorded with another `evidence_hash_at_decision` is not exported.

## Rules built in

| Kraken rule | Where |
|---|---|
| Provenance: original URL, publisher, retrieval time, reuse terms | `data/evidence_ledger.csv` (`reuse_terms` blank unless read on the source) |
| Observation time ≠ publication time | `observations.csv` `observation_date/time` vs ledger `published_at`; a year is never filled in from the publication date if the text/caption does not state it |
| Propose a label, explain the evidence, leave unknowns blank | `proposed_label` ∈ {flooded, visibly_dry, blank}; `basis` = visible / reported / measured / forecast; forecasts never get a label |
| Link reposts | same story URL variants, declared syndication, identical headline, image aHash (when images are downloaded) |
| One ticket per project, site and event | `data/tickets.csv` – `HUEFL-<event>-<site>` |
| Keep unresolved cases separate | `review/unresolved_cases.csv` (undated/yearless observations grouped by site + candidate event; screened items) |
| Human decision before export | `review/human_decisions.csv` → `export/` only `verified` rows with label, time and geometry; `config/project_hue_floods.json › map_requirements` must be filled |
| Evidence gaps | a missing report never becomes "dry" |

## Social media

Not scraped. X, Facebook, Instagram and TikTok forbid automated collection without their
official APIs. Set `X_BEARER_TOKEN`, `META_CONTENT_LIBRARY_TOKEN` or `TIKTOK_RESEARCH_TOKEN`
once access is approved, or put manually exported post URLs into a seed file (same format as
`seed/build_seed_2026-12-12.py`).

## This run (2026-12-12)

The cloud machine that built this could not reach the source sites (network allow-list), so the
first collection was done with web search / page-fetch tools and ingested from `seed/`.
`collection_method` = `web_search_snippet` means only the search extract was read; `web_fetch_page`
means the page was read. Run `access` and `crawl` from your own machine to collect directly.
