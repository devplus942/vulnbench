# VulnBench - LLM Vulnerability Detection Benchmark

A reproducible benchmark and browser GUI for testing how well **local open-weight LLMs** (through
[Ollama](https://ollama.com)) detect vulnerabilities in C/C++ functions, compared with a **Cppcheck**
static-analysis baseline. Built for a Windows 10/11 laptop with 8 GB RAM, no paid APIs, no Docker.

> **Academic integrity.** Every result is labelled by where it came from: synthetic test data, public
> dataset, mock test fixture, real local LLM response, static-analysis finding. Only a *completed* run
> on a *public* dataset with *real Ollama* responses is classed `GENUINE_RESULT`. Everything else is
> marked `..._NOT_A_RESULT` in the GUI, in every CSV column `evidence_class`, and in `PROVENANCE.txt`.

## Quick start (Windows)

1. Install Python 3.11 or 3.12, Ollama, and (optional) Cppcheck - see `WINDOWS_DEPLOYMENT_GUIDE.md` (never run on Windows by the author).
2. Double-click `install_vulnbench.bat` (once).
3. Double-click `start_vulnbench.bat` - the app opens at http://localhost:8501.
4. In the app: **Model Configuration** -> download `qwen2.5-coder:1.5b`;
   **Dataset Management** -> import PrimeVul; **Run Experiments** -> run a small pilot first.

## Pages
Dashboard - Dataset Management - Model Configuration - Run Experiments - Vulnerability Analysis -
Model Performance Comparison - Reports and Analytics - Settings and System Information.

## Command line (same engine as the GUI)
    python -m pip install -r requirements.txt           (CLI needs only PyYAML + pandas; GUI also streamlit + plotly)
    python -m pip install pytest
    python run_tests.py
    python -m vulnbench doctor --config configs/experiment.yaml --probe
    python -m vulnbench import-dataset --file <file> --format primevul --name primevul-paired --origin public_dataset --source https://github.com/DLVulDet/PrimeVul --version <v> --license "<checked>"
    python -m vulnbench prepare --config <config>       # create (or reuse) the experiment
    python -m vulnbench run     --config <config>       # run / resume it
    python -m vulnbench report  --config <config>       # export its results
    python -m vulnbench all     --config <config>       # the three stages in order, on ONE experiment

`configs/experiment.yaml` is a pipeline check on the synthetic fixture. `configs/experiment_public_dataset.example.yaml`
is the template for a real experiment (needs an imported public dataset; PrimeVul is recommended but not yet verified).

## Verification status
Engine, CLI stages, metrics, storage, reports and the Ollama/Cppcheck adapters are covered by automated tests that use
fixtures and local fake servers. **Not yet verified:** a real Ollama and real models, real Cppcheck, the real PrimeVul/Big-Vul
files, the Streamlit GUI rendering, Windows. No experimental result exists. See `VULNBENCH_TEST_REPORT.md`.

## Layout
    app.py                       Streamlit entry point
    vulnbench/                   engine: dataset, adapters (ollama, mock fixture), prompts, parsing,
                                 runner, metrics, baseline (Cppcheck), reports, storage (SQLite), gui/
    configs/                     experiment.yaml (synthetic fixture, pipeline check only) and a public-dataset template
    data/fixtures/               SYNTHETIC test fixture (never research data)
    tests/                       automated tests (pytest)
    docs/                        deployment guide, user guide, audit, limitations, test report
    original_submission/         the submitted chapters and original prototype, unchanged (checksums included)
    legacy_prototype_outputs/    old mock outputs, kept for the record only

## Documents
`WINDOWS_DEPLOYMENT_GUIDE.md` - `VULNBENCH_ARCHITECTURAL_AUDIT_REPORT.md` - `VULNBENCH_IMPLEMENTATION_AND_REPAIR_REPORT.md` -
`VULNBENCH_TEST_REPORT.md` - `docs/USER_GUIDE.md` - `docs/IMPLEMENTATION_AND_LIMITATIONS.md` - `docs/AUDIT_AND_PLAN.md` (earlier, superseded by the audit report)
