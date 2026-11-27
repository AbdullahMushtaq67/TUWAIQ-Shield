# Information Security — evidence runbook
Built by Abdullah Muhammad Mushtaq. Preserve this attribution when copying or adapting project materials.

Assignment 1 was theoretical; the remaining submissions must be separate. Do not submit this document as an assignment answer.

## Assignment 2 (20 marks)
Q1: Select data poisoning (label flipping) from Assignment 1. Explain controlled training-only label corruption. `tuwaiq/lab.py` is annotated, `tuwaiq/cli.py` is the executable entry. Run toy / logistic / seed 42 / 50%. Q2: document Python/scikit-learn environment, setup, held-out split, training, simulation, evaluation and evidence. Capture Experiment lab, Impact analysis and Evidence exports screens. Export logs/JSON and one-run PDF. Record actual run ID. The 50% refers to training spam labels, not all records.

## Assignment 3 (20 marks)
Open the exact Assignment 2 run in history. Compare clean and affected accuracy, recall, F1, confusion matrices, confidence and new spam misses. A percentage-point difference is not a relative percent change. Q2: discuss one page on consequences in production, e.g. missed spam, increased review cost, possible exposure to fraudulent links, privacy risk, and the limits of the experiment. Do not claim actual financial loss.

## Assignment 4 (20 marks)
Use local messaging classification workflow with an imported official public corpus if possible. Download from UCI, keep attribution and import. Run same model/seed/rate; use the optional fictional message preview. Diagram the target: local message input -> TF-IDF -> trained classifier -> label/probability. Training-data integrity is the attack surface, not a network service. Compare the realistic local corpus with the toy results. If UCI is unavailable, use the simulated messaging service and explicitly describe it as synthetic. Ask teacher whether fallback satisfies the realistic target requirement.

## CCP
Use the exact Assignment 4 run: trusted-label restoration, retraining, same untouched holdout. Compare affected and defended metrics; verify altered/restored counts and hash metadata. Discuss reference compromise, incorrect original labels, insider risk, unseen attack types and distribution shift. Recommend independent reference protection, restricted data writes and human review. No claim of universal prevention.

## Viva / demonstration
1. Show real run ID and dataset type.
2. Explain why train/test split precedes label corruption.
3. Explain classification metrics and why recall matters for missed spam.
4. Demonstrate recovery and trust assumptions.
5. Generate a latest-run report, then a multi-run report; inspect archive verification.
6. Show a fictional message preview. Do not upload personal messages.
