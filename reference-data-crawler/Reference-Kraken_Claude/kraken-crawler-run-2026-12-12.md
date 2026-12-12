# Reference Kraken crawler – first run (2026-12-12)

- Code: `reference-data-crawler/kraken_crawler/` (delivered as zip; not pushed). CLI: register → access → crawl → ingest → build → export.
- Events defined: EVT-2025-06, EVT-2025-09, EVT-2025-10 (15 Oct–6 Nov 2025), EVT-2025-11, EVT-2026-10, EVT-2026-11.
- Result: 57 items (14 linked reposts), 73 observations, 21 tickets (one per site + event), 42 unresolved cases.
- Collection was done with web search/fetch tools because the cloud host could not reach source sites; run `access`/`crawl` locally.
- Social media (X, Facebook, Instagram, TikTok) not collected: needs approved APIs or manual exports. Not scraped.
- Export is blocked until `human_decisions.csv` has decisions and `map_requirements` (assessment unit, acquisition interval, legend version) are set in the project config.
- Review sheet: https://claude.ai/artifact/JGFPxs7h2Ro8p1gL5uY3f2
