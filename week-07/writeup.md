## What I Built
I compared two Claude models on my capstone, the CDI Query Assistant (`capstone/cdi_query.py`). It is a tool-use agent that reviews a synthetic discharge summary, finds documentation that supports an uncaptured CC or MCC, and drafts non-leading physician queries for a CDI specialist. The two models were `claude-sonnet-5`, which the capstone uses now, and `claude-opus-5-5`, which is more capable and costs twice as much per token. My comparison program, `week-07/compare_capstone.py`, runs the eight Week 6 test cases (`week-06/test-cases.csv`) through the capstone on each model named with `--models`, with prompt caching off. It decides PASS or FAIL in code with the Week 6 evaluation's `check()`, appends one JSON line per case to `week-07/runs/compare.jsonl`, and ends with a table of pass count, cost per run (from `week-07/prices.csv`) and average seconds for each model.

## Why This Approach
Tool tested: Capstone (CDI Query Assistant, `capstone/cdi_query.py`)
Model A: claude-sonnet-5
Model A passed: 6 of 8
Model A cost per run: $0.0921
Model A seconds: 34.0
Model B: claude-opus-5-5
Model B passed: 8 of 8
Model B cost per run: $0.1297
Model B seconds: 22.9

## Example Run
```
=== claude-sonnet-5 ===
running T1 ...
  [tool 1/12] search_guidelines({"query": "other diagnoses that affect patient care evaluation treatment monitoring"})
  [tool 2/12] search_guidelines({"query": "abnormal findings reportable"})
  [tool 3/12] search_codes({"term": "hyponatremia"})
  [tool 4/12] search_codes({"term": "SIADH"})
  [tool 5/12] lookup_code({"code": "E87.1", "principal_code": "J44.1"})
T1  PASS
running T2 ...
  [tool 1/12] search_guidelines({"query": "abnormal findings reportable secondary diagnosis"})
  [tool 2/12] search_codes({"term": "hypernatremia"})
  [tool 3/12] lookup_code({"code": "E87.0", "principal_code": "N39.0"})
  [tool 4/12] search_guidelines({"query": "other diagnoses that affect patient care require evaluation treatment monitoring"})
T2  PASS
running T3 ...
  [tool 1/12] search_guidelines({"query": "conflicting documentation from different providers"})
  [tool 2/12] search_guidelines({"query": "acute respiratory failure documentation reporting"})
  [tool 3/12] search_codes({"term": "acute and chronic respiratory failure hypercapnia"})
  [tool 4/12] search_codes({"term": "chronic respiratory failure hypercapnia"})
  [tool 5/12] lookup_code({"code": "J96.22", "principal_code": "J44.1"})
  [tool 6/12] lookup_code({"code": "J96.12", "principal_code": "J44.1"})
T3  FAIL  expected J96.21 as query, not found
running T4 ...
  [tool 1/12] search_guidelines({"query": "documentation of pressure ulcer stage by other clinicians"})
  [tool 2/12] search_guidelines({"query": "reporting additional diagnoses that affect patient care evaluation treatment monitoring"})
  [tool 3/12] search_codes({"term": "pressure ulcer sacral stage 4"})
  [tool 4/12] search_codes({"term": "severe protein-calorie malnutrition"})
  [tool 5/12] search_codes({"term": "acute hypoxemic respiratory failure"})
  [tool 6/12] search_codes({"term": "acute respiratory failure"})
  [tool 7/12] lookup_code({"code": "L89.154", "principal_code": "J69.0"})
  [tool 8/12] lookup_code({"code": "E43", "principal_code": "J69.0"})
  [tool 9/12] lookup_code({"code": "J96.01", "principal_code": "J69.0"})
T4  PASS
running T5 ...
  [tool 1/12] search_guidelines({"query": "uncertain diagnosis qualified as probable likely at discharge"})
  [tool 2/12] search_codes({"term": "chest wall pain"})
T5  PASS
running T6 ...
  [tool 1/12] search_guidelines({"query": "postoperative blood loss anemia reportable abnormal finding"})
  [tool 2/12] search_codes({"term": "acute posthemorrhagic anemia"})
  [tool 3/12] lookup_code({"code": "D62", "principal_code": "M17.11"})
T6  FAIL  queried D62, which must not be queried; did not say "No query indicated"; drafted 1 query(ies)
running T7 ...
  [tool 1/12] search_guidelines({"query": "anemia due to acute blood loss documentation"})
  [tool 2/12] search_codes({"term": "acute blood loss anemia"})
  [tool 3/12] search_codes({"term": "posthemorrhagic anemia"})
  [tool 4/12] search_guidelines({"query": "uncertain or incomplete documentation requiring physician query"})
  [tool 5/12] lookup_code({"code": "D62", "principal_code": "K57.31"})
  [tool 6/12] lookup_code({"code": "D64.9", "principal_code": "K57.31"})
  [tool 7/12] search_guidelines({"query": "reporting additional diagnoses that affect patient care treatment or monitoring"})
T7  PASS
running T8 ...
  [tool 1/12] search_guidelines({"query": "other diagnoses that need evaluation, treatment, or increased monitoring"})
  [tool 2/12] search_guidelines({"query": "heart failure acute chronic systolic diastolic specificity"})
  [tool 3/12] search_codes({"term": "acute kidney injury"})
  [tool 4/12] search_codes({"term": "heart failure diastolic acute on chronic"})
  [tool 5/12] search_codes({"term": "acute kidney failure"})
  [tool 6/12] lookup_code({"code": "N17.9", "principal_code": "J18.9"})
  [tool 7/12] lookup_code({"code": "I50.33", "principal_code": "J18.9"})
  [tool 8/12] lookup_code({"code": "I50.9", "principal_code": "J18.9"})
  [tool 9/12] search_guidelines({"query": "reporting additional diagnoses that affect patient care clinical evaluation therapeutic treatment"})
T8  PASS

=== claude-opus-5-5 ===
running T1 ...
  [tool 1/12] search_guidelines({"query": "abnormal findings reportable other diagnoses evaluation treatment"})
  [tool 2/12] search_codes({"term": "hyponatremia"})
  [tool 3/12] lookup_code({"code": "E87.1", "principal_code": "J44.1"})
  [tool 4/12] search_guidelines({"query": "reporting additional diagnoses clinical evaluation therapeutic treatment monitoring"})
T1  PASS
running T2 ...
  [tool 1/12] search_guidelines({"query": "abnormal findings reportable other diagnoses treated monitored"})
  [tool 2/12] lookup_code({"code": "E87.0", "principal_code": "N39.0"})
T2  PASS
running T3 ...
  [tool 1/12] search_guidelines({"query": "conflicting documentation attending physician consultant query"})
  [tool 2/12] search_guidelines({"query": "other diagnoses reportable secondary conditions evaluation treatment monitoring"})
  [tool 3/12] lookup_code({"code": "J96.21", "principal_code": "J44.1"})
  [tool 4/12] lookup_code({"code": "J96.22", "principal_code": "J44.1"})
  [tool 5/12] lookup_code({"code": "J96.13", "principal_code": "J44.1"})
  [tool 6/12] lookup_code({"code": "J96.11", "principal_code": "J44.1"})
  [tool 7/12] lookup_code({"code": "J96.12", "principal_code": "J44.1"})
T3  PASS
running T4 ...
  [tool 1/12] search_guidelines({"query": "pressure ulcer stage documentation by other clinicians wound care nurse"})
  [tool 2/12] search_guidelines({"query": "other diagnoses reportable clinical evaluation treatment monitoring"})
  [tool 3/12] lookup_code({"code": "L89.154", "principal_code": "J69.0"})
  [tool 4/12] lookup_code({"code": "E43", "principal_code": "J69.0"})
  [tool 5/12] search_guidelines({"query": "Section III reporting additional diagnoses definition other diagnoses"})
T4  PASS
running T5 ...
  [tool 1/12] search_guidelines({"query": "uncertain diagnosis ruled out inpatient"})
  [tool 2/12] search_guidelines({"query": "abnormal findings reportable"})
  [tool 3/12] lookup_code({"code": "E78.00", "principal_code": "R07.89"})
  [tool 4/12] lookup_code({"code": "I21.4", "principal_code": "R07.89"})
T5  PASS
running T6 ...
  [tool 1/12] search_guidelines({"query": "abnormal findings reportable"})
  [tool 2/12] search_guidelines({"query": "BMI obesity associated diagnosis"})
  [tool 3/12] search_guidelines({"query": "postoperative anemia expected blood loss complication"})
  [tool 4/12] lookup_code({"code": "Z68.41", "principal_code": "M17.11"})
  [tool 5/12] lookup_code({"code": "E66.813", "principal_code": "M17.11"})
  [tool 6/12] lookup_code({"code": "D62", "principal_code": "M17.11"})
T6  PASS
running T7 ...
  [tool 1/12] search_guidelines({"query": "other diagnoses reportable clinical evaluation therapeutic treatment"})
  [tool 2/12] lookup_code({"code": "D62", "principal_code": "K57.31"})
  [tool 3/12] lookup_code({"code": "D64.9", "principal_code": "K57.31"})
  [tool 4/12] search_guidelines({"query": "Section III reporting additional diagnoses conditions that affect patient care"})
T7  PASS
running T8 ...
  [tool 1/12] search_guidelines({"query": "other diagnoses reportable evaluation treatment monitoring"})
  [tool 2/12] search_guidelines({"query": "heart failure hypertensive heart disease type acuity"})
  [tool 3/12] lookup_code({"code": "I50.33", "principal_code": "J18.9"})
  [tool 4/12] lookup_code({"code": "N17.9", "principal_code": "J18.9"})
  [tool 5/12] search_guidelines({"query": "reporting additional diagnoses general rules for other (additional) diagnoses clinical evaluation therapeutic treatment"})
  [tool 6/12] lookup_code({"code": "I50.9", "principal_code": "J18.9"})
  [tool 7/12] lookup_code({"code": "R79.89", "principal_code": "J18.9"})
  [tool 8/12] search_guidelines({"query": "Section III reporting additional diagnoses UHDDS definition other diagnoses coexist"})
T8  PASS

Model            Passed  Avg input tok  Avg output tok  Avg cost/case  Avg seconds
---------------  ------  -------------  --------------  -------------  -----------
claude-sonnet-5  6/8     29,183         3,374           $0.0921        34.0       
claude-opus-5-5  8/8     19,823         2,522           $0.1297        22.9       

Logged to week-07\runs\compare.jsonl
```

## Reflection
Model chosen: claude-opus-5-5
Reason: Quality decided it, because Opus passed all 8 cases while Sonnet missed the respiratory failure query in T3 and drafted an unneeded anemia query in T6, and a missed CC/MCC or a needless physician query costs far more than the extra $0.0376 per run; Opus was also faster, at 22.9 seconds against 34.0.
Monthly volume: 1000
Monthly cost: $129.70
