"""Scores saved answers again after a change to tasks.py, without asking a model: python3 rescore.py results-*.jsonl"""
import json, re, sys
import tasks
from run import picks

for path in sys.argv[1:]:
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    changed = 0
    skipped = 0
    for row in rows:
        if row["answer"] == "[redacted in public copy; scored on original text]":
            skipped += 1
            continue
        name, new = None, None
        if row["rule"] == "short":
            name, new = "fact", bool(re.search(tasks.SHORT[row["task"]][1], row["answer"], re.I | re.S))
        if row["rule"] == "options":
            name, new = "picked", picks(row["answer"], tasks.OPTIONS[row["task"]][1])
        if name and row[name] != new:
            changed += 1
            print(row["model"], row["rule"], row["task"], row["arm"], row[name], "->", new)
            row[name] = new
    if changed:
        with open(path, "w", encoding="utf-8") as file:
            file.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    print(path, len(rows), "rows,", skipped, "redacted (saved flags retained),", changed, "changed")
