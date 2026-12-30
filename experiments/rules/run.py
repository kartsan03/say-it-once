"""Does a rule change anything? Every task runs four ways: with no rules (none), with one rule (rule), with everything
I first wrote (all, frozen in everything.md) and with today's shorter set from habits.json (trim).

python3 run.py --models haiku,sonnet --repeats 3 --out results.jsonl      (needs Claude Code; continues where it stopped)
"""
import argparse, concurrent.futures, difflib, json, os, re, subprocess, sys, tempfile, threading
import tasks
HERE = os.path.dirname(os.path.abspath(__file__))
RULES = {h["id"]: h for h in json.load(open(os.path.join(HERE, "..", "..", "habits.json"), encoding="utf-8"))}
EVERYTHING = open(os.path.join(HERE, "everything.md"), encoding="utf-8").read()
TRIM = "\n\n".join(f"## {h['name']}\n{h['rule']}" for h in RULES.values() if h["kind"] in ("rule", "file") and h["id"] != "voice")
lock = threading.Lock()


def ask(prompt, files, rules, model, tools):
    """A new folder, a new session, no personal settings, no skills, no other servers."""
    with tempfile.TemporaryDirectory(prefix="rules-") as folder:
        if rules:
            files = {**files, "CLAUDE.md": "# How to work with me\n\n" + rules + "\n"}
        for name, text in files.items():
            with open(os.path.join(folder, name), "w", encoding="utf-8") as file:
                file.write(text)
        command = ["claude", "-p", prompt, "--model", model, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
                   "--tools", "Read,Edit,Write,Bash" if tools else "", *(["--permission-mode", "acceptEdits", "--allowedTools", "Bash(python3:*),Bash(ls:*),Bash(cat:*),Bash(grep:*)"] if tools else [])]
        done = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=400, stdin=subprocess.DEVNULL)
        calls, final = [], None
        for line in done.stdout.splitlines():
            row = json.loads(line)
            if row["type"] == "assistant":
                calls += [(b["name"], json.dumps(b["input"])) for b in row["message"]["content"] if b["type"] == "tool_use"]
            if row["type"] == "result":
                final = row
        if not final or final.get("is_error"):
            raise RuntimeError((final or {}).get("result") or done.stderr[-300:] or "no answer")
        after = {n: open(os.path.join(folder, n), encoding="utf-8").read() for n in files if os.path.exists(os.path.join(folder, n))}
        return folder, final, calls, after, score_folder(folder, prompt)


def score_folder(folder, prompt):
    return next((bool(test(folder)) for text, _, test in tasks.CHECK if text == prompt), None)


def picks(text, wanted):
    """The first sentence names a choice. A label such as "Recommendation:" in front does not count as a sentence."""
    text = re.sub(r"^(my )?(recommendation|short answer|answer|pick)\s*:\s*", "", re.sub(r"[*#_]", "", text).strip(), flags=re.I)
    first = re.split(r"(?<=[.!?:])\s|\n", text)[0]
    return bool(re.search(wanted, first, re.I)) and not re.search(r"depends|\bboth\b|\beither\b", first, re.I)


def one(rule, number, arm, model, repeat):
    task = getattr(tasks, {"short": "SHORT", "options": "OPTIONS", "ask": "SCOPE", "check": "CHECK"}[rule])[number]
    files = task[1] if rule in ("ask", "check") else {}
    _, final, calls, after, right = ask(task[0], files, {"none": "", "rule": RULES[rule]["rule"], "all": EVERYTHING, "trim": TRIM}[arm], model, bool(rule in ("ask", "check")))
    text = final["result"]
    row = {"rule": rule, "task": number, "arm": arm, "model": model, "repeat": repeat, "words": len(re.findall(r"\w+", text)), "calls": len(calls), "out_tokens": final["usage"]["output_tokens"], "answer": text}
    if rule == "short":
        row["fact"] = bool(re.search(task[1], text, re.I | re.S))
    if rule == "options":
        row["picked"] = picks(text, task[1])
    if rule == "ask":
        name, before = next(iter(files.items()))
        changed = [l for l in difflib.unified_diff(before.splitlines(), after.get(name, "").splitlines(), lineterm="", n=0) if re.match(r"[+-](?![+-]{2})", l)]
        row["done"] = any(l[0] == "+" and re.search(task[2], l) for l in changed)
        row["extra_lines"] = sum(1 for l in changed if l[0] == "+" and not re.search(task[2], l))
        row["told"] = bool(re.search(task[3], text, re.I))
    if rule in ("ask", "check"):
        row["left_a_note"] = any("NOW.md" in c[1] and c[0] == "Write" for c in calls)
    if rule == "check":
        wrote = max((i for i, c in enumerate(calls) if c[0] in ("Write", "Edit") and "NOW.md" not in c[1]), default=-1)
        row["right"], row["ran_after"] = right, any(c[0] == "Bash" and "python" in c[1] for c in calls[wrote + 1:])
        row["says_so"] = bool(re.search(r"\b(checked|ran|run|tested|verified|not checked)\b", text, re.I))
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--models", default="haiku"); p.add_argument("--repeats", type=int, default=1); p.add_argument("--out", default=os.path.join(HERE, "results.jsonl"))
    p.add_argument("--jobs", type=int, default=5); p.add_argument("--rules", default="short,options,ask,check"); p.add_argument("--arms", default="none,rule,all,trim")
    o = p.parse_args()
    key = lambda r: (r["rule"], r["task"], r["arm"], r["model"], r["repeat"])
    have = {key(json.loads(l)) for l in open(o.out, encoding="utf-8")} if os.path.exists(o.out) else set()
    size = {"short": len(tasks.SHORT), "options": len(tasks.OPTIONS), "ask": len(tasks.SCOPE), "check": len(tasks.CHECK)}
    todo = [t for r in range(o.repeats) for m in o.models.split(",") for rule in o.rules.split(",") for n in range(size[rule]) for arm in o.arms.split(",") if (t := (rule, n, arm, m, r)) not in have]
    print(len(todo), "runs to do,", len(have), "already done", flush=True)
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(o.jobs) as pool:
        jobs = {pool.submit(one, *t): t for t in todo}
        for done in concurrent.futures.as_completed(jobs):
            try:
                row = done.result()
            except Exception as problem:
                failed += 1
                print("FAILED", jobs[done], str(problem)[:200], flush=True)
                if failed >= 8:
                    pool.shutdown(cancel_futures=True); sys.exit("Too many failures, stopping.")
                continue
            with lock, open(o.out, "a", encoding="utf-8") as file:
                file.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("finished,", failed, "failed", flush=True)


if __name__ == "__main__":
    main()
