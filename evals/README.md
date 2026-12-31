# held-out evaluation suite

This directory holds a held-out evaluation for the BloodBenchmark statistics kernel. It is separate from `tests/cases.json`: the 14 cases here use different sample sets (unsorted mixes, outliers, near-`u64::MAX` values, boundary errors) so passing the unit fixtures does not guarantee passing the eval.

## Methodology

- **Cases** (`cases.json`): array of `{ "id": str, "input": str, "expected": Response }`. `input` is the exact JSON request text passed to `process_json`; `expected` is the full 14-field `Response` object. Expected values were produced by the v1.0.0 kernel and manually spot-checked against the definitions in `README.md`.
- **Scoring** (`eval.blood`, namespace `blood_benchmark`): for each case, `score_case` runs `process_json(input)`, decodes the output back into `Response`, and compares all fields (`ok`, `error`, `count`, `min_ns`, `max_ns`, `mean_ns`, `total_ns`, `median_ns`, `p50_ns`, `p95_ns`, `p99_ns`, `spread_ns`, `cv_bps`, `outliers`) with `responses_match`. Any decode failure or exception counts as a failed case.
- **Report**: `eval_main` prints a single JSON object `{ "total", "passed", "failed", "pass_rate_bps", "failed_ids" }`, where `pass_rate_bps = passed * 10000 / total` (integer floor). It exits `0` iff `pass_rate_bps >= 9000` (90%).
- **Path selection**: the cases path is taken from `std.os.args()[0]`; with no argument it defaults to `evals/cases.json` relative to the working directory.
- **Run**: `python3 evals/run.py [cases_path]` builds `evals/eval_app` from the program-root symbol `benchmark_evals.main` (the wrapper in `eval_entry.blood`; only a `main` may declare `needs`), runs it on the cases file, prints the report, asserts `total >= 12` and `pass_rate_bps >= 9000`, and exits non-zero otherwise.

## Files

- `eval.blood` — scorer helpers and `pub fn eval_main() -> u8` (namespace `blood_benchmark`).
- `eval_entry.blood` — `pub fn main() -> u8 needs { std.sys.Stdio, std.sys.Env, std.sys.Fs }` wrapper in namespace `benchmark_evals` that calls `blood_benchmark.eval_main()`.
- `eval_tests.blood` — unit tests for `rate_bps`, `passes_threshold`, `responses_match` and `score_case` (including malformed input).
- `cases.json` — 14 held-out cases.
- `run.py` — build + run + gate driver.

## Updating the suite

When the `Response` shape changes, regenerate `expected` from a reviewed build of the CLI rather than hand-editing numbers, keep every `id` unique, and never copy cases verbatim from `tests/cases.json`.
