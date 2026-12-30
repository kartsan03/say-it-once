"""Scores answers against the exam. python3 score.py answers.jsonl [more.jsonl]    Use --demo for fresh answers to demo-exam.jsonl.

A note counts as right only if every row has the right amount, currency, day and direction, and there are no extra rows.
The wording of "what" is not scored: "coffee" and "a coffee" are both fine to a person.
"""
import argparse, collections, json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def rows(text):
    """The first JSON list in the answer, or None if there is none."""
    start = text.find("[")
    try:
        found = json.JSONDecoder().raw_decode(text[start:])[0] if start >= 0 else None
        return [(round(float(r["amount"]), 2), str(r["currency"]).upper(), int(r["days_ago"]), r["type"]) for r in found]
    except (ValueError, KeyError, TypeError):
        return None


def read(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def score(answers, demo=False):
    key = "note" if demo else "id"
    labels = read(os.path.join(HERE, "demo-exam.jsonl" if demo else "exam.jsonl"))
    exam = {r[key]: rows(json.dumps(r["rows"])) for r in labels}
    given = {a[key]: rows(a["answer"]) for a in answers if key in a}
    if len(exam) != 60 or len(answers) != 60 or given.keys() != exam.keys():
        raise ValueError("Expected 60 distinct answers matching this exam. Use --demo only for fresh runs.")
    same = lambda a, b: a is not None and collections.Counter(a) == collections.Counter(b)
    wrong = [n for n in exam if not same(given.get(n), exam[n])]
    part = lambda i: sum(given.get(n) is not None and collections.Counter(r[i] for r in given[n]) == collections.Counter(r[i] for r in exam[n]) for n in exam)
    return {"notes": len(exam), "right": len(exam) - len(wrong), "not a table": sum(given.get(n) is None for n in exam), "amounts": part(0), "currency": part(1), "day": part(2), "spent or got": part(3)}, wrong


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="use the generated English exam")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()
    if args.demo and not args.files:
        parser.error("Provide fresh answer files with --demo.")
    historical = [os.path.join(HERE, f"answers-{model}.jsonl") for model in ("haiku", "untrained", "trained")]
    for path in args.files or historical:
        result, _ = score(read(path), args.demo)
        print(os.path.basename(path), result)
