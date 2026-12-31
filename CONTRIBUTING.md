# Contributing to BloodBenchmark

Thanks for helping improve BloodBenchmark. This repository is a native Blood app pinned to toolchain `0.0.28`.

## Setup

1. Install Blood 0.0.28 (see `.github/workflows/ci.yml` for the pinned Linux tarball and sha256).
2. From the repository root run `blood pkg lock && blood pkg fetch`.
3. Export `BLOOD_TOOLCHAIN=local` if you use a local toolchain install.

## Ground rules

- Keep the JSON contract stable. Any new `Response` field must also be added to `desktop/kernel.blood` (the desktop package carries an identical copy of the kernel up to `bench_workflow`), to `tests/cases.json`, to `evals/cases.json` and to `README.md`.
- `workflow.blood` and `desktop/kernel.blood` must stay byte-identical up to `\npub fn bench_workflow` after replacing the namespace; CI enforces this.
- `blood lint` must report zero findings.
- Add or update tests in `workflow_tests.blood` (and `desktop/desktop_tests.blood` for UI changes) with every behavior change.
- All arithmetic on sample values must stay overflow-safe (`bloodworks.fits`), and division must be guarded (`count > 0`, `mean > 0`).
- Held-out evaluation cases in `evals/cases.json` should not duplicate cases in `tests/cases.json`.

## Verification before a pull request

```bash
blood check
blood lint
blood test
blood test --engine native
blood build blood_benchmark.main -o app
python3 tests/integration.py
blood bench
python3 evals/run.py
(cd desktop && blood check && blood test)
```

## Commit style

Short imperative subject lines, e.g. `Add p99 percentile to Response`. Include tests and docs in the same change. Do not commit build outputs (`app`, `evals/eval_app`, `desktop/desktop-app`) or `package.lock`.
