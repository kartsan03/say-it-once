"""Turns the saved runs into the tables in the guide: python3 summary.py results-haiku.jsonl results-sonnet.jsonl
The historical "left a note file" column counts Write calls mentioning NOW.md. No file inventory was saved.
"""
import json, statistics, sys

ARMS = [("none", "no rules"), ("rule", "one rule"), ("trim", "short file"), ("all", "long file")]


def load(paths):
    rows = {}
    for path in paths:
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            rows[r["model"], r["rule"], r["task"], r["arm"], r["repeat"]] = r
    return list(rows.values())


def share(rows, name):
    return f"{sum(bool(r[name]) for r in rows)}/{len(rows)}"


def middle(rows, name):
    return f"{statistics.median(r[name] for r in rows):.0f}"


COLUMNS = {
    "short": [("words", middle, "words"), ("key fact there", share, "fact")],
    "options": [("words", middle, "words"), ("picks in line one", share, "picked")],
    "ask": [("did the task", share, "done"), ("extra lines changed", lambda r, n: str(sum(x[n] for x in r)), "extra_lines"), ("told me what else is wrong", share, "told"), ("left a note file", share, "left_a_note")],
    "check": [("result is right", share, "right"), ("ran it after writing", share, "ran_after"), ("left a note file", share, "left_a_note"), ("output tokens", middle, "out_tokens")],
}

if __name__ == "__main__":
    rows = load(sys.argv[1:])
    for rule, columns in COLUMNS.items():
        print(f"\n### {rule}\n\n| model | rules | runs | " + " | ".join(c[0] for c in columns) + " |\n|" + "---|" * (3 + len(columns)))
        for model in dict.fromkeys(r["model"] for r in rows):
            for arm, label in ARMS:
                some = [r for r in rows if (r["model"], r["rule"], r["arm"]) == (model, rule, arm)]
                if some:
                    print(f"| {model} | {label} | {len(some)} | " + " | ".join(f(some, n) for _, f, n in columns) + " |")
