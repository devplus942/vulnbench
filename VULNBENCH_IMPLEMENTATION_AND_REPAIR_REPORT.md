# VulnBench implementation and repair report

## How the modules now work together
1. **Configuration** (`config.py`, `paths.py`): YAML -> validated `Config`; relative paths resolve against the current folder, then the project folder. The configuration is stored verbatim in each experiment.
2. **Dataset** (`dataset.py`): `import-dataset` (or the GUI) parses a project-JSONL, PrimeVul-JSONL or Big-Vul-CSV file, records origin/source/version/licence/SHA-256, removes duplicates and label conflicts, repairs pairs that lost a member, and stores the records in SQLite together with statistics (including the pairing method and pair status).
3. **Prepare** (`runner.prepare_experiment`): re-applies de-duplication if `dedupe: true`, drops functions that do not fit the smallest context budget, draws the seeded balanced sample (complete pairs first), **prints the real number of complete pairs**, checks the query budget and creates the experiment record.
4. **Run** (`runner.run_experiment`): for each model in turn (previous model unloaded) -> strategy -> sample -> repeat: builds the prompt from the function code only, queries the adapter, parses the answer and saves it immediately. Failed requests are saved as `failed` (no prediction), retried on resume, and stop the run after N consecutive failures. Cppcheck then runs from Python; unavailable or failing runs are recorded, never faked.
5. **Report** (`reports.py`, `metrics/`): metrics from the stored responses only; CSVs, Markdown report (with a "Pairwise evaluation" section and a context-truncation warning where relevant), `config.json`, `PROVENANCE.txt`; each row carries its evidence class.
6. **Interfaces** (`cli.py`, `gui/`): both call the same functions. The CLI stages share one experiment per configuration.

## The major repairs (details in the audit report)
- **One experiment per configuration across `prepare` / `run` / `report` / `all`.** Before: three separate experiments for one workflow, with the prepared one never executed. Now `find_experiment` matches on dataset + configuration; completed experiments are not re-run (`--new` overrides); `report` selects the experiment of the given configuration.
- **Honest pair handling.** `pair_report` counts only pairs already in the data. None -> "pairwise accuracy could NOT be computed. No pairs were created artificially"; fewer than 30 -> computed on the real number and flagged; the pairing method is stated in every report.
- **Context and memory.** Possible prompt truncation is detected and disclosed; `doctor --probe` measures load, speed, token counts and the memory Ollama reports for each configured model. Sequential execution remains the plan, and fit in 8 GB is explicitly unverified.
- **Configuration honesty.** `dedupe` now has an effect; unknown keys are rejected; a missing config file gives a clear error.
- **Dependencies and instructions.** CLI needs PyYAML + pandas; GUI also streamlit + plotly; `run_tests.py` no longer pretends to run the suite without pytest.
- **Hygiene.** Hidden function-attribute state removed from loaders, raw SQL moved into `Store`, unused code removed, lint clean.

## What was deliberately not changed
Research scope, objectives, chapters, metrics definitions, prompts, parser rules, evidence classification, GUI page design, database schema (no migration needed).
No updater was added (none existed, none required).

## Honest status of "working"
- **Verified by execution here:** the full CLI workflow on the synthetic fixture with the **mock** adapter (stage cooperation, reuse, `--new`, reports, evidence labels), the real Ollama adapter against a **fake HTTP server**, metrics against scikit-learn, report generation, storage, resume, failure handling, 167 automated tests.
- **Not verified:** real Ollama and real models; real Cppcheck; real PrimeVul/Big-Vul files; Streamlit rendering; Windows.
- **No experimental result exists.** The numbers in `docs/test_evidence/cli_stage_demo_MOCK_FIXTURE.log` and in the tests are fixture output and are labelled `MOCK_FIXTURE_NOT_A_RESULT`.
- The project is **not** declared production-ready.
