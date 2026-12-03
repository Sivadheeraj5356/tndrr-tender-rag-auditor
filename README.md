# tndrr-tender-rag-auditor

A deterministic auditor for retrieval-augmented answers over tender documents.
It checks that an answer produced from a set of tender source documents stays
inside what those documents actually say before the answer is shown to a user.

Built by Siva Dheeraj as a public engineering sample. Not affiliated with or
endorsed by Tndrr. All fixtures are synthetic and written for this repo.

## What it checks

1. **Schema** — the answer record carries `question`, `answer`, `evidence`,
   and `sources`; every evidence item has `source_id` and `span`.
2. **Span fidelity** — every evidence span appears verbatim in the source
   document it points to (no paraphrased "evidence").
3. **Source existence** — every evidence item points at a source id that
   exists in the document set.
4. **Number grounding** — every number in the answer appears in at least one
   evidence span (catches invented tender values and dates).

An answer passes only when all four checks pass.

## Run

```
python rag_audit.py fixtures/answer_pass.json fixtures/docs.json
python rag_audit.py fixtures/answer_fail.json fixtures/docs.json
python tests.py
```

`tests.py` runs 12 checks across the passing and failing fixtures and prints
PASS/FAIL per check.
