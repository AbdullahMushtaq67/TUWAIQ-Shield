# Contributing

**Built by Abdullah Muhammad Mushtaq**

Thanks for helping improve TUWAIQ Shield. Contributions should keep the project local-first, reproducible, educational, and clear about experimental limitations.

## Before opening an issue

- Search existing issues for duplicates.
- Use synthetic data when describing bugs.
- Include your Python version, operating system, steps to reproduce, and relevant error output.
- Never include private SMS messages, personal information, credentials, local database files, internal reports, or coursework submissions.
- For security concerns, follow [SECURITY.md](SECURITY.md) instead of posting sensitive details publicly.

## Development setup

Use Python 3.11 or newer. From the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

On Linux/macOS, create the environment with `python3 -m venv .venv` and use `.venv/bin/python` in place of the Windows executable.

## Change guidelines

- Keep changes focused and preserve the offline/local-only design.
- Do not add live-target scanning, external message sending, or collection of raw user data.
- Keep synthetic examples clearly identified as synthetic.
- Make experimental claims traceable to saved measurements; document dataset, model, seed, split, and relevant limitations.
- Add or update tests for behavior changes and update related documentation.
- Do not add dependencies unless needed; explain additions in the change description.
- Preserve the authorship attribution and third-party dataset citations.

## Pull requests

1. Describe the problem and the intended change.
2. Summarize tests run and any limitations.
3. Link related issues, if applicable.
4. Review the complete diff and confirm no secrets, raw datasets, local databases, generated internal reports, or private academic files are included.

## License

The [MIT License](LICENSE) applies only to the original source code paths listed in `LICENSE`. It excludes branding, documentation, screenshots, datasets, generated experiment outputs, and third-party material. Do not assume those excluded assets are licensed for reuse.
