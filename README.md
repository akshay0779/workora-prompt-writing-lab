# Workora Generative AI Internship — Task 1: Prompt Writing Lab

This project completes **Task 1: Prompt Writing Lab** by evaluating three progressive prompt designs across a fixed 20-message customer support benchmark (10 standard cases + 10 edge cases).

## Project Structure
- `Prompt_Writing_Lab_Report.md` — Full lab report (methodology, prompt iterations, metrics, error analysis, and conclusions).
- `dataset/customer_messages.csv` — 20 mock customer support messages with ground-truth categories, priorities, and edge-case tags.
- `prompts/`
  - `v1_baseline.txt` — Zero-shot baseline prompt.
  - `v2_structured_rules.txt` — Role + closed taxonomy + priority rules + JSON schema.
  - `v3_few_shot.txt` — Calibrated decision boundaries + 4 few-shot examples.
- `evaluations/prompt_comparison.csv` — Side-by-side documented outputs and error notes for V1, V2, and V3 across all 20 messages.
- `scripts/score_evaluations.py` — Python verification script that parses outputs, validates JSON schema and allowed labels, and prints exact scores.

## Verify Scores Locally
```bash
python scripts/score_evaluations.py
```

## How to Submit on Workora
1. **Option A — GitHub:** Push this folder to a public GitHub repository and paste the repository URL into the Workora submission portal.
2. **Option B — Google Docs / Sheets:**
   - Copy `Prompt_Writing_Lab_Report.md` into a Google Doc (or import `evaluations/prompt_comparison.csv` into Google Sheets).
   - Set **General access** to **Anyone with the link** (Viewer) and paste the link into Workora.
