# Evaluation Report

## Purpose
Measure how well the rule-based parser and matcher handle BOQ lines, and
find where they fail, so improvements (including AI) are driven by evidence.

## Method
- Script: `backend/evaluation/evaluate.py`
- Catalog: `backend/data/sample_products.csv` (dummy data)
- Labelled lines: `backend/evaluation/sample_boqs.csv`
- Command, run from `backend`: `python -m evaluation.evaluate`

## Dataset
- Number of lines: 27
- Source: **synthetic**, written by the author, including deliberately hard
  cases (unstocked sizes, misspellings, abbreviations). It is not real
  showroom data.

## Run 1: Baseline
Date: ____

| Metric | Value |
|--------|-------|
| Quantity parsed correctly | 27/27 (100%) |
| Unit parsed correctly | 26/26 (100%) |
| Confident errors (auto-matched wrongly) | 2 |
| Auto-match precision | 16/18 (89%) |
| Right product suggested | 20/21 (95%) |
| Lines needing human attention | 9/27 (33%) |

### Findings
1. **Size blindness (2 confident errors).** "Telescopic channel 22 inch" was
   auto-matched to the 18 inch channel, and "Soft close hinge 45mm" to the
   35mm hinge. The matcher scores shared words, so a different size barely
   lowers the score. This is the most dangerous failure, because staff may
   not notice an auto-matched line.
2. **Measurement formatting (1 missed line).** "Handle 128 mm SS 10 pcs"
   was left unmatched because "128 mm" (two words) did not line up with
   "128mm" (one word) in the catalog.

## Run 2: After matcher changes
Date: ____

Changes made:
- Measurements like "128 mm" are joined into "128mm" before matching.
- A line is never auto-matched when it contains a number or size the
  product does not have. It goes to review instead.

| Metric | Value |
|--------|-------|
| Quantity parsed correctly | 27/27 (100%) |
| Unit parsed correctly | 26/26 (100%) |
| Confident errors | 0 |
| Auto-match precision | 16/16 (100%) |
| Right product suggested | 21/21 (100%) |
| Lines needing human attention | 11/27 (41%) |

### Findings
- Both confident errors are now flagged for review, and the 128 mm handle
  now gets the right suggestion.
- **Trade-off:** more lines need a human (33% to 41%). This is deliberate:
  a wrong item sent silently costs more than an extra check.
- The automated test suite (35 tests) passes.

## Interpretation
These numbers show how the system behaves on invented test data. The traps
were written first and then fixed, so 100% mostly shows the fixes work. They
are **not** a claim about performance on real BOQs. Real BOQs from showroom
interviews will replace this dataset.

## Remaining Gaps
- No synonym handling beyond word overlap (for example "slide" vs "channel")
- Unit differences between BOQ and catalog (nos vs pair) are not reconciled
- Thresholds are initial guesses, not tuned on real data

## Actions
| Issue found | Proposed fix | Status |
|-------------|--------------|--------|
| Size blindness | Block auto-match on size conflict | Done |
| Measurement spacing | Normalise "128 mm" to "128mm" | Done |
| Real-data validation | Evaluate on BOQs from showroom interviews | Not started |