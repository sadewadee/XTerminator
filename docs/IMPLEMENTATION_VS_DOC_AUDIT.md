# XHumans — Documentation vs Implementation Audit

Date: 2025-11-02
Status: Docs-first alignment pass completed; normalization updates in progress

Scope
- Compare repository implementation to claims across README and docs.
- Identify discrepancies with path:line citations.
- Recommend remediation steps prioritized for docs-first alignment.

Summary of key findings
- Missing code referenced by docs or README:
  - [src/main.py](src/main.py:1) — not found in repo; referenced in [README.md](README.md:110), [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md:120), [scripts/bootstrap_project.py](scripts/bootstrap_project.py:441)
  - [src/core/queue_manager.py](src/core/queue_manager.py:1) — not found in repo; referenced in [README.md](README.md:148), [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:708)
  - [src/core/orchestrator.py](src/core/orchestrator.py:1) — not found in repo; referenced in [README.md](README.md:147), [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:708)
- Naming divergence between docs and implementation:
  - Docs: keyword_discovery.py; Code: [discovery.py](src/phase1_keywords/discovery.py:1) noted in [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:15)
  - Docs: serp_collector.py; Code: [scraper.py](src/phase3_serp/scraper.py:1) noted in [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:26)
- Stubbed implementations vs documented success metrics:
  - Discovery parsers TODO in [KeywordDiscovery._parse_autosuggest()](src/phase1_keywords/discovery.py:178), [KeywordDiscovery._parse_related_searches()](src/phase1_keywords/discovery.py:183), [KeywordDiscovery._parse_paa()](src/phase1_keywords/discovery.py:188), [KeywordDiscovery._extract_top_terms()](src/phase1_keywords/discovery.py:193)
  - SERP extractors TODO in [SerpScraper._extract_organic()](src/phase3_serp/scraper.py:66), [SerpScraper._extract_ai_overview()](src/phase3_serp/scraper.py:71), [SerpScraper._extract_paa()](src/phase3_serp/scraper.py:76), [SerpScraper._extract_featured_snippet()](src/phase3_serp/scraper.py:81), [SerpScraper._extract_related()](src/phase3_serp/scraper.py:86)
- Overstated sections needing 'planned/target' tags:
  - Performance 'Actual' metrics in [README.md](README.md:214-222)
  - Queue worker commands in [README.md](README.md:84-106)
  - Advanced orchestrator example in [README.md](README.md:147-162)
- Broken or legacy links:
  - [docs/API.md](docs/API.md:1) — not found; linked at [README.md](README.md:258-260)
  - [CONTRIBUTING.md](CONTRIBUTING.md:1) — not found; linked at [README.md](README.md:265)
  - [LICENSE](LICENSE:1) — not found; linked at [README.md](README.md:271)
  - QUICK_START.md, CLAUDE.md, INIT_SUMMARY.md referenced in [docs/00_START_HERE.md](docs/00_START_HERE.md:24-26) — not found

Detailed findings
1) Missing modules referenced by docs
- Main entry point expected but absent: [src/main.py](src/main.py:1) per [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md:120) and [README.md](README.md:110).
- Queue system modules absent: [src/core/queue_manager.py](src/core/queue_manager.py:1), [src/core/orchestrator.py](src/core/orchestrator.py:1) as noted in [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:52-55).

2) Naming divergence
- Normalize documentation to actual files:
  - keyword_discovery.py → [discovery.py](src/phase1_keywords/discovery.py:1)
  - serp_collector.py → [scraper.py](src/phase3_serp/scraper.py:1)
- Update affected docs: [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:616-623), [docs/00_QUICK_START_DEV.md](docs/00_QUICK_START_DEV.md:85-87), [docs/00_COMPLETION_SUMMARY.md](docs/00_COMPLETION_SUMMARY.md:504-506).

3) Stubbed implementations vs claims
- Discovery returns empty due to TODO parsers: see [discovery.py](src/phase1_keywords/discovery.py:178-196).
- SERP scraper returns empty sections due to TODO extractors: see [scraper.py](src/phase3_serp/scraper.py:66-89).
- Therefore, treat metrics in [docs/09_COMPLETE_FLOW_GUIDE.md](docs/09_COMPLETE_FLOW_GUIDE.md:87-90) and [README.md](README.md:214-222) as targets, not actuals.

4) Legacy/Template documents
- [docs/00_QUICK_START_DEV.md](docs/00_QUICK_START_DEV.md:1) describes FastAPI, Alembic, and alternate structure; does not reflect current repo. Banner added; further path normalization required.
- [docs/00_START_HERE.md](docs/00_START_HERE.md:11-16,106-116) claims 69/70 tests passing and other environment assertions; not aligned with repo tests in [tests/unit/](tests/unit/__init__.py:1). Banner added.

Remediation plan (docs-first)
1. Add status banners — done:
- [README.md](README.md:1), [docs/00_START_HERE.md](docs/00_START_HERE.md:1), [docs/00_QUICK_START_DEV.md](docs/00_QUICK_START_DEV.md:1)
2. Normalize filenames/paths:
- Replace keyword_discovery.py → [discovery.py](src/phase1_keywords/discovery.py:1), serp_collector.py → [scraper.py](src/phase3_serp/scraper.py:1) across affected docs.
3. Mark planned sections:
- Workers and orchestrator examples in [README.md](README.md:84-106,147-162); Run command [README.md](README.md:110-113).
4. Convert 'Actual' metrics to 'Targets' with footnote referencing stubs.
5. Fix broken links:
- Remove [docs/API.md](docs/API.md:1); annotate [CONTRIBUTING.md](CONTRIBUTING.md:1), [LICENSE](LICENSE:1) as not found.
6. Add audit and changelog docs.

Status tracking
- See TODO checklist item statuses for progress; normalization is in progress.

Traceability index (selected)
- [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md:1)
- [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:1)
- [docs/09_COMPLETE_FLOW_GUIDE.md](docs/09_COMPLETE_FLOW_GUIDE.md:1)
- [README.md](README.md:1)
- [docs/00_START_HERE.md](docs/00_START_HERE.md:1)
- [docs/00_QUICK_START_DEV.md](docs/00_QUICK_START_DEV.md:1)
- [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md:1)
- [docs/00_COMPLETION_SUMMARY.md](docs/00_COMPLETION_SUMMARY.md:1)

Assumptions
- This audit does not modify code. Implementation tasks will be scheduled after documentation alignment.
- 'Not found in repo' indicates absence at read time; future commits may add these files.