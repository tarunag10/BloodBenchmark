# Architecture

## Overview

BloodBenchmark is a pure, deterministic statistics function surrounded by three thin shells:

```
            JSON text
               |
        main.blood (CLI, stdin -> stdout, exit 0/1/2)
               |
        workflow.blood: process_json -> plan(Request) -> Response
               |                         ^
               |                         |
     desktop/main.blood: analyze()   desktop/kernel.blood (identical copy of the kernel)
               |
        native Blood UI (ui.Scene / ui.run)

     evals/eval.blood: eval_main() -> score_case() -> process_json() + Response compare
```

## Domain kernel (`workflow.blood`)

- `Item { ns: u64 }`, `Request { items: Vec<Item> }`, `Response { ... }` all derive `std.Json`.
- `plan(req)` validates in order: item limit (`bloodworks.fits(len, 0, 4096)`), non-empty list, running-sum overflow (`bloodworks.fits(total, ns, u64::MAX)`). Any failure returns `bad(message)` — `ok: false`, the error string, every numeric field `0`.
- On success it computes `count`, `min_ns`, `max_ns`, `total_ns`, `mean_ns = total / count`, sorts a copy of the samples (`std.Vec.sort_u64`) and reads:
  - `median_ns` = sorted `[(count - 1) / 2]` (lower median)
  - `p50_ns`, `p95_ns`, `p99_ns` = sorted `[(p * count + 99) / 100 - 1]` (nearest rank; index arithmetic fits u64 for `count <= 4096`)
  - `spread_ns = max_ns - min_ns`
  - `cv_bps`: when `mean > 0`, deviations `(ns - mean).to_f64()` are squared, averaged, square-rooted with 40 Newton iterations (`fsqrt`), then scaled `sd * 10000 / mean` and truncated to `u64`; `0` when `mean == 0`
  - `outliers`: when `mean > 0` and `mean <= u64::MAX / 2`, counts samples `> mean * 2`; otherwise `0`
- `process_json(text)` decodes `Request`, runs `plan`, encodes `Response`, and propagates `std.json.Bad`.
- Benchmarks: `bench_workflow` (3 samples) and `bench_percentiles` (12 unsorted samples) exercise the whole encode/decode/plan path under `std.perf.Bencher`.

## CLI (`main.blood`)

`pub fn main() -> u8 needs { std.sys.Stdio }` reads at most 1 MiB from stdin, converts bytes to `str`, calls `process_json`, and writes the response without a trailing newline. Failure mapping: `std.sys.IoError` -> 1; `std.Malformed` (non-UTF-8) and `std.json.Bad` (malformed JSON) -> 2.

## Desktop package (`desktop/`)

- `desktop/package.blood` builds `benchmark_desktop` with the `ui` dependency (`.Blood`, FFI + `blood_ui_live_relayout_cb` callback) and `bloodworks`.
- `desktop/kernel.blood` is a copy of `workflow.blood` up to `bench_workflow` with namespace `benchmark_desktop`; CI asserts byte equality, so the UI package never drifts from the CLI kernel.
- `desktop/main.blood`: `State { input, result, status }`, `Msg { Edit(str), Analyze, LoadSample, Clear }`. `analyze(input)` rejects input longer than 1 MiB, decodes the JSON, maps malformed JSON to `"Invalid JSON"`, surfaces `Response.error` for domain errors, and formats the summary line `Samples: N | Min: .. ns | Max: .. ns | Mean: .. ns | Median: .. ns | P95: .. ns | Total: .. ns | Jitter: .. bps`. `on` mutates state; `draw` lays out header, description, field, action row (`analyze`, `sample`, `clear` keys under `root.actions`) and summary panel. `main` calls `provide { ui.WindowHost } { ui.run(...) }`.
- `desktop_tests.blood` drives interactions through `ui.Scene.open` + `ui.FakeShell` (`step_with` / `input_with`) plus direct `on`/`analyze` calls.

## Evaluation (`evals/`)

- `evals/eval.blood` (namespace `blood_benchmark`): `rate_bps`, `passes_threshold`, `responses_match` (14-field comparison), `score_case` (encode/process/decode + match, `false` on any failure), and `eval_main() -> u8 needs { std.sys.Stdio, std.sys.Env, std.sys.Fs }`.
- `eval_main` reads the cases path from `std.os.args()[0]` (empty -> `"evals/cases.json"`), reads the file with `std.sys.Fs.read_text_os`, decodes `Vec<EvalCase>`, scores each case, prints `EvalReport` JSON `{total, passed, failed, pass_rate_bps, failed_ids}`, and returns 0 iff `pass_rate_bps >= 9000`.
- `evals/eval_entry.blood` (namespace `benchmark_evals`) is a program-root `main` wrapper: the compiler only wires host services into a function named `main`, so `blood build benchmark_evals.main -o evals/eval_app` is the build target used by `evals/run.py`.
- `evals/eval_tests.blood` covers `rate_bps`, `passes_threshold`, `responses_match` and `score_case` (including malformed input).

## Tests and CI

- `workflow_tests.blood`: 16 tests, including 4096/4097 item boundary loops built with `plan(Request { items })`, `u64::MAX` overflow rejection and determinism across permutations.
- `tests/integration.py` runs `./app` for each fixture in `tests/cases.json` and asserts exact dict equality with `expected`, then checks three malformed inputs exit 2.
- `.github/workflows/ci.yml` pins Blood 0.0.28 (tarball + sha256), runs lock/fetch, check, lint, test (default + native engines), build, integration, bench and `python3 evals/run.py`.
- `.github/workflows/desktop.yml` pins the same toolchain, verifies the kernel equality check, then runs desktop check/lint/test/build/bench.
