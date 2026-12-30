#!/usr/bin/env python3
"""Opens every link in an AI's answer and says which ones are real.

  python3 check_links.py answer.txt          or paste the answer:  python3 check_links.py -

ok       the page opens
moved    it opens, but on another site: read where it landed before you quote it
gone     the page does not exist (404 or 410), or the site does not
unclear  the site refused a script or did not answer: open it yourself
If the line with the link also has a "quote of 4+ words", it says whether those words are on the page.
Needs Python 3.8+ and nothing else.
"""
import concurrent.futures, html, json, re, socket, sys, urllib.error, urllib.parse, urllib.request

LINK = re.compile(r"https?://[^\s<>\"'`|\]]+")
POST = re.compile(r"https?://(?:www\.|mobile\.)?(?:x|twitter)\.com/(\w+)/status/(\d+)")
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; link-check)"}


def plain(text):
    return " ".join(re.findall(r"\w+", html.unescape(re.sub(r"<[^>]+>", " ", text)).lower()))


def tidy(link):
    link = link.rstrip(".,;:!?*_")
    while link.endswith(")") and link.count(")") > link.count("("):
        link = link[:-1].rstrip(".,;:!?*_")
    return link


def look(link):
    """(verdict, note, text of the page)"""
    post = POST.match(link)
    # x.com answers "200 OK" for posts that never existed, so its public embed service is asked instead
    address = "https://publish.twitter.com/oembed?omit_script=1&url=" + urllib.parse.quote(f"https://twitter.com/{post[1]}/status/{post[2]}", safe="") if post else link
    try:
        with urllib.request.urlopen(urllib.request.Request(address, headers=AGENT), timeout=15) as page:
            body, landed = page.read(3_000_000).decode("utf-8", "replace"), page.geturl()
    except urllib.error.HTTPError as problem:
        return ("gone" if problem.code in (404, 410) else "unclear"), f"HTTP {problem.code}", ""
    except urllib.error.URLError as problem:
        return ("gone", "no such site", "") if isinstance(problem.reason, socket.gaierror) else ("unclear", str(problem.reason)[:60], "")
    except Exception as problem:
        return "unclear", type(problem).__name__, ""
    if post:
        found = json.loads(body)
        return "ok", "post by " + str(found.get("author_name")), found.get("html", "")
    site = lambda a: re.sub(r"^www\.", "", urllib.parse.urlsplit(a).netloc.lower())
    return ("ok", "", body) if site(landed) == site(link) else ("moved", "now at " + landed[:100], body)


def check(text):
    asked = {}
    for line in text.splitlines():
        for link in map(tidy, LINK.findall(line)):
            asked.setdefault(link, []).extend(q for q in re.findall(r"[\"“«]([^\"“”«»]{15,300})[\"”»]", line) if len(q.split()) >= 4 and "http" not in q)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for (link, quotes), (verdict, note, body) in zip(asked.items(), pool.map(look, asked)):
            for quote in quotes if body else []:
                note += ("; " if note else "") + ("quote found" if plain(quote) in plain(body) else "QUOTE NOT ON THE PAGE")
            yield verdict, link, note


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    results = list(check(sys.stdin.read() if sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8").read()))
    for verdict, link, note in results:
        print(f"{verdict:8} {link}" + (f"  ({note})" if note else ""))
    print(f"\n{sum(r[0] == 'ok' for r in results)} of {len(results)} open where the answer says." if results else "No links in this text.")


if __name__ == "__main__":
    main()
