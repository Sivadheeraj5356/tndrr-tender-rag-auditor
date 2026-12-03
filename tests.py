"""12 checks for the tender RAG auditor. Run: python tests.py"""
import json
import subprocess
import sys

import rag_audit


def load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def merged(answer_path):
    record = load(answer_path)
    extra = load("fixtures/docs.json")
    record["sources"] = extra["sources"]
    return record


PASS_REC = merged("fixtures/answer_pass.json")
FAIL_REC = merged("fixtures/answer_fail.json")

results = []


def check(name, ok):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name)


# Schema checks
check("schema accepts complete passing record", rag_audit.check_schema(PASS_REC) == [])
check("schema flags missing answer", "missing answer field: answer" in rag_audit.check_schema({"question": "q", "evidence": [], "sources": []}))
check("schema flags evidence without span", any("span" in e for e in rag_audit.check_schema({"question": "q", "answer": "a", "evidence": [{"source_id": "doc-1"}], "sources": []})))

# Source existence
check("sources accept known ids", rag_audit.check_source_existence(PASS_REC) == [])
check("sources flag unknown doc-3", any("doc-3" in e for e in rag_audit.check_source_existence(FAIL_REC)))

# Span fidelity
check("spans verbatim in passing record", rag_audit.check_span_fidelity(PASS_REC) == [])
check("spans flag paraphrased evidence", any("not verbatim" in e for e in rag_audit.check_span_fidelity(FAIL_REC)))

# Number grounding
check("numbers grounded in passing record", rag_audit.check_numbers(PASS_REC) == [])
check("numbers flag invented 900", any("900" in e for e in rag_audit.check_numbers(FAIL_REC)))
check("numbers flag invented 28", any("28" in e for e in rag_audit.check_numbers(FAIL_REC)))

# End to end
check("evaluate passes passing record", rag_audit.evaluate(PASS_REC) == [])
end = subprocess.run([sys.executable, "rag_audit.py", "fixtures/answer_fail.json", "fixtures/docs.json"], capture_output=True)
check("cli exits 1 on failing record", end.returncode == 1)

failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
