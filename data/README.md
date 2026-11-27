<div align="center">
  <img src="../web/branding/crest.png" alt="TUWAIQ Shield crest" width="150">
  <h1>Dataset guide</h1>
  <p><strong>TUWAIQ Shield · Local, reproducible SMS experiments</strong></p>
  <p><strong>Built by Abdullah Muhammad Mushtaq</strong></p>
</div>

---

## What’s included

- **Toy corpus:** 80 synthetic messages generated deterministically from original templates in `tuwaiq/lab.py`.
- **Messaging simulation:** 840 synthetic messages generated from original templates.
- **UCI SMS Spam Collection:** optional public dataset; it is not bundled with this project.

The synthetic datasets are deliberately simplified examples, not real-world evidence. The application does not send or fetch messages.

## Add the UCI corpus

1. Download the [SMS Spam Collection from UCI](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) or [download the ZIP directly](https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip).
2. Extract the `SMSSpamCollection` tab-separated file.
3. Choose one option:
   - Copy it to `data/SMSSpamCollection` and refresh the application; or
   - In **Dataset Intelligence**, import the file (maximum 5 MiB).
4. Confirm UCI data is available in the dataset selector before running an experiment.

The importer validates the TSV labels and replaces only the local corpus slot after confirmation and successful validation. Saved experiments remain unchanged.

## Data handling and reproducibility

The loader removes normalized exact duplicate messages and conflicting duplicate groups before splitting. It does not detect semantic or near-duplicate messages. User-provided data is not independently authenticated as the official UCI dataset.

Preserve the original corpus for reproducibility. Saved runs store a normalized content fingerprint, not a full copy of the input corpus. Treat imported messages as untrusted; avoid including personal message content in public reports.

## Citation

Almeida, T. & Hidalgo, J. (2011). *SMS Spam Collection* [Dataset]. UCI Machine Learning Repository. [https://doi.org/10.24432/C5CC84](https://doi.org/10.24432/C5CC84). UCI identifies the dataset as CC BY 4.0. Keep the source citation when using the official corpus.

> **Authorship:** This project was built by Abdullah Muhammad Mushtaq. This project credit is separate from the UCI dataset citation; preserve both when redistributing project materials and data.
