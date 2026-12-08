# VulnBench architectural audit report

Scope: the uploaded `VulnBench-Project.zip` (SHA-256 `b796dbad963292f39effb2ea8b35b1be8659baf4354b3934d318d0dd013d5fc3`).
This file is byte-identical to the project delivered at the end of the previous stage, so the audit covers code I wrote earlier.
Approved scope: Chapters 1-3 (FINAL versions). Chapters, research methodology and the scope were not changed.
A recoverable copy of the project as uploaded is in `pre_audit_backup/VulnBench-Project_pre_audit.zip`.

## 1. Original project structure (72 files)
- `vulnbench/` (34 modules): `cli`, `config`, `dataset`, `parsing`, `paths`, `provenance`, `reports`, `runner`, `storage`, `sysinfo`, `baseline`;
  `adapters/` (`base`, `mock`, `ollama`), `prompts/templates`, `metrics/` (`core`, `summary`), `gui/` (11 modules).
- Entry points: `python -m vulnbench` (`__main__` -> `cli.main`), `app.py` (Streamlit), `run_tests.py`.
- Configuration: `configs/experiment.yaml`, `.streamlit/config.toml`. Dependencies: `requirements.txt`, `requirements-dev.txt`.
- Tests: 9 test files + `conftest.py` (116 passing, 2 skipped before the audit). Windows: `install_vulnbench.bat`, `start_vulnbench.bat`, `run_tests.bat`.
- Data/legacy: `data/fixtures/synthetic_sample_pairs.jsonl` (synthetic), `legacy_prototype_outputs/` (old mock outputs), `original_submission/` (earlier chapters, references, prototype, checksums).
- Docs: 5 files in `docs/`, `README.md`.

## 2. Dependency and integration map
```
__main__ -> cli -> config -> paths
                 -> dataset -> provenance, paths
                 -> runner  -> dataset, config, parsing, prompts.templates, baseline,
                               adapters.{base,mock,ollama}, provenance, paths
                 -> reports -> dataset, metrics.summary -> metrics.core, provenance
                 -> storage (SQLite, used by cli/runner/reports/gui)
                 -> adapters.ollama (doctor, probe), baseline (doctor), sysinfo (doctor)
app.py -> gui.* -> the same runner / reports / dataset / storage / adapters.ollama / baseline / sysinfo (GUI contains presentation only)
```
Checked mechanically: no import cycles (AST analysis); every module imports (the GUI modules only with stand-ins for `streamlit`/`plotly`, see test report); every `runner./reports./ds./prov./store./ui.` attribute used by the GUI exists.
The CLI and the GUI call the same `runner`, `reports`, `dataset` and `storage` functions; neither re-implements research logic.
The CLI import graph loads only `yaml`, `pandas` and `numpy` from third-party packages (verified: `streamlit`, `plotly`, `sklearn`, `matplotlib` are not imported).

## 3. Problems identified, root causes and repairs
| # | Problem (evidence) | Severity | Root cause | Repair |
|---|---|---|---|---|
| 1 | `prepare` then `run` created **two** experiments; the prepared one stayed `created` forever; `all` made a third (reproduced: experiments 1,2,3 for one config) | High | Every stage called `prepare_experiment`, which always inserts a row; stages had no shared identity | `runner.find_experiment` / `prepare_or_reuse` match an experiment by dataset + configuration (ignoring `output_dir`); CLI stages reuse it. Completed experiments are not re-run; `--new` forces a fresh one. GUI keeps its create-new behaviour (it calls `prepare_experiment`). |
| 2 | `report --config X` exported the **latest experiment of any configuration** | High | `report` used `list_experiments()[0]` and ignored the config | `report` resolves the experiment from the configuration (or `--experiment`); if none matches it stops with an explanation (exit 1) |
| 3 | `dedupe:` in the YAML was read but never used | Medium | Dedupe happened only at import; config key dead | `prepare_experiment` honours `cfg.dedupe` (idempotent de-duplication with a logged count) |
| 4 | Relative dataset/config paths worked only from the project folder | Medium | Paths used as given (current folder) | `paths.resolve_input_path` (current folder, then project folder); clear `Configuration file not found` error |
| 5 | Pair availability was not disclosed; no statement when pairs are absent or few | High (research integrity) | Only `n_pairs` in the CSV | `dataset.pair_report`/`pair_statement`; printed at `prepare`; "Pairwise evaluation" section in every report with the real count and the **pairing method**; dataset stats record `pairing_method` and `pair_status`. No pair is ever created. |
| 6 | Possible silent prompt truncation by Ollama not detected | Medium | `prompt_eval_count` ignored | `Response.warning`; stored on the response, counted as `truncation_warnings`, shown in the report. Heuristic (`prompt_eval_count >= context_limit`) is **unverified against a real Ollama**. |
| 7 | No way to measure model compatibility, speed or memory | Medium | Only `doctor` status text | `doctor --config X --probe` + `adapters.ollama.probe_model` (fixed non-dataset prompt, `/api/ps` memory) - measured values only |
| 8 | Loader invalid-record counts passed through function attributes (`load_primevul.last_invalid`) | Medium | Hidden global state, not thread-safe | Loaders return `(rows, n_invalid)` |
| 9 | `run_tests.py` silently ran only the 7 prototype tests when pytest was absent, which looks like a pass of the suite | Medium | Fallback runner | Now stops with an explicit "pytest is not installed" message (exit 2) |
| 10 | `requirements.txt` pinned exact versions never installed together; documented install command (`pyyaml scikit-learn matplotlib pandas numpy`) did not match what the code needs | Medium | Mismatch between instructions and imports | Lower-bound ranges; documented that the CLI needs only PyYAML + pandas, the GUI also streamlit + plotly; scikit-learn/matplotlib are not used by the program |
| 11 | Raw SQL executed from the runner, bypassing `Store` | Low | Shortcut | `Store.update_run_metadata` |
| 12 | Unused legacy function `load_and_prepare` | Low | Prototype leftover | Removed (confirmed unreferenced by code, tests and docs). `dedupe()` kept: used by the tests |
| 13 | Unused imports/variables (15 findings from ruff), implicit-Optional type hints | Low | Hygiene | Cleaned; ruff `F,E9,PLE` now clean |
| 14 | Docs out of date (Chapter set, NFR count, proprietary-model decision, test counts, README title) | Low | Written for the earlier chapters | Updated; old docs marked superseded |
| 15 | Windows installer rejected Python 3.13 with a warning | Low | Version cap `<= 3.12` | Accepts 3.10-3.13 |
| 16 | Expected user errors (dataset not imported, bad config, query budget) ended in a Python traceback | Low | No error boundary in `main` | `main` prints `Error: ...` and returns exit code 1 for these; unexpected errors still raise |

Items examined and found **not** to be defects: the mypy "assignment to variable `e`" in `gui/page_run.py` (a loop variable reuse, not a use-after-except bug);
`mock` being an allowed adapter in YAML (its results are classified `MOCK_FIXTURE_NOT_A_RESULT` and excluded from default comparisons);
no label leakage (the label reaches only fixture adapters through a side channel, and a test now asserts prompts contain no label, id or pair id);
no fake predictions for failed requests (failed rows have `verdict = NULL`, status `failed`, and the experiment becomes `failed`);
metrics formulas (cross-checked against scikit-learn on 25 random cases and four degenerate cases; zero-division convention 0.0, same as `zero_division=0`).

## 4. Files added, modified, removed
Added: `configs/experiment_public_dataset.example.yaml`, `tests/test_integration.py` (22 tests), `tests/test_metrics_crosscheck.py` (29 tests), `WINDOWS_DEPLOYMENT_GUIDE.md`, `VULNBENCH_*` reports, `docs/test_evidence/*`, `pre_audit_backup/`.
Modified (source): `vulnbench/cli.py` (regenerated), `runner.py`, `storage.py`, `config.py`, `paths.py` (regenerated), `dataset.py`, `reports.py`, `metrics/summary.py`, `adapters/base.py`, `adapters/mock.py`, `adapters/ollama.py`, `baseline.py` (unused import), `gui/page_analysis.py`, `gui/page_run.py`, `gui/page_settings.py` (unused imports/variable only).
Modified (other): `run_tests.py`, `run_tests.bat`, `install_vulnbench.bat`, `requirements.txt`, `requirements-dev.txt`, `README.md`, `docs/USER_GUIDE.md`, `docs/IMPLEMENTATION_AND_LIMITATIONS.md`, `docs/AUDIT_AND_PLAN.md` (superseded note), `docs/TEST_REPORT.md` and `docs/WINDOWS_DEPLOYMENT_GUIDE.md` (now pointers), `tests/conftest.py` (fake `/api/ps`, configurable prompt tokens), small lint fixes in `tests/test_dataset.py`, `test_gui.py`, `test_ollama.py`, `test_runner.py`.
Removed: `dataset.load_and_prepare` (function). No file was deleted.
Regenerated whole files: `vulnbench/cli.py`, `vulnbench/paths.py`, `run_tests.py`, `run_tests.bat`, `requirements*.txt`, `WINDOWS_DEPLOYMENT_GUIDE.md`.

## 5. Module compatibility findings
- Dataset loaders produce `{id, code, label, pair_id, cwe, project, commit_id, meta}`; storage, sampling, runner and reports all consume exactly that structure.
- All adapters return `Response`; the runner stores status `ok|invalid|failed` and never substitutes a mock.
- All prompting strategies go through `templates.build(strategy, code)`; the parser is strict (`Verdict:` line only).
- Metrics receive only valid repeat-0 answers; invalid and failed requests are counted separately.
- Results are keyed `(experiment_id, key)` with `INSERT OR REPLACE`, so a query is stored once; an experiment records its configuration, seed, versions and sample ids.
- Mock/synthetic/incomplete results carry their evidence class in the database, CSVs, Markdown report and `PROVENANCE.txt`; `comparison_table` excludes non-genuine experiments by default.
- No duplicated configuration systems or alternative implementations remain.

## 6. Dataset integration status
| Item | Status |
|---|---|
| Project JSONL, PrimeVul JSONL and Big-Vul CSV loaders | Implemented; tested **only on small hand-made files in those layouts** |
| PrimeVul | **Not downloaded, not tested on real files.** Field names and the adjacent-record pairing rule are assumptions from public descriptions; they are flagged as a heuristic in the import statistics and reports |
| Big-Vul | **Not downloaded, not tested on real files.** Pairs are formed only when `func_after` differs from `func_before` in the same record |
| Licence / provenance | Source, version, licence text, SHA-256 are recorded at import; the licence is whatever the user states, **not checked by the software** |
| Pairs | Counted from the records; none created. None -> pairwise accuracy not computed and stated; < 30 -> computed but flagged |

## 7. Model integration status
| Item | Status |
|---|---|
| Ollama adapter (HTTP, errors, timeouts, malformed replies, resume, no-mock-fallback, truncation warning) | Tested against a **local fake HTTP server** (test fixture). **Not tested against a real Ollama.** |
| Tags `qwen2.5-coder:1.5b` (986 MB) and `llama3.2:3b` (2.0 GB) | Exist on the Ollama library pages (checked online). **Never run by the author**; compatibility, RAM use, speed and context behaviour are **unverified** until `doctor --probe` is run on the target computer |
| Sequential execution | Implemented (one model at a time, `keep_alive: 0` unload). It is a plan, not proof that a model fits in 8 GB |

## 8. CLI and GUI integration status
- CLI: `prepare`, `run`, `report`, `all`, `doctor`, `import-dataset` registered and exercised through `cli.main` in automated tests and by running `python -m vulnbench` (see test report).
- GUI: imports resolve (with stand-ins for Streamlit/Plotly) and all pages execute against a recording stand-in in the existing test-suite. **Streamlit and Plotly are not installed here; the GUI has never been started or rendered.**
- Cppcheck: unavailable/failed/unparsable runs are recorded as `not_analysed` with a reason, tested with a fake executable only. **Real Cppcheck was not run.**
- No updater exists in the project and none was added.

## 9. Testing results
See `VULNBENCH_TEST_REPORT.md`: 167 passed, 2 skipped, 0 failed.

## 10. Remaining limitations
1. No real Ollama, model, Cppcheck, PrimeVul/Big-Vul file, Streamlit rendering or Windows execution has been verified.
2. The PrimeVul pairing rule and the truncation heuristic are unverified assumptions.
3. The Cppcheck verdict rule (any finding of severity error/warning, excluding context noise) is a modelling choice to be fixed and justified in Chapter Four.
4. Few-shot examples are two fixed hand-written snippets; results are sensitive to that choice.
5. The 30-pair caution threshold is a project convention, not a statistical rule.
6. Remaining mypy notes (9, annotation style only) were left; they do not affect behaviour.
7. Only one experiment runs at a time (by design, 8 GB RAM). No authentication (localhost use).

## 11. Manual verification still required (on the target Windows computer)
1. `install_vulnbench.bat`, `run_tests.bat` (the two skipped tests should then run: real Cppcheck and Streamlit smoke).
2. `python -m vulnbench doctor --config configs\experiment.yaml --probe` and record latency and memory for each candidate model.
3. Download and inspect the real dataset; confirm licence, splits and pair count; check the printed pairing method against the dataset documentation.
4. Start the GUI and click through every page once; run a small pilot through both the GUI and the CLI.
5. Run a pilot with real Cppcheck and look at the `not_analysed` reasons.
