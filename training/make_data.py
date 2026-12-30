"""Makes synthetic English notes from labels, with occasional spelling errors.

python3 make_data.py          writes train.jsonl (6000), practice.jsonl (300) and demo-exam.jsonl (60)
"""
import json, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
PROMPT = "Money note: {}\nRows:"
with open(os.path.join(HERE, "words.json"), encoding="utf-8") as file:
    W = json.load(file)
THINGS, INCOME, GOT, SPENT, MONEY = (W[k] for k in ("things", "income", "got", "spent", "money"))
DAYS, WORDS = ({lang: {int(n): v for n, v in table.items()} for lang, table in W[k].items()} for k in ("days", "words"))


def amount(r, currency):
    if currency == "SOL":
        return r.choice([0.1, 0.25, 0.5, 1, 1.5, 2, 3, 0.05])
    if currency == "UAH":
        return r.choice([r.randint(20, 990), r.randint(2, 60) * 50, r.randint(1, 40) * 1000, r.choice([100, 200, 500, 1000, 1500, 2000]), round(r.uniform(10, 900), 2)])
    return r.choice([r.randint(2, 200), r.randint(1, 30) * 50, round(r.uniform(1, 90), 2), r.randint(1, 9) * 100])


def spell(r, value, currency, lang):
    sign = r.choice(MONEY[currency])
    if value in WORDS[lang] and r.random() < .45:
        number = WORDS[lang][value]
    elif value >= 1000 and value % 100 == 0 and r.random() < .5:
        number = f"{value / 1000:g}" + r.choice([*W["k"], W["thousand"][lang]])
        number = number.replace(".", r.choice([".", ","]))
    elif value >= 1000 and value == int(value):
        number = r.choice([f"{value}", f"{value:,}", f"{value:,}".replace(",", " ")])
    else:
        number = f"{value:.2f}" if value != int(value) and currency != "SOL" else f"{value:g}"
        number = number.replace(".", r.choice([".", ","]))
    if not sign:
        return number
    if sign in "$€" and r.random() < .6:
        return sign + number
    return number + ("" if sign in "$€₴" or r.random() < .25 else " ") + sign


def note(r):
    lang = "en"
    rows, parts, day = [], [], r.choice([0, 0, 0, 1, 1, 2, 3, 7])
    for i in range(r.choice([1, 1, 2, 2, 3, 4])):
        got = r.random() < .18
        currency = r.choice(["UAH"] * 6 + ["EUR", "EUR", "USD", "USD", "PLN", "USDC", "SOL"])
        what, value = r.choice((INCOME if got else THINGS)[lang].split("|")), amount(r, currency)
        text = r.choice((GOT if got else SPENT)[lang]).format(w=what, m=spell(r, value, currency, lang))
        if i and r.random() < .2:
            day = r.choice([0, 1, 2, 3])
            text = r.choice(DAYS[lang][day]) + " " + text
        elif not i and (day or r.random() < .3):
            word = r.choice(DAYS[lang][day])
            text = word + " " + text if r.random() < .7 else text + " " + word
        rows.append({"what": what, "amount": int(value) if value == int(value) else value, "currency": currency, "days_ago": day, "type": "got" if got else "spent"})
        parts.append(text)
    text = r.choice([", ", ", ", "; ", " + ", "\n", ". ", W["and"][lang]]).join(parts)
    if r.random() < .3:
        text = text[0].upper() + text[1:]
    if r.random() < .15 and len(text) > 12:          # a typo: two letters swapped, never inside a number
        spots = [i for i in range(len(text) - 1) if text[i].isalpha() and text[i + 1].isalpha()]
        i = r.choice(spots); text = text[:i] + text[i + 1] + text[i] + text[i + 2:]
    return {"prompt": PROMPT.format(text), "completion": " " + json.dumps(rows, ensure_ascii=False)}


if __name__ == "__main__":
    r = random.Random(7)
    seen, rows = set(), []
    while len(rows) < 6360:
        n = note(r)
        if n["prompt"] not in seen:
            seen.add(n["prompt"]); rows.append(n)
    exam = [{"note": n["prompt"][len("Money note: "):-len("\nRows:")], "rows": json.loads(n["completion"])}
            for n in rows[6300:]]
    for name, part in (("train", rows[:6000]), ("practice", rows[6000:6300]), ("demo-exam", exam)):
        with open(os.path.join(HERE, name + ".jsonl"), "w", encoding="utf-8") as file:
            file.writelines(json.dumps(n) + "\n" for n in part)
