<div align="center">
  <a href="#tuwaiq-shield-v20">
    <img src="web/branding/wordmark.png" alt="TUWAIQ Shield wordmark" width="430">
  </a>
  &nbsp;&nbsp;
  <img src="web/branding/crest.png" alt="TUWAIQ Shield mountain and circuit crest" width="130">
  <h1 id="tuwaiq-shield-v20">TUWAIQ Shield <sup>v2.0</sup></h1>
  <p><strong>Adversarial AI Security · Data Integrity · Model Resilience</strong></p>
  <p><em>Protect the data. Secure the intelligence.</em></p>
  <p><strong>Built by Abdullah Muhammad Mushtaq</strong></p>
</div>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11%20tested-3776AB?logo=python&logoColor=white" alt="Python 3.11 tested"></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI"></a>
  <a href="https://scikit-learn.org/stable/"><img src="https://img.shields.io/badge/ML-scikit--learn-F7931E?logo=scikitlearn&logoColor=white" alt="scikit-learn"></a>
  <a href="https://github.com/AbdullahMushtaq67"><img src="https://img.shields.io/badge/GitHub-AbdullahMushtaq67-181717?logo=github&logoColor=white" alt="Author's GitHub profile"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT%20(code%20only)-blue.svg" alt="MIT license for original code only"></a>
  <img src="https://img.shields.io/badge/Execution-local--only-286b50" alt="Local-only execution">
  <img src="https://img.shields.io/badge/Status-educational%20research-526c60" alt="Educational research project">
</p>

<p align="center">
  <a href="#highlights">Highlights</a> ·
  <a href="#product-tour">Product tour</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#measured-experiments">Measured experiments</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#testing">Testing</a> ·
  <a href="#security-and-scope">Security &amp; scope</a> ·
  <a href="#project-guides">Project guides</a>
</p>

---

> **A local, reproducible AI-security lab—not a production defense product.** TUWAIQ Shield demonstrates how controlled training-label corruption can affect a text classifier, and how recovery compares when labels are restored from a trusted pre-change reference. Experiments run on local synthetic examples or a user-imported SMS corpus. Nothing is sent to a messaging service or remote AI API.

## Highlights

- **Three classifiers:** logistic regression, multinomial naive Bayes, and random forest, all using a TF-IDF text pipeline.
- **Controlled experiments:** configure a deterministic seed and a 10–50% training-spam-label flip rate.
- **Leakage-aware evaluation:** stratified train/test split happens before corruption; all conditions use the same untouched held-out test records.
- **Measure impact:** accuracy, precision, spam recall, F1, false-positive/negative rates, confusion matrices, ROC AUC, average precision, and Brier loss.
- **Compare recovery:** restore changed training labels using the experiment's pre-change trusted reference, retrain, and re-evaluate.
- **Keep local evidence:** save runs to SQLite and export JSON, CSV, execution logs, evidence bundles, and selectable PDF reports.
- **Review report integrity:** archive PDF reports with a SHA-256 digest that can be compared with its stored reference.
- **No frontend build step:** the interface is static HTML, CSS, and JavaScript, served by the local FastAPI application.

## Product tour

The screenshots below are from the project's offline browser smoke test with real backend test responses. They demonstrate the interface; telemetry and displayed runs are examples, not your local system's measurements.

<p align="center">
  <img src="screenshots/dashboard-dark.png" alt="TUWAIQ Shield dashboard in dark theme" width="800">
</p>
<p align="center"><em>Command center · local telemetry · experiment metrics</em></p>

<p align="center">
  <img src="screenshots/report-center.png" alt="PDF report center with selection, preview, and archive controls" width="800">
</p>
<p align="center"><em>Report center · select saved evidence, preview, generate, and verify archived PDFs</em></p>

<details>
<summary><strong>More screenshots: light theme and mobile layout</strong></summary>
<p align="center">
  <img src="screenshots/dashboard-light.png" alt="TUWAIQ Shield dashboard in light theme" width="800">
</p>
<p align="center">
  <img src="screenshots/dashboard-mobile.png" alt="TUWAIQ Shield dashboard on a narrow mobile viewport" width="390">
</p>
</details>

## Architecture

```mermaid
flowchart LR
    U[Researcher] -->|localhost browser| W[Static web UI<br/>HTML · CSS · JavaScript]
    W -->|same-origin API| A[FastAPI application]
    A --> L[Experiment engine]
    L --> D[Deterministic synthetic data<br/>or imported TSV]
    L --> M[TF-IDF + selected classifier]
    M --> E[Metrics, logs, fingerprints]
    E --> S[(Local SQLite history)]
    E --> R[JSON · CSV · ZIP · PDF]
    R --> P[Local report archive<br/>SHA-256 reference digest]
```

### Experiment workflow

```mermaid
flowchart TD
    A[Load synthetic or imported corpus] --> B[Validate labels and normalize exact duplicates]
    B --> C[Stratified 75 / 25 split]
    C --> D[Train clean baseline]
    C --> E[Copy training labels and flip selected spam labels]
    E --> F[Compare changed labels with in-memory pre-change reference]
    F --> G[Restore matching labels and retrain]
    D --> H[Evaluate clean, changed, and restored conditions]
    G --> H
    H --> I[Same untouched held-out records and labels]
    I --> J[Save metrics and export evidence]
```

The reference is generated from the experiment input for this controlled demonstration. It is not an independently authenticated source, a production data-integrity control, or a detector for poisoning already present in the input.

## Technology stack

| Layer | Technologies |
|---|---|
| User interface | HTML, CSS, vanilla JavaScript, inline SVG charts |
| API and local server | Python, FastAPI, Uvicorn, Pydantic |
| ML and metrics | scikit-learn, TF-IDF, NumPy, SciPy |
| Evidence and reports | SQLite, JSON, CSV, Python ReportLab, SHA-256 |
| Tests | pytest, FastAPI TestClient/httpx; optional Playwright smoke test |

## Measured experiments

These are **actual saved outputs from deterministic synthetic runs**, not estimates or claims about real-world performance. Both charted runs use logistic regression, seed 42, and a 50% training spam-label change rate. Each is a single run on deliberately simplified templates; test sets are small and results do not establish production effectiveness.

<p align="center">
  <img src="docs/experiment-results.svg" alt="Actual synthetic experiment metrics showing clean baseline, training-label-flipped, and trusted-reference-restored accuracy and spam recall for toy and messaging simulation datasets" width="900">
</p>

| Saved run | Corpus | Test records | Training spam labels changed | Accuracy: clean → changed → restored | Spam recall: clean → changed → restored | Newly missed baseline-correct spam |
|---|---|---:|---:|---:|---:|---:|
| Logistic regression · seed 42 · 50% | Toy synthetic corpus (80 total) | 20 | 15 / 30 | 100% → 60% → 100% | 100% → 20% → 100% | 8 / 10 (80%) |
| Logistic regression · seed 42 · 50% | Synthetic messaging simulation (840 total) | 210 | 158 / 315 (50.2% actual) | 100% → 70% → 100% | 100% → 40% → 100% | 63 / 105 (60%) |
| Multinomial naive Bayes · seed 42 · 30% | Synthetic messaging simulation (840 total) | 210 | 94 / 315 (29.8% actual) | 100% → 99.5% → 100% | 100% → 99.0% → 100% | 1 / 105 (1.0%) |
| Random forest · seed 42 · 40% | Synthetic messaging simulation (840 total) | 210 | 126 / 315 | 100% → 83.8% → 100% | 100% → 67.6% → 100% | 34 / 105 (32.4%) |

“Newly missed” is counted only among held-out spam that the clean baseline classified correctly. Comparisons across different rows are **not controlled one-variable comparisons** because the selected model and flip rate differ. The exact outputs are kept in the local, Git-ignored `results/` directory; they are not published as raw run artifacts.

## Quick start

### Windows 10/11

1. Install 64-bit Python 3.11 (recommended) or a newer version.
2. Clone the project or extract its ZIP to a writable folder.
3. Double-click **`start.bat`** and keep the terminal window open.
4. Open **<http://127.0.0.1:8000>** in a browser. Stop the server with Ctrl+C.

The first launch installs dependencies from PyPI and needs internet access. Node.js, GPU, Docker, credentials, and paid services are not required.

### Manual setup

The requested repository target is `github.com/AbdullahMushtaq67/TUWAIQ-Shield`. Once it is publicly accessible, clone it with:

```sh
git clone https://github.com/AbdullahMushtaq67/TUWAIQ-Shield.git
cd TUWAIQ-Shield
```

Or download and extract the GitHub ZIP.

**Windows PowerShell**, from the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn tuwaiq.api:app --host 127.0.0.1 --port 8000
```

**Linux/macOS:**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn tuwaiq.api:app --host 127.0.0.1 --port 8000
```

Or start with `sh start.sh`.

### Run a reproducible experiment from the CLI

```powershell
.\.venv\Scripts\python.exe -m tuwaiq.cli --dataset toy --model logistic --rate 50 --seed 42 --output results/toy-logistic-50.json
```

The CLI saves the run to local history and writes a JSON copy to the requested output path. `--dataset` supports `toy`, `simulated`, and `uci`; `--model` supports `logistic`, `bayes`, and `forest`; `--rate` accepts 10, 20, 30, 40, or 50.

### Add the public SMS corpus (optional)

The built-in toy and messaging-simulation corpora are synthetic. To use the public [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection):

1. Download the corpus and extract `SMSSpamCollection`.
2. In the app, import the TSV from **Dataset Intelligence** (maximum 5 MiB), or place it at `data/SMSSpamCollection`.
3. Confirm that the UCI dataset is available in the experiment selector.

The loader validates tab-separated labels and removes normalized exact duplicates and conflicting duplicate groups; it does not detect semantic duplicates. The provenance of a user-supplied file is not independently authenticated. Keep the UCI citation when using its data; see [`data/README.md`](data/README.md).

## Testing

Install the declared development dependencies and run the complete test suite:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

The tests cover deterministic experiments, all three classifiers, label restoration, input validation, local API behavior, dataset import validation, report generation and archive verification, pagination, and PDF author attribution. An optional offline-browser test is in `tests/browser_check.py`; it requires Playwright and a Chromium executable (`CHROMIUM` can point to its path). It bridges the browser DOM to real backend TestClient responses and is not live localhost browser testing.

The publication-preparation test run uses Python 3.11.9. The saved reference experiment JSON was generated with Python 3.13.5; its metrics are retained as recorded and were not regenerated for this README.

## Security and scope

- **Local-only by design:** the API permits localhost hostnames and rejects foreign browser origins for state-changing requests. The server has no authentication and must not be exposed to a public or shared network.
- **No production claims:** synthetic templates are intentionally simplified. The optional public corpus has not been used for the results shown above.
- **Trusted reference assumption:** restoring labels succeeds only relative to the in-memory pre-change labels in the experiment. This is not a universal poisoning detector or a secure external trust anchor.
- **Evidence integrity limits:** SQLite is ordinary local storage. A SHA-256 digest detects differences from a stored digest; it is not a digital signature or tamper-proof audit chain.
- **Data safety:** avoid private messages and do not commit imported datasets, local databases, generated reports, or private academic submissions. These paths are excluded by `.gitignore`.
- **Independent project:** TUWAIQ Shield is not a Saudi government product or endorsement. Review rights and provenance for branding assets before redistribution.

Report vulnerabilities privately according to [`SECURITY.md`](SECURITY.md). See [`docs/RELEASE_SCOPE.md`](docs/RELEASE_SCOPE.md) for additional verification details and deferred work.

## Project guides

| Guide | Description |
|---|---|
| [`data/README.md`](data/README.md) | Dataset installation, handling, and citation |
| [`docs/ACADEMIC_GUIDE.md`](docs/ACADEMIC_GUIDE.md) | Reproducible academic experiment runbook |
| [`docs/RELEASE_SCOPE.md`](docs/RELEASE_SCOPE.md) | Verified scope, test evidence, and release limitations |
| [`SECURITY.md`](SECURITY.md) | Security boundaries and vulnerability reporting |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Development setup and contribution guidelines |

## Acknowledgements and dataset citation

Almeida, T. & Hidalgo, J. (2011). *SMS Spam Collection* [Dataset]. UCI Machine Learning Repository. [https://doi.org/10.24432/C5CC84](https://doi.org/10.24432/C5CC84). UCI identifies the dataset as CC BY 4.0. Preserve its attribution when using the official corpus. Synthetic message templates are original project examples.

## License

The [MIT License](LICENSE) applies **only to original project source code** in the files and directories listed in that file. It does not cover branding/logo assets, documentation, screenshots, datasets, experiment outputs, or third-party materials. The UCI dataset and any other third-party materials remain subject to their own terms.

---

<div align="center">
  <strong>Built by Abdullah Muhammad Mushtaq</strong><br>
  <sub>Local-first AI security education · Authorized, controlled experiments</sub>
</div>
