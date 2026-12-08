# VulnBench test report

Environment: Linux (cloud sandbox), Python 3.13.18, pytest 9.1.1, pandas 3.0.5, PyYAML 6.0.3, scikit-learn 1.9.1 (optional), no network for package installs.
**Not installed:** streamlit, plotly, Ollama, Cppcheck. **Not available:** Windows, real dataset files.
Raw outputs: `docs/test_evidence/`.

## 1. Commands executed and results
| Command | Result |
|---|---|
| `python -m compileall -q vulnbench tests app.py scripts run_tests.py` | OK, no syntax errors |
| Import of every `vulnbench` module (`pkgutil.walk_packages`, excluding `__main__`) | All non-GUI modules import. The five GUI modules that import `plotly` fail **only because plotly is not installed** (`ModuleNotFoundError`); with stand-in `streamlit`/`plotly` modules all 11 GUI modules import. This is an import check only, not a GUI test |
| Import-cycle analysis (AST) | No cycles |
| GUI attribute check: every `runner./reports./ds./prov./store./ui.` reference in `gui/` and `app.py` exists | No missing attributes |
| CLI import graph | Loads only `yaml`, `pandas`, `numpy`; not `streamlit`, `plotly`, `sklearn`, `matplotlib` |
| `ruff check --select F,E9,PLE` (undefined names, unused imports/variables, syntax errors) | All checks passed (15 findings before the audit) |
| `mypy vulnbench --ignore-missing-imports` | 9 notes remaining (annotation style, no behavioural defect); 23 before |
| `python run_tests.py` / `python -m pytest tests -v -rs` | **167 passed, 2 skipped, 0 failed** (22 s) |
| `python -m vulnbench prepare / run / report / all --config configs/experiment.yaml` (shipped config, no Ollama) | `prepare` exit 0; `run` exit 2 (clear "Ollama is not installed or not reachable" failure, experiment `failed`, nothing invented); `report` exit 0 with `PIPELINE_TEST_NOT_A_RESULT` and a "not completed" notice; `all` exit 2. **One experiment** was used throughout (before the repair: three) |
| Same four commands with a **mock-adapter** config (`docs/test_evidence/cli_stage_demo_MOCK_FIXTURE.log`) | prepare creates experiment 1; run executes it (completed); report exports it; `all` reuses it and does not re-run; `all --new` creates experiment 2. Evidence class `MOCK_FIXTURE_NOT_A_RESULT`. Cppcheck baseline recorded as "NOT run" |

## 2. Passed tests by file
| File | Passed | What it covers |
|---|---|---|
| test_baseline.py | 7 | Cppcheck XML parsing, not-analysable cases, fake executable, missing tool |
| test_core.py | 7 | prototype regression tests |
| test_dataset.py | 15 | loaders, validation, de-duplication, sampling, pairs, fixture hash guard |
| test_gui.py | 30 | every page executes with a recording stand-in for Streamlit; buttons wired (**not a real Streamlit run**) |
| test_integration.py | 22 | CLI stage cooperation, report selection, relative paths, config honesty, dedupe, pairs none/few/ok, Big-Vul pair rule, truncation warning, probe, no label/id leakage into prompts, failed requests never predictions, mock/synthetic never genuine, loader invalid counts, clear error messages and exit code 1 for expected user errors |
| test_metrics.py | 7 | metric formulas, pairwise, consistency, bootstrap |
| test_metrics_crosscheck.py | 29 | accuracy, precision, recall, F1, MCC, confusion matrix, FPR against scikit-learn (25 random + 4 degenerate cases) |
| test_ollama.py | 11 | the real Ollama adapter code against a **fake local HTTP server** |
| test_prompts_parsing.py | 19 | templates, strict verdict parsing |
| test_reports.py | 7 | tables, provenance, comparison filter |
| test_runner.py | 13 | experiment run/resume/budget/failure, background manager, stale runs |
| **Total** | **167** | |

## 3. Failed tests
None.

## 4. Skipped tests (blocked by missing external software)
| Test | Reason |
|---|---|
| `test_baseline.py::test_real_cppcheck_if_installed` | Cppcheck is not installed here |
| `test_gui.py::test_real_streamlit_app_smoke` | Streamlit is not installed here (no package access) |

## 5. Not tested at all (cannot be done in this environment)
- Real Ollama and the candidate models `qwen2.5-coder:1.5b` and `llama3.2:3b`: availability, compatibility, RAM use, speed, context behaviour, truncation heuristic.
- Real Cppcheck analysis of dataset functions.
- Real PrimeVul or Big-Vul files (loaders, pairing rule, licence).
- Real Streamlit start-up, rendering, page behaviour in a browser.
- Windows: `install_vulnbench.bat`, `start_vulnbench.bat`, `run_tests.bat`, Windows paths.
- The documented command `python -m pip install pyyaml scikit-learn matplotlib pandas numpy` was **not run** (no package access); what the code imports was checked instead. `pytest` must be installed in addition for `python run_tests.py`.

## 6. Tests that need manual verification on the target Windows computer
See section 11 of `VULNBENCH_ARCHITECTURAL_AUDIT_REPORT.md` and `WINDOWS_DEPLOYMENT_GUIDE.md`.

## 7. What a green suite does and does not prove
It shows the engine, storage, CLI stages, metrics and reports behave as specified on fixtures and a fake server. It does **not** show that real models, real tools, the real datasets, the GUI or Windows work, and no experimental result follows from it.
