"""Gives the synthetic English exam to a big model with instructions and four examples, for comparison.

python3 ask_big_model.py haiku demo-haiku.jsonl      (needs Claude Code; ten notes per question)
"""
import concurrent.futures, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
RULES = """Turn each money note into rows. Reply with one JSON object only: {"1": [rows of note 1], "2": [...], ...}
A row is {"what": short name, "amount": number, "currency": "UAH" | "EUR" | "USD" | "PLN" | "USDC" | "SOL", "days_ago": 0 for today, 1 for yesterday and so on, "type": "spent" or "got"}.
If no currency is written, it is UAH. If no day is written, it is today. A note with no money moved gives [].
Examples:
"yesterday coffee 85, taxi 240" -> [{"what": "coffee", "amount": 85, "currency": "UAH", "days_ago": 1, "type": "spent"}, {"what": "taxi", "amount": 240, "currency": "UAH", "days_ago": 1, "type": "spent"}]
"received salary 30k" -> [{"what": "salary", "amount": 30000, "currency": "UAH", "days_ago": 0, "type": "got"}]
"lunch 12.50€" -> [{"what": "lunch", "amount": 12.5, "currency": "EUR", "days_ago": 0, "type": "spent"}]
"sold my bike for 90 euro two days ago" -> [{"what": "bike", "amount": 90, "currency": "EUR", "days_ago": 2, "type": "got"}]

Notes:
"""


def ask(model, notes):
    prompt = RULES + "\n".join(f"{i}. {json.dumps(n, ensure_ascii=False)}" for i, n in enumerate(notes, 1))
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run(["claude", "-p", prompt, "--model", model, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--tools", "", "--output-format", "json"],
                              cwd=folder, capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
    text = json.loads(done.stdout)["result"]
    found = json.JSONDecoder().raw_decode(text[text.index("{"):])[0]
    return [{"note": n, "answer": json.dumps(found.get(str(i)), ensure_ascii=False)} for i, n in enumerate(notes, 1)]


if __name__ == "__main__":
    model, out = sys.argv[1:3]
    notes = [json.loads(l)["note"] for l in open(os.path.join(HERE, "demo-exam.jsonl"), encoding="utf-8")]
    with concurrent.futures.ThreadPoolExecutor(3) as pool, open(out, "x", encoding="utf-8") as file:
        for part in pool.map(lambda i: ask(model, notes[i:i + 10]), range(0, len(notes), 10)):
            file.writelines(json.dumps(a) + "\n" for a in part)
