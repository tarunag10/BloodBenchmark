# BloodBenchmark desktop

Native Blood UI app (`benchmark_desktop`) that summarizes timing samples with the same kernel as the CLI. Built with the `ui` dependency (`.Blood`, FFI + `blood_ui_live_relayout_cb`) and `bloodworks`.

## Features

- Header "BloodBenchmark" and a short description of the statistics.
- Editable JSON input field, pre-filled with a three-sample request.
- Buttons: **Analyze** (`blood_benchmark`-style summary), **Load sample** (fills an 8-sample request), **Clear** (empties input and resets status).
- Summary panel listing the formatted summary line — count, min, max, mean, median, p95, total and jitter (`cv_bps`) — plus a status line (`Status: idle`, `Status: ok`, `Status: sample loaded`, or the error message).
- Errors: input over 1 MiB -> `Input exceeds 1 MiB`; malformed JSON -> `Invalid JSON`; domain errors (`no samples`, `item limit`, `duration overflow`) are shown verbatim.

## Structure

- `package.blood` — package manifest, toolchain `0.0.28`.
- `kernel.blood` — identical copy of the root `workflow.blood` kernel up to `bench_workflow`, namespace `benchmark_desktop`. CI checks byte equality, so edit the root file and re-copy.
- `main.blood` — `State { input, result, status }`, `Msg { Edit(str), Analyze, LoadSample, Clear }`, `analyze`, `draw`, `on`, `main`, and `bench_desktop_action`.
- `desktop_tests.blood` — 8 tests: initial state, Edit message, Analyze via button, malformed input, empty samples, input cap, Load sample button, Clear button.

## Commands

```bash
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build benchmark_desktop.main -o desktop-app
blood bench
```

See `../README.md` and `../docs/ARCHITECTURE.md` for the domain contract.
