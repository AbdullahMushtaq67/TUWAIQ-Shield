# Release scope and quality assurance
Built by Abdullah Muhammad Mushtaq. Preserve this attribution when copying or adapting project materials.

The saved reference experiment JSON was generated with Python 3.13.5, scikit-learn 1.8.0, FastAPI 0.128.2, Uvicorn 0.48.0, and ReportLab 4.4.9. The publication-preparation test suite was run separately with Python 3.11.9. The Windows startup scripts prefer Python 3.11, but a fresh Windows installation has not been verified. Dependencies installed from requirements require internet on first setup.

Included functional modules: command center, dark/light, dataset inventory and validated TSV import, three classifiers, controlled experiment, advanced metrics, defensive recovery, history filter, evidence archive, detailed PDF, risk findings, academic workflow, local telemetry. All modules are connected to local data. General governance mappings are advisory. No external AI service is required. The previous 218-feature proposal is a roadmap, not a release checklist. See README limitations for deferred features.

The 40-record test checks report selection and pagination using copies of one measured run as fixtures. It is not evidence of forty independent security experiments. The reference experiments in results are independently executed synthetic runs. Browser checks use actual backend responses via an offline bridge; actual live localhost browser navigation on Windows is unverified. Report PDF bytes were downloaded in the browser smoke test. UCI host could not be resolved; imported-data validation tested with synthetic fixtures only.

Public-repository preparation: all 17 automated tests passed on Python 3.11.9. The README performance visualization is derived from the saved synthetic JSON measurements. Local results, SQLite history, generated reports, the raw SMS corpus, and the sample PDF are excluded by `.gitignore` and were left intact on disk. Existing screenshots were reviewed for publication; they show synthetic example runs and offline-browser UI captures.

The supplied crest includes a Saudi-inspired emblem; the app is independent and not endorsed by any government organization. Verify any public use of official-looking symbols before publishing.
