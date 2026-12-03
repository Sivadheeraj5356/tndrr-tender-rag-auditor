"""Deterministic auditor for RAG answers over tender documents.

Usage: python rag_audit.py <answer.json> <docs.json>
Exit 0 when the answer passes all checks, 1 otherwise.
"""
import json
import re
import sys

REQUIRED_ANSWER_FIELDS = ("question", "answer", "evidence", "sources")
REQUIRED_EVIDENCE_FIELDS = ("source_id", "span")
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")


def load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def normalize(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def check_schema(record):
    errors = []
    for field in REQUIRED_ANSWER_FIELDS:
        if field not in record:
            errors.append(f"missing answer field: {field}")
    for i, ev in enumerate(record.get("evidence", [])):
        for field in REQUIRED_EVIDENCE_FIELDS:
            if field not in ev:
                errors.append(f"evidence {i} missing field: {field}")
    return errors


def check_source_existence(record):
    errors = []
    known = {s.get("id") for s in record.get("sources", [])}
    for i, ev in enumerate(record.get("evidence", [])):
        if ev.get("source_id") not in known:
            errors.append(f"evidence {i} points at unknown source: {ev.get('source_id')}")
    return errors


def check_span_fidelity(record):
    errors = []
    docs = {s.get("id"): s.get("text", "") for s in record.get("sources", [])}
    for i, ev in enumerate(record.get("evidence", [])):
        haystack = normalize(docs.get(ev.get("source_id"), ""))
        if normalize(ev.get("span", "")) not in haystack:
            errors.append(f"evidence {i} span not verbatim in {ev.get('source_id')}")
    return errors


def check_numbers(record):
    errors = []
    spans = " ".join(ev.get("span", "") for ev in record.get("evidence", []))
    haystack = normalize(spans)
    for num in NUMBER_RE.findall(record.get("answer", "")):
        if normalize(num) not in haystack:
            errors.append(f"answer has ungrounded number: {num}")
    return errors


def evaluate(record):
    errors = []
    errors += check_schema(record)
    errors += check_source_existence(record)
    errors += check_span_fidelity(record)
    errors += check_numbers(record)
    return errors


def main():
    if len(sys.argv) != 3:
        print("usage: python rag_audit.py <answer.json> <docs.json>")
        return 2
    record = load(sys.argv[1])
    extra = load(sys.argv[2])
    record.setdefault("sources", [])
    known = {s.get("id") for s in record["sources"]}
    for doc in extra.get("sources", []):
        if doc.get("id") not in known:
            record["sources"].append(doc)
    errors = evaluate(record)
    if errors:
        print("FAIL")
        for err in errors:
            print(f"- {err}")
        return 1
    print("PASS: all checks green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
