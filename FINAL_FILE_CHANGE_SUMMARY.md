# File change summary (against the uploaded project, SHA-256 b796dbad...d5fc3)

| Status | Files |
|---|---|
| Added | `configs/experiment_public_dataset.example.yaml`; `tests/test_integration.py`; `tests/test_metrics_crosscheck.py`; `WINDOWS_DEPLOYMENT_GUIDE.md`; `VULNBENCH_ARCHITECTURAL_AUDIT_REPORT.md`; `VULNBENCH_IMPLEMENTATION_AND_REPAIR_REPORT.md`; `VULNBENCH_TEST_REPORT.md`; `FINAL_FILE_CHANGE_SUMMARY.md`; `docs/test_evidence/` (4 files); `pre_audit_backup/VulnBench-Project_pre_audit.zip` |
| Regenerated (whole file rewritten) | `vulnbench/cli.py`; `vulnbench/paths.py`; `run_tests.py`; `run_tests.bat`; `requirements.txt`; `requirements-dev.txt` |
| Modified (source) | `vulnbench/runner.py`; `storage.py`; `config.py`; `dataset.py` (also: `load_and_prepare` removed); `reports.py`; `metrics/summary.py`; `adapters/base.py`; `adapters/mock.py`; `adapters/ollama.py`; `baseline.py`; `gui/page_analysis.py`; `gui/page_run.py`; `gui/page_settings.py` |
| Modified (other) | `install_vulnbench.bat`; `README.md`; `docs/USER_GUIDE.md`; `docs/IMPLEMENTATION_AND_LIMITATIONS.md`; `docs/AUDIT_AND_PLAN.md`; `docs/TEST_REPORT.md` (pointer); `docs/WINDOWS_DEPLOYMENT_GUIDE.md` (pointer); `tests/conftest.py`; `tests/test_dataset.py`; `tests/test_gui.py`; `tests/test_ollama.py`; `tests/test_runner.py` |
| Removed | function `dataset.load_and_prepare` only. No file deleted |
| Unchanged | `app.py`, `vulnbench/parsing.py`, `prompts/`, `metrics/core.py`, `provenance.py`, `sysinfo.py`, `gui/` (other 8 modules), `configs/experiment.yaml`, `data/fixtures/`, `legacy_prototype_outputs/`, `original_submission/`, `start_vulnbench.bat`, `.streamlit/`, remaining tests |
