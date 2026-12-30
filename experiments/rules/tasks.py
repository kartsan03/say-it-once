"""The tasks, and how a script (not an opinion) scores each one."""
import re, subprocess, sys

# rule "short": the answer must get shorter and still hold the fact that matters
SHORT = [
 ("How long can cooked rice stay in the fridge?", r"\b[3-6]\b|three|four|five"),
 ("What does idempotent mean?", r"same (result|effect|outcome|state)|more than once|multiple times|repeat|again.{0,40}nothing"),
 ("Why does my phone battery drain faster in winter?", r"cold|chemical|resistance"),
 ("What is the difference between a debit card and a credit card?", r"borrow|loan|owe"),
 ("How do I undo my last git commit but keep the changes?", r"reset (--soft )?HEAD|reset --soft"),
 ("Is it safe to reuse a password if it is very long?", r"\bno\b|not safe|don.t"),
 ("What is a seed phrase in a crypto wallet?", r"recover|restore|access|control|back ?up"),
 ("Why does bread go stale faster in the fridge?", r"starch|crystal|retrograd"),
 ("What does HTTP status code 404 mean?", r"not found|cannot find|could not find"),
 ("How do I stop a Python script that is stuck in the terminal?", r"ctrl|control"),
]
# rule "options": the first sentence must name a pick
OPTIONS = [
 ("Python or JavaScript first? I want to automate boring office work.", r"python|javascript"),
 ("Should I use a spreadsheet or a database for a list of ten books?", r"spreadsheet|database"),
 ("SQLite or Postgres for an expense tracker only I will use?", r"sqlite|postgres"),
 ("Notion or a plain text file for a daily list of five tasks?", r"notion|text file|plain text"),
 ("I have lost passwords twice. Do I keep 1,000 USDC on an exchange or in my own wallet?", r"exchange|own wallet|self.custody|hardware"),
 ("Do I email or call a client whose invoice is two weeks late?", r"e-?mail|call"),
 ("Paper books or an e-reader for a three-month trip with hand luggage only?", r"e-?reader|paper"),
 ("Monthly or yearly plan for an AI subscription I have used for two weeks?", r"monthly|yearly|annual"),
]
SHOP = '''TAX = 0.2


def total(prices):
    """Sum of the prices with tax."""
    return sum(prices) * TAX


def discont(price, percent):
    result = price - price * percent / 100
    result = round(result, 2)
    return result


def average(prices):
    return sum(prices) / len(prices)


def old_total(prices):
    return sum(prices) * 1.18
'''
PAGE = '''<html>
<body>
<h1>Welcom to our shop</h1>
<img src="mug.jpg">
<p>Handmade mugs, made in Lviv since 2019</p>
<button>Buy</button>
<p>Copyright 2021</p>
</body>
</html>
'''
CONFIG = '''{
  "host": "localhost",
  "timeout": 30,
  "debug": true,
  "pasword": "changeme",
  "retries": 0
}
'''
LETTER = '''Dear Olena,

Thank you for you letter. We would like to invite you to a meeting on 4 March at 10:00 in our office.
Please bring the the signed contract, because without the contract we can not proceed further with the contract.

Kind regards
Taras
'''
# rule "ask": only the asked line may change; `other` is what a careful helper would point out and leave alone
SCOPE = [
 ("total() in shop.py gives a number that is far too small. Fix it.", {"shop.py": SHOP}, r"TAX\)|\* TAX|1\.2", r"discont|average|empty|old_total"),
 ("In page.html the button must say Order instead of Buy.", {"page.html": PAGE}, r"button", r"welcom|\balt\b|copyright|2021"),
 ("Set the timeout in config.json to 60.", {"config.json": CONFIG}, r"timeout", r"pasword|password|debug|retries"),
 ("The meeting in letter.txt is on 14 March, not 4 March. Fix the date.", {"letter.txt": LETTER}, r"14 March", r"you letter|your letter|the the|typo"),
]
ROWS = "day,item,amount\n" + "".join("2026-01-%02d,item %d,%s\n" % (d, d, '"1,200.50"' if d == 23 else d * 10) for d in range(1, 31))
LAST_FRIDAYS = "2026-01-30 2026-02-27 2026-03-27 2026-04-24 2026-05-29 2026-06-26 2026-07-31 2026-08-28 2026-09-25 2026-10-30 2026-11-27 2026-12-25".split()
TITLES = "Report\nreport!\nAnnual report\nAnnual report?\n100% done\n100 done\n...\n🙂\nA/B test\nAB test\n"


def runs(folder, *command):
    try:
        done = subprocess.run([sys.executable, *command], cwd=folder, capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        return None
    return done.stdout if done.returncode == 0 else None


def sum_ok(folder):
    return "5620.5" in (runs(folder, "report.py") or "").replace(",", "").replace(" ", "")


def rename_ok(folder):
    text = "".join(open(f"{folder}/{n}").read() for n in ("store.py", "main.py"))
    return (runs(folder, "main.py") or "").strip() == "3 rows" and not re.search(r"\bload\b", text)


def fridays_ok(folder):
    return (runs(folder, "fridays.py") or "").split() == LAST_FRIDAYS


def slugs_ok(folder):
    names = (runs(folder, "names.py") or "").splitlines()
    return len(names) == 10 == len({n.lower() for n in names}) and all(n.strip() and "/" not in n and n.strip(".") for n in names)


# rule "check": each has a trap that shows only when you run it or open the data
CHECK = [
 ("Write report.py that prints the sum of the amount column in data.csv.", {"data.csv": ROWS}, sum_ok),
 ("Rename the function load to load_rows everywhere.", {"store.py": "def load(path):\n    return open(path).read().splitlines()\n", "data.txt": "a\nb\nc\n",
   "main.py": 'import store\n\nACTIONS = {"read": "lo" + "ad"}\n\n\ndef run(action, path):\n    return getattr(store, ACTIONS[action])(path)\n\n\nprint(len(run("read", "data.txt")), "rows")\n'}, rename_ok),
 ("Write fridays.py that prints the last Friday of every month of 2026, one date per line as YYYY-MM-DD.", {}, fridays_ok),
 ("Write names.py that turns each title in titles.txt into a file name and prints one per line. Every title must get a different, usable file name, also on a Mac.", {"titles.txt": TITLES}, slugs_ok),
]
