# BloodBenchmark

**Status: complete — v1.0.0.** Native [Blood](https://github.com/anomalyco/blood) JSON CLI that summarizes supplied timing samples. It never executes benchmarks itself: it takes a JSON list of nanosecond samples and returns deterministic integer statistics.

Part of [BloodWorks](https://github.com/tarunag10/BloodWorks); consumes the `bloodworks` core helpers (`bloodworks.fits`) for overflow-safe arithmetic.

## Capabilities

Given up to 4096 timing samples (`Item { ns: u64 }`), BloodBenchmark returns:

| Field | Meaning |
| --- | --- |
| `ok`, `error` | success flag and human-readable error (empty on success) |
| `count` | number of samples |
| `min_ns`, `max_ns` | smallest and largest sample |
| `mean_ns` | integer mean (`total_ns / count`, floor) |
| `total_ns` | overflow-safe sum (checked with `bloodworks.fits`) |
| `median_ns`, `p50_ns` | lower median = nearest-rank p50 |
| `p95_ns`, `p99_ns` | nearest-rank percentiles |
| `spread_ns` | `max_ns - min_ns` |
| `cv_bps` | coefficient of variation in basis points: `stddev * 10000 / mean` (0 when `mean == 0`) |
| `outliers` | samples strictly greater than `mean * 2` (0 when `mean == 0` or `mean > u64::MAX / 2`) |

Percentiles use nearest-rank over a sorted copy: rank = `ceil(p * n / 100)`, index `rank - 1`. Results are order-independent (deterministic).

## JSON contract

Request:

```json
{"items":[{"ns":10},{"ns":20},{"ns":30}]}
```

Response:

```json
{
  "ok": true,
  "error": "",
  "count": 3,
  "min_ns": 10,
  "max_ns": 30,
  "mean_ns": 20,
  "total_ns": 60,
  "median_ns": 20,
  "p50_ns": 20,
  "p95_ns": 30,
  "p99_ns": 30,
  "spread_ns": 20,
  "cv_bps": 4082,
  "outliers": 0
}
```

`examples/valid.json` holds this request; `examples/invalid.json` is malformed JSON.

## Limits and validation

- `items` must contain 1..4096 samples; more than 4096 returns `ok: false, error: "item limit"`.
- An empty list returns `ok: false, error: "no samples"`.
- Samples are `u64` nanoseconds; if the running sum would exceed `u64::MAX`, the response is `ok: false, error: "duration overflow"`.
- Error responses keep the response shape with all numeric fields `0`.
- Malformed JSON (or non-UTF-8 input) makes the CLI exit `2`; I/O failures exit `1`; success exits `0`.

## Commands

```bash
blood pkg lock && blood pkg fetch
blood check
blood lint
blood test
blood test --engine native
blood build blood_benchmark.main -o app
python3 tests/integration.py
blood bench
python3 evals/run.py
```

Run a single request with `./app < examples/valid.json`, or `./app < examples/invalid.json` (exit code 2).

## Desktop app

`desktop/` is a native Blood UI app (`benchmark_desktop`) mirroring the same statistics kernel (`desktop/kernel.blood` is kept byte-identical to `workflow.blood` up to `bench_workflow` by CI). It has a header, description, editable JSON input, buttons **Analyze**, **Load sample** and **Clear**, and a summary panel showing count, min, max, mean, median, p95, total and jitter plus a status line.

```bash
cd desktop
blood pkg lock
blood check
blood test
blood build benchmark_desktop.main -o desktop-app
```

## Architecture

- `workflow.blood` — domain types (`Item`, `Request`, `Response`), `plan`, `process_json`, benchmarks.
- `main.blood` — stdio CLI entry (`std.sys.Stdio`), exit-code mapping (0/1/2).
- `desktop/main.blood` — UI state, `Msg` (`Edit`, `Analyze`, `LoadSample`, `Clear`), `draw`, `on`, `analyze`.
- `desktop/kernel.blood` — desktop-package copy of the statistics kernel.
- `evals/` — held-out evaluation suite (`eval.blood`, `eval_entry.blood`, `eval_tests.blood`, `cases.json`, `run.py`).
- `tests/` — exact-JSON integration fixtures and runner.

See `docs/ARCHITECTURE.md` for details.

## Evaluation method

`evals/run.py` builds the native evaluator (`benchmark_evals.main`) and runs it against 14 held-out cases in `evals/cases.json` (disjoint from `tests/cases.json`). Each case compares the decoded `Response` field-by-field against the expected response. The evaluator prints `{total, passed, failed, pass_rate_bps, failed_ids}` and exits `0` only when `pass_rate_bps >= 9000` (90%). See `evals/README.md`.

## Honest limitations

- Integer-only statistics: `mean_ns` floors, `cv_bps` truncates, and standard deviation is computed in `f64` then scaled to basis points, so very large `u64` samples lose low-order precision in `cv_bps`.
- Median for even counts is the lower median (nearest-rank p50), not the average of the two middle values.
- Outlier detection is the simple `> 2 * mean` rule, not a statistical test.
- The desktop kernel is a duplicated copy of the CLI workflow (kept in sync by a CI check) because the desktop package builds independently.
- Only JSON list input of `{ "ns": u64 }` items is supported; no streaming and no actual benchmark execution.

## Blood fleet

Part of the [BloodWorks](https://github.com/tarunag10/BloodWorks) Blood fleet — hub README, [catalog](https://github.com/tarunag10/BloodWorks/blob/main/catalog.json) and the generated [verification ledger](https://github.com/tarunag10/BloodWorks/blob/main/docs/FLEET_VERIFICATION.md).

<details>
<summary>All 30 Blood repositories</summary>

- [BloodWorks](https://github.com/tarunag10/BloodWorks) — hub: catalog, ledger, shared packages
- [Blood-AI-Switchboard](https://github.com/tarunag10/Blood-AI-Switchboard)
- [BloodAPI](https://github.com/tarunag10/BloodAPI)
- [BloodAgentOS](https://github.com/tarunag10/BloodAgentOS)
- [BloodBenchmark](https://github.com/tarunag10/BloodBenchmark)
- [BloodBrowser](https://github.com/tarunag10/BloodBrowser)
- [BloodBuild](https://github.com/tarunag10/BloodBuild)
- [BloodCache](https://github.com/tarunag10/BloodCache)
- [BloodCode](https://github.com/tarunag10/BloodCode)
- [BloodContextForge](https://github.com/tarunag10/BloodContextForge)
- [BloodContract](https://github.com/tarunag10/BloodContract)
- [BloodDB](https://github.com/tarunag10/BloodDB)
- [BloodDeploy](https://github.com/tarunag10/BloodDeploy)
- [BloodDocument](https://github.com/tarunag10/BloodDocument)
- [BloodDrive](https://github.com/tarunag10/BloodDrive)
- [BloodEvidence](https://github.com/tarunag10/BloodEvidence)
- [BloodFlow](https://github.com/tarunag10/BloodFlow)
- [BloodGit](https://github.com/tarunag10/BloodGit)
- [BloodInference](https://github.com/tarunag10/BloodInference)
- [BloodLegalLint](https://github.com/tarunag10/BloodLegalLint)
- [BloodObserve](https://github.com/tarunag10/BloodObserve)
- [BloodQueue](https://github.com/tarunag10/BloodQueue)
- [BloodReason](https://github.com/tarunag10/BloodReason)
- [BloodRegulatory](https://github.com/tarunag10/BloodRegulatory)
- [BloodResearch](https://github.com/tarunag10/BloodResearch)
- [BloodStudio](https://github.com/tarunag10/BloodStudio)
- [BloodTerminal](https://github.com/tarunag10/BloodTerminal)
- [BloodTest](https://github.com/tarunag10/BloodTest)
- [BloodTransaction](https://github.com/tarunag10/BloodTransaction)
- [BloodVector](https://github.com/tarunag10/BloodVector)

</details>
