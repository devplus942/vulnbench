# Windows deployment guide (Windows 10/11, 8 GB RAM)

> **Verification status.** The batch scripts and every step below have **not been run on Windows**. They were
> written and the Python code was tested on Linux (see `VULNBENCH_TEST_REPORT.md`). Treat the first run on your
> laptop as the real Windows test, and report anything that fails.

Everything runs locally. No Docker, no paid API keys, no cloud.

## 1. Install Python
1. Download **Python 3.11 or 3.12** (64-bit) from https://www.python.org/downloads/windows/ (3.10 to 3.13 are accepted by the installer script; 3.11/3.12 are recommended because they are the most likely to have prebuilt packages).
2. In the installer tick **"Add python.exe to PATH"**, then Install.
3. Open a new Command Prompt: `python --version`.

## 2. Install Ollama
1. Download the Windows installer from https://ollama.com/download and run it.
2. Ollama starts in the background (tray icon). Check: `ollama --version`.
3. If the service is not running: open the Ollama app, or run `ollama serve` in a terminal and leave it open.

## 3. Install Cppcheck (needed only for the static-analysis baseline)
1. Download the Windows installer (`cppcheck-<version>-x64-Setup.msi`) from https://cppcheck.sourceforge.io/
2. Install (default `C:\Program Files\Cppcheck`); tick *Add to PATH* if offered.
3. New terminal: `cppcheck --version`. If it is not found, enter the full path to `cppcheck.exe` in **Settings -> Cppcheck executable**.
If Cppcheck is missing, a run still completes but records that the baseline was **not run**; it is never faked.

## 4. Candidate models
`qwen2.5-coder:1.5b` (986 MB download) and `llama3.2:3b` (2.0 GB) exist in the Ollama library (checked on the library pages). They are
**candidates**: neither has been run by the author of this project on your computer. Download one at a time:

    ollama pull qwen2.5-coder:1.5b
    ollama pull llama3.2:3b

VulnBench runs models **sequentially** and asks Ollama to unload each one before the next. Sequential execution does **not**
guarantee that a model fits in 8 GB of RAM: measure it (step 7) and only then confirm the final models. If a model cannot be run reliably, evaluate
only the models that can and report that as a limitation.

## 5. Install VulnBench
1. Unzip the project, e.g. to `C:\VulnBench` (avoid very long paths and OneDrive-synchronised folders).
2. Double-click `install_vulnbench.bat` (creates `.venv`, installs `requirements.txt`, runs `doctor`).

Manual alternative from the project folder in Command Prompt:

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m pip install pytest scikit-learn      (only for the tests; scikit-learn is optional)

**What is really required.** The command-line stages need only `PyYAML` and `pandas` (pandas installs `numpy`).
The browser interface additionally needs `streamlit` and `plotly`. `matplotlib` and `scikit-learn` are **not** used by the
program (scikit-learn is used only by one optional test file as an independent check of the metrics).
If you only run `python -m pip install pyyaml scikit-learn matplotlib pandas numpy`, the command-line stages and the tests will work (plus `pytest`), but the browser interface will not start until `streamlit` and `plotly` are installed.

## 6. Run the tests
Double-click `run_tests.bat`, or:

    .venv\Scripts\python run_tests.py

(`pytest` is required: `python -m pip install pytest`.) Two tests are skipped unless Cppcheck (real analysis test) and Streamlit (GUI smoke test) are installed. Expect them to run on your computer once both are installed.

## 7. Check your machine before any experiment
    .venv\Scripts\python -m vulnbench doctor --config configs\experiment.yaml --probe

This reports Ollama, Cppcheck and RAM, then sends one fixed non-dataset prompt to each configured model and prints the measured answer time,
token counts and the memory size Ollama reports for the loaded model (`ollama ps` shows the same). It measures compatibility and speed only, not accuracy.
Record these numbers in Chapter Four. Until you have run it, model compatibility, RAM use and speed are **unverified**.

## 8. Get a real dataset (PrimeVul recommended, not yet verified)
Source: https://github.com/DLVulDet/PrimeVul (the repository page shows an MIT licence for the repository; check the data terms and the licences of the underlying projects yourself).
Download the file you need from the links in its README, then either use **Dataset Management -> Import dataset**, or:

    .venv\Scripts\python -m vulnbench import-dataset --file C:\data\primevul_test_paired.jsonl --format primevul --name primevul-paired --origin public_dataset --source https://github.com/DLVulDet/PrimeVul --version <version> --license "<licence you checked>"

The import prints the number of records, duplicates removed, label conflicts removed, complete pairs and the **pairing method**.
For PrimeVul the pairing is a heuristic (consecutive records with the same project and commit); compare the printed pair count with the dataset documentation before trusting it.
If no pairs (or few) are found, pairwise accuracy is not computed (or is flagged) and the report says so. Pairs are never created artificially.
Big-Vul (CSV with `func_before`, `func_after`, `vul`) is supported with format `bigvul`; pairs exist only where `func_after` really differs from `func_before`.

## 9. Run an experiment (command line)
Copy `configs\experiment_public_dataset.example.yaml`, set `dataset.name`, then, from the project folder:

    .venv\Scripts\python -m vulnbench prepare --config configs\my_experiment.yaml
    .venv\Scripts\python -m vulnbench run     --config configs\my_experiment.yaml
    .venv\Scripts\python -m vulnbench report  --config configs\my_experiment.yaml
    .venv\Scripts\python -m vulnbench all     --config configs\my_experiment.yaml

All four act on the **same** experiment for the same configuration: `prepare` creates it (or reuses it), `run` executes it (resuming an unfinished one, skipping a completed one),
`report` exports it, `all` does the three in order. `--new` forces a fresh experiment. `run` and `all` exit with code 2 if the experiment did not complete.
Check the **Evidence class** line printed after the report: only `GENUINE_RESULT` (public dataset, real local model, completed run) may be reported as a research finding.
`configs\experiment.yaml` uses the synthetic test fixture and can only ever produce a pipeline test.

## 10. Start the browser interface
Double-click `start_vulnbench.bat` (opens http://localhost:8501; keep the black window open). The interface has never been rendered by the author; see `VULNBENCH_TEST_REPORT.md`.

## Troubleshooting
| Symptom | Fix |
|---|---|
| `'python' is not recognized` | Reinstall Python with *Add to PATH*, open a new terminal. |
| `pip` install fails | Use Python 3.11/3.12; check internet/proxy; rerun `install_vulnbench.bat`. |
| `pytest is not installed` | `.venv\Scripts\python -m pip install pytest` |
| Port 8501 busy | Close the other Streamlit window, or edit the port in `start_vulnbench.bat`. |
| Ollama offline | Start Ollama (tray app or `ollama serve`); set the address in Settings if you changed it (default `http://127.0.0.1:11434`, or `OLLAMA_HOST`). |
| "Model ... is not installed" | `ollama pull <model>`, then run again; finished queries are not repeated. |
| "N consecutive failed requests" | Model crashed or timed out (out of memory?). Try the smaller model, lower the context window, close other programs, run again. |
| Report says "prompt may have been truncated" | The prompt reached the context limit. Raise `context_limit` or use a smaller sample of shorter functions. |
| Many "invalid" answers | The model did not follow the `Verdict:` format. This is a real result; it is counted and reported. |
| Cppcheck "not analysed" | Isolated functions often lack headers/types; reported with the reason and excluded from baseline metrics. |
| Reset everything | Close the app, delete `data\vulnbench.sqlite`. |
