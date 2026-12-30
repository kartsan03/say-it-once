#!/usr/bin/env python3
"""Asks free public sources one real question each, without any key, and shows what came back.

python3 sources.py            all of them
python3 sources.py --table    the same as a Markdown table
"""
import concurrent.futures, datetime, json, re, sys, time, urllib.error, urllib.request
SOL, USDC = "So11111111111111111111111111111111111111112", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
RPC = {"jsonrpc": "2.0", "id": 1, "method": "getSlot"}
J = json.loads
# group, name, what an AI can do with it, address, body to post, how to read the answer
SOURCES = [
 ("Crypto", "Solana public RPC", "balances, tokens, transactions straight from the chain", "https://api.mainnet-beta.solana.com", RPC, lambda t: f"block slot {J(t)['result']:,}"),
 ("Crypto", "PublicNode RPC", "a second way to the same chain, to check the first", "https://solana-rpc.publicnode.com", RPC, lambda t: f"block slot {J(t)['result']:,}"),
 ("Crypto", "DEX Screener", "price and money in the pool for any token", f"https://api.dexscreener.com/tokens/v1/solana/{SOL}", None, lambda t: f"SOL ${float(J(t)[0]['priceUsd']):.2f}, pool ${J(t)[0]['liquidity']['usd']:,.0f}"),
 ("Crypto", "GeckoTerminal", "pools, trades and candles", f"https://api.geckoterminal.com/api/v2/simple/networks/solana/token_price/{SOL}", None, lambda t: f"SOL ${float(J(t)['data']['attributes']['token_prices'][SOL]):.2f}"),
 ("Crypto", "CoinGecko (no key)", "prices of listed coins", "https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd,uah", None, lambda t: f"SOL ${J(t)['solana']['usd']}, {J(t)['solana']['uah']} UAH"),
 ("Crypto", "Jupiter price", "the price a swap would use", f"https://lite-api.jup.ag/price/v3?ids={SOL}", None, lambda t: f"SOL ${J(t)[SOL]['usdPrice']:.2f}"),
 ("Crypto", "DefiLlama", "money locked in protocols, stablecoin yields", "https://api.llama.fi/v2/chains", None, lambda t: "Solana TVL ${:,.0f}".format(next(c["tvl"] for c in J(t) if c["name"] == "Solana"))),
 ("Ukraine", "National Bank of Ukraine", "official exchange rates for any date", "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=USD&json", None, lambda t: f"USD {J(t)[0]['rate']} UAH on {J(t)[0]['exchangedate']}"),
 ("Ukraine", "monobank rates", "card rates, buy and sell", "https://api.monobank.ua/bank/currency", None, lambda t: next(f"USD {r['rateBuy']} / {r['rateSell']} UAH" for r in J(t) if r["currencyCodeA"] == 840 and r["currencyCodeB"] == 980)),
 ("Ukraine", "Prozorro", "every public tender", "https://public.api.openprocurement.org/api/2.5/tenders?descending=1&limit=1", None, lambda t: "newest tender changed " + J(t)["data"][0]["dateModified"][:16]),
 ("Everyday", "Open-Meteo", "weather forecast by coordinates", "https://api.open-meteo.com/v1/forecast?latitude=49.84&longitude=24.03&current=temperature_2m", None, lambda t: f"Lviv {J(t)['current']['temperature_2m']} °C"),
 ("Everyday", "Frankfurter", "European Central Bank rates, with history", "https://api.frankfurter.dev/v1/latest?base=EUR&symbols=PLN", None, lambda t: f"EUR {J(t)['rates']['PLN']} PLN on {J(t)['date']}"),
 ("Everyday", "Wikipedia", "a short summary of anything", "https://en.wikipedia.org/api/rest_v1/page/summary/Lviv", None, lambda t: J(t)["extract"][:60] + "..."),
 ("Everyday", "Wayback Machine", "what a page said before it was changed", "https://archive.org/wayback/available?url=solana.com", None, lambda t: "last copy " + J(t)["archived_snapshots"]["closest"]["timestamp"][:8]),
 ("Research", "arXiv", "papers, with full text", "https://export.arxiv.org/api/query?search_query=all:%22prompt+injection%22&max_results=1&sortBy=submittedDate", None, lambda t: re.findall(r"<title>(.*?)</title>", t, re.S)[-1].strip().replace("\n ", "")[:60]),
 ("Research", "Hacker News search", "what engineers said about a tool", "https://hn.algolia.com/api/v1/search?query=mcp&tags=story", None, lambda t: f"{J(t)['nbHits']:,} stories about MCP"),
 ("Research", "GitHub API", "code, issues and releases of any open project", "https://api.github.com/repos/modelcontextprotocol/servers", None, lambda t: f"{J(t)['stargazers_count']:,} stars on the MCP servers repo"),
 ("Research", "PyPI", "is this library alive, and which version is current", "https://pypi.org/pypi/trl/json", None, lambda t: "trl " + J(t)["info"]["version"]),
 ("Research", "Hugging Face", "open models and data sets", "https://huggingface.co/api/models/Qwen/Qwen3-0.6B", None, lambda t: f"Qwen3-0.6B, {J(t)['downloads']:,} downloads"),
]


def ask(source):
    group, name, use, address, body, read = source
    request = urllib.request.Request(address, json.dumps(body).encode() if body else None, {"User-Agent": "free-sources-check/1.0", **({"Content-Type": "application/json"} if body else {})})
    begin = time.time()
    try:
        with urllib.request.urlopen(request, timeout=15) as reply:
            result, works = read(reply.read().decode("utf-8", "replace")), True
    except urllib.error.HTTPError as problem:
        result, works = "too many questions, wait or get a free key" if problem.code == 429 else f"refused ({problem.code})", False
    except Exception as problem:
        result, works = f"no useful answer ({type(problem).__name__})", False
    return group, name, use, address.split("/")[2], result, works, time.time() - begin


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(ask, SOURCES))
    if "--table" in sys.argv:
        print(f"Checked {datetime.date.today()}, no key, one question each.\n\n| | Source | Good for | What it answered |\n|---|---|---|---|")
        for group, name, use, host, result, works, _ in rows:
            print(f"| {group} | [{name}](https://{host}) | {use} | {result if works else '**' + result + '**'} |")
    else:
        for group, name, use, host, result, works, seconds in rows:
            print(f"{'ok  ' if works else 'NO  '} {name:26} {seconds:4.1f}s  {result}")
    print(f"\n{sum(r[5] for r in rows)} of {len(rows)} answered.")
