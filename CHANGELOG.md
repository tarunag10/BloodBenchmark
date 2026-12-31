# Changelog

All notable changes to BloodBenchmark are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/) and the project uses semantic versioning.

## [1.0.0] - 2026-12-31

### Added

- Extended response contract: `total_ns` (overflow-safe sum via `bloodworks.fits`), `median_ns`, `p50_ns`, `p95_ns`, `p99_ns` (nearest-rank over a sorted copy), `spread_ns` (max - min), `cv_bps` (integer basis points `stddev * 10000 / mean`, guarded when `mean == 0`) and `outliers` (samples strictly above `mean * 2`, guarded against overflow).
- 16 unit tests in `workflow_tests.blood` covering single/two samples, unsorted percentiles, the p95 nearest-rank edge over twenty samples, overflow near `u64::MAX`, the 4096/4097 item limit, empty input, zero ns values, constant samples, outlier/jitter math, determinism and malformed JSON.
- 12 exact-JSON integration fixtures in `tests/cases.json`.
- Held-out evaluation suite in `evals/` (`eval.blood`, `eval_entry.blood`, `eval_tests.blood`, `run.py`, `cases.json` with 14 cases) gated at 9000 bps (90%).
- Second benchmark `bench_percentiles` alongside `bench_workflow`.
- Expanded desktop app: header, description, editable input, **Analyze** / **Load sample** / **Clear** buttons, summary panel (count, min, max, mean, median, p95, total, jitter) and status line; `Msg.LoadSample` variant; 8 desktop tests.
- Documentation: this changelog, `LICENSE` (MIT), `CONTRIBUTING.md`, `AGENTS.md`, `docs/ARCHITECTURE.md`, `examples/valid.json`, `examples/invalid.json`, `evals/README.md`.
- CI updated to Blood 0.0.28 (pinned tarball + sha256) and runs the evaluation suite.

### Changed

- Root package version is `1.0.0`; root and desktop toolchains target Blood `0.0.28`.
- Root package capabilities widened to `.Stdio`, `.Fs`, `.Env` so the evaluator entry can read its cases file and arguments.

## [0.1.0] - 2026-12-24

### Added

- Initial native Blood JSON CLI summarizing timing samples: `count`, `min_ns`, `max_ns`, `mean_ns` with item limit 4096 and duration overflow checks.
- Desktop workflow interface, workflow tests, integration fixtures and CI workflows.
