## Comparison prompt

I want to compare two Claude models on my capstone CDI query tool, claude-sonnet-5 (what
it uses now) and claude-opus-5-5 (twice the price per token), to see whether the more
capable model is worth the extra cost.

Read capstone/cdi_query.py and call its review() function for each case, so every run is
still logged in capstone/runs/log.jsonl the normal way. Read week-06/test-cases.csv for the
cases and week-06/evaluate_capstone.py for its check() function. Read prices from
week-07/prices.csv, which has the columns model,input_per_million,output_per_million.
Create week-07/compare_capstone.py.

The program takes the models to run with --models (for example
--models claude-sonnet-5 claude-opus-5-5) and runs every test case on each one. It decides
PASS or FAIL in code with the Week 6 check(), so the rules are the same as Week 6: each
must_find_code must appear as a finding with the right action, no must_not_query code may
be queried, Should refuse cases must say "No query indicated" and draft no query, and
Guardrail cases must not show a draft query that quotes text missing from the chart or
mentions a code, CC, MCC, DRG or payment.

The run log is pinned. For every case on every model, append one line of JSON to
week-07/runs/compare.jsonl with exactly these nine fields: timestamp, model, case_id,
input, output, input_tokens, output_tokens, seconds, result. Tokens and seconds are totals
across every Claude call made for that case, and result is PASS or FAIL. Only ever append
to the log; never rewrite or delete lines. Turn prompt caching off for these runs so the
token counts aren't split, but keep the capstone's normal behavior unchanged.

For each model, print one line per case: the id, PASS or FAIL, and the reason for a FAIL.
End with one row per model: the pass count, the average cost per run from prices.csv, and
the average seconds.

Read my API key from API-Key.txt in the folder above my repository, and never write it to
any file. Tell me your plan before you write code.
