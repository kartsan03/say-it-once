#!/usr/bin/env python3
"""Say it once: find what you keep repeating to AI, in your own chat history, on your own machine.

  python3 say_it_once.py                      reads the Claude Code and Codex logs on this computer
  python3 say_it_once.py export.zip           reads a ChatGPT or Claude data export (.zip or .json)
  python3 say_it_once.py --sample             shows the report on made-up chats
  options: --rules FILE  write a starter rules file   --no-quotes  counts only, safe to share   --since 2026-01-01

Needs Python 3.8+ and nothing else. It opens no network connection and changes no log.
"""
import argparse, collections, glob, io, json, os, re, sys, zipfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
COMMAND = re.compile(r"<command-name>(/[\w:-]+)</command-name>.*?<command-args>(.*?)</command-args>", re.S)
MACHINE = re.compile(r"^\s*(<(command-|local-command|task-notification|bash-|environment_context|user_instructions|permissions)"
                     r"|\[Request interrupted|Caveat:|This session is being continued|# AGENTS\.md|Another Claude session|\[SYSTEM)")
BLOCKS = re.compile(r"<(pasted_content|system-reminder|environment_context|user_instructions)\b.*?(</\1>|\Z)", re.S)
LONG = 1500   # anything longer is mostly pasted material, not something you typed


def clean(text):
    """What the person typed: machine messages, pastes and quoted code are left out."""
    if not isinstance(text, str):
        return ""
    command = COMMAND.search(text[:4000]) if text.lstrip().startswith("<command-") else None
    if command:
        text = command.group(1) + " " + command.group(2)
    if MACHINE.match(text):
        return ""
    text = BLOCKS.sub(" ", text)
    text = re.sub(r"```.*?(```|\Z)", " ", text, flags=re.S)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(">"))
    text = re.sub(r"[ \t]+", " ", text).strip()
    return text if len(text) <= LONG else ""


def day(value):
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, timezone.utc).strftime("%Y-%m-%d")
    return str(value or "")[:10]


def from_export(data):
    """ChatGPT ('mapping') and Claude ('chat_messages') exports."""
    for number, chat in enumerate(data if isinstance(data, list) else [data]):
        if not isinstance(chat, dict):
            continue
        name = str(chat.get("id") or chat.get("conversation_id") or chat.get("uuid") or number)
        for node in (chat.get("mapping") or {}).values():
            message = (node or {}).get("message") or {}
            if (message.get("author") or {}).get("role") == "user":
                parts = (message.get("content") or {}).get("parts") or []
                yield name, day(message.get("create_time") or chat.get("create_time")), "\n".join(p for p in parts if isinstance(p, str))
        for message in chat.get("chat_messages") or []:
            if message.get("sender") == "human":
                yield name, day(message.get("created_at")), message.get("text") or ""


def from_log(path):
    """One Claude Code or Codex session file."""
    with open(path, "rb") as lines:
        for line in lines:
            if b'"user' not in line or b'"type":"tool_result"' in line:   # the machine's own output
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict):
                continue
            payload = row.get("payload")
            if isinstance(payload, dict) and payload.get("type") == "user_message":
                yield path, day(row.get("timestamp")), payload.get("message") or ""
            elif row.get("type") == "user" and not row.get("isMeta") and not row.get("isSidechain"):
                origin = row.get("origin")
                if str(row.get("entrypoint")).startswith("sdk") or isinstance(origin, dict) and origin.get("kind") not in (None, "human"):
                    continue   # written by a script or another agent
                content = (row.get("message") or {}).get("content")
                if isinstance(content, list):
                    content = "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
                yield path, day(row.get("timestamp")), content or ""


def read(paths):
    for path in paths:
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as box:
                for name in box.namelist():
                    if re.search(r"(^|/)conversations[^/]*\.json$", name):
                        yield from from_export(json.load(io.TextIOWrapper(box.open(name), "utf-8")))
        elif path.endswith(".jsonl"):
            yield from from_log(path)
        else:
            with open(path, encoding="utf-8") as file:
                yield from from_export(json.load(file))


def local_logs():
    home = os.path.expanduser("~")
    found = glob.glob(f"{home}/.claude*/projects/**/*.jsonl", recursive=True) + glob.glob(f"{home}/.codex*/sessions/**/*.jsonl", recursive=True)
    return sorted({os.path.realpath(p) for p in found if "/subagents/" not in p})


# One Latin character per letter keeps the offsets in the original quotes.
_LATIN = dict(enumerate("abvgdežzijklmnoprstufhcčšŝʺyʹèûâ", 1072))
_LATIN.update({1105: "ë", 1108: "ê", 1110: "ì", 1111: "ï", 1169: "g"})
_LATIN.update({ord(chr(n).upper()): v for n, v in _LATIN.items()})


def pattern(habit):
    """Whole words or phrases in any alphabet; "alone" is a message that says nothing else."""
    found = r"(?<!\w)(?:" + "|".join(habit["phrases"]) + r")(?!\w)"
    if habit.get("alone"):
        found += r"|^\W*(?:" + habit["alone"] + r")\W*$"
    return re.compile(found, re.I)


def quote(text, match):
    start, end = max(0, match.start() - 60), min(len(text), match.end() + 60)
    return ("..." if start else "") + re.sub(r"\s+", " ", text[start:end]).strip() + ("..." if end < len(text) else "")


def analyse(messages, habits, since=""):
    seen, rows = set(), []
    for chat, date, text in messages:
        text = clean(text)
        key = (date, text)
        if not text or date < since or (len(text) > 25 and key in seen):   # resumed chats copy old messages
            continue
        seen.add(key)
        rows.append((chat, date, text))
    found = []
    searchable = [(chat, day, text, text.translate(_LATIN)) for chat, day, text in rows]
    for habit in habits:
        words = pattern(habit)
        hits = [(chat, date, quote(text, match)) for chat, date, text, latin in searchable for match in [words.search(latin)] if match]
        if hits:
            found.append({"id": habit["id"], "name": habit["name"], "kind": habit["kind"], "why": habit["why"], "rule": habit["rule"], "times": len(hits), "chats": len({h[0] for h in hits}), "days": len({h[1] for h in hits}),
                          "quotes": [h[2] for h in hits[:: max(1, len(hits) // 3)]][:3]})
    found.sort(key=lambda h: -h["chats"])
    openers = collections.defaultdict(set)
    for chat, _, text in rows:
        slash = re.match(r"/[a-z][\w:-]+", text)
        start = slash.group() if slash else " ".join(re.findall(r"\w+", text.lower())[:6])
        if slash or len(start) > 22:
            openers[start].add(chat)
    repeated = sorted(((len(c), s) for s, c in openers.items() if len(c) >= 3), reverse=True)[:8]
    return {"messages": len(rows), "chats": len({r[0] for r in rows}), "days": len({r[1] for r in rows}),
            "first": min((r[1] for r in rows), default=""), "last": max((r[1] for r in rows), default=""), "habits": found, "openers": repeated}


def report(result, quotes=True):
    out = [f"{result['messages']} messages you typed, in {result['chats']} chats, on {result['days']} days ({result['first']} to {result['last']})", ""]
    if not any(h["chats"] >= 3 for h in result["habits"]):
        out.append("Nothing repeats in three or more chats. Nothing to fix yet.")
    for n, habit in enumerate((h for h in result["habits"] if h["chats"] >= 3), 1):
        out += [f"{n}. {habit['name']}: {habit['times']} times in {habit['chats']} chats", f"   Why it keeps happening: {habit['why']}"]
        if quotes:
            out += [f"     you: {q}" for q in habit["quotes"]]
        out += ["   Say it once:"] + ["     " + line for line in habit["rule"].splitlines()] + [""]
    if quotes and result["openers"]:
        out.append("The same words in several chats (make each one a saved prompt or a skill, if it is not one yet):")
        out += [f"   {count} chats: \"{start} ...\"" for count, start in result["openers"]]
    return "\n".join(out)


def rules_file(result):
    top = [h for h in result["habits"] if h["chats"] >= 3 and h["kind"] in ("rule", "file")][:6]
    return "# How to work with me\n\n" + "\n\n".join(f"## {n}. {h['name']}\n{h['rule']}" for n, h in enumerate(top, 1)) + "\n"


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("files", nargs="*"); args.add_argument("--sample", action="store_true"); args.add_argument("--rules", metavar="FILE")
    args.add_argument("--no-quotes", action="store_true"); args.add_argument("--since", default=""); args.add_argument("--json", action="store_true")
    args = args.parse_args()
    paths = [os.path.join(HERE, "sample", "conversations.json")] if args.sample else args.files or local_logs()
    if not paths:
        sys.exit("No Claude Code or Codex logs here. Give it an export file, or try --sample.")
    with open(os.path.join(HERE, "habits.json"), encoding="utf-8") as file:
        habits = json.load(file)
    result = analyse(read(paths), habits, args.since)
    if args.json:
        if args.no_quotes:
            result["openers"] = []
            for habit in result["habits"]:
                habit.pop("quotes")
        print(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        print(report(result, not args.no_quotes))
    if args.rules:
        with open(args.rules, "x", encoding="utf-8") as file:   # never writes over a file you have
            file.write(rules_file(result))
        print(f"\nWrote {args.rules}. Read it, change it to your words, then paste it where your AI keeps instructions.")


if __name__ == "__main__":
    main()
