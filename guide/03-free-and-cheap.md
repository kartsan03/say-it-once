# 3. Free and cheap

For anyone who pays for three subscriptions, or for none.

## Why

A lot of useful data is public, and an AI that can run a command can ask the source itself. You only need to know which sources answer without a key.

## Do this

**1. See what is free today.** This asks 19 public sources one real question each, with no key and no sign-up:

```bash
python3 free/sources.py
```

Checked 2026-12-25, no key, one question each.

| | Source | Good for | What it answered |
|---|---|---|---|
| Crypto | [Solana public RPC](https://api.mainnet-beta.solana.com) | balances, tokens, transactions straight from the chain | block slot 485,987,591 |
| Crypto | [PublicNode RPC](https://solana-rpc.publicnode.com) | a second way to the same chain, to check the first | block slot 485,987,591 |
| Crypto | [DEX Screener](https://dexscreener.com), `https://api.dexscreener.com` | price and money in the pool for any token | SOL $61.38, pool $15,499,159 |
| Crypto | [GeckoTerminal](https://www.geckoterminal.com), `https://api.geckoterminal.com` | pools, trades and candles | SOL $61.46 |
| Crypto | [CoinGecko (no key)](https://www.coingecko.com), `https://api.coingecko.com` | prices of listed coins | SOL $61.44, 2762.81 UAH |
| Crypto | [Jupiter price](https://jup.ag), `https://lite-api.jup.ag` | the price a swap would use | SOL $61.37 |
| Crypto | [DefiLlama](https://defillama.com), `https://api.llama.fi` | money locked in protocols, stablecoin yields | Solana TVL $4,133,831,050 |
| Ukraine | [National Bank of Ukraine](https://bank.gov.ua) | official exchange rates for any date | USD 44.8204 UAH on 28.12.2026 |
| Ukraine | [monobank rates](https://api.monobank.ua/bank/currency) | card rates, buy and sell | USD 44.83 / 45.2407 UAH |
| Ukraine | [Prozorro](https://prozorro.gov.ua), `https://public.api.openprocurement.org` | every public tender | newest tender changed 2026-12-26T01:54 |
| Everyday | [Open-Meteo](https://open-meteo.com), `https://api.open-meteo.com` | weather forecast by coordinates | Lviv 1.5 °C |
| Everyday | [Frankfurter](https://api.frankfurter.dev) | European Central Bank rates, with history | EUR 4.4243 PLN on 2026-12-24 |
| Everyday | [Wikipedia](https://en.wikipedia.org) | a short summary of anything | Lviv is the sixth-largest city in Ukraine, as well as the la... |
| Everyday | [Wayback Machine](https://archive.org) | what a page said before it was changed | last copy 20261028 |
| Research | [arXiv](https://export.arxiv.org) | papers, with full text | ForeGuard: Task-Grounded Predictive Multimodal Safety for Em |
| Research | [Hacker News search](https://hn.algolia.com) | what engineers said about a tool | 64,635 stories about MCP |
| Research | [GitHub API](https://api.github.com) | code, issues and releases of any open project | 93,182 stars on the MCP servers repo |
| Research | [PyPI](https://pypi.org) | is this library alive, and which version is current | trl 1.20.0 |
| Research | [Hugging Face](https://huggingface.co) | open models and data sets | Qwen3-0.6B, 9,776,503 downloads |

Paste the table into your AI and ask your question. "Use Prozorro from this list and find furniture tenders in Lviv" works. "Find me tenders" gets an answer from memory.

**2. Ask gently.** Free servers are shared. In my own logs roughly one in eight calls to Solana's public server was refused or slowed down. One request at a time, save the answer in a file, wait after a refusal.

**3. Pick the AI by the job.** I gave the same research question to four tools and opened every link they cited. One question, November 2026, so read it as a hint and not a ranking.

| Job | What did it best | What I saw |
|---|---|---|
| Find posts on X | Grok | 23 post links, all real. The other three found one at most |
| Search the web deeply | Codex | 20 of 20 links worked. It went into podcast transcripts |
| A long first overview | Gemini | The most detailed answer, but 28 of its 32 links were redirects and not the real address |
| Read a given page closely | Claude | 11 of 11 quotes were really on the page. It said so when it could not check |

For cheap bulk work outside that comparison, I use DeepSeek for drafts and well-described fixes. Check its work closely.

**4. Let Grok search X, and keep only the links.** X shows very little to a logged-out script, and Grok can search it. Over 29 searches it gave me 746 links to posts, and 731 of them opened. It misses fresh posts with few views and long X Articles. Its summary of what people said is not evidence, so ask like this:

```text
Search X for posts about <topic> since <date>.
Give me only a list: link, author, and the exact words of the post. No summary.
Leave out a post if you do not have its link.
```

**5. Check every link before you use it.** Works with an answer from any AI:

```bash
python3 free/check_links.py answer.txt
```

```text
ok       https://code.claude.com/docs/en/memory  (quote found)
ok       https://x.com/jack/status/20  (post by jack)
gone     https://x.com/jack/status/20000000000000000001  (HTTP 404)
ok       https://en.wikipedia.org/wiki/Lviv_(disambiguation)  (QUOTE NOT ON THE PAGE)
```

The third line is a post that never existed. X itself answers "OK" for such a link, so the script asks X's public embed service.

**6. Pay last.** Pay for the one thing the free way could not do. If you cannot name that thing, wait.

## Free computers

- **Google Colab** lends you a graphics card in the browser for free. Google says the limits change and nothing is guaranteed. That is enough for [chapter 7](07-train-your-own.md).
- **Your own laptop** can run a small model with no internet. `ollama run qwen3:0.6b` downloads about half a gigabyte. It is weak at open questions and fine for one narrow job.

## In Claude Code

The skill `free-first` does steps 1, 2 and 6 for you. In a test with a question about Ukrainian tenders, the model without the skill answered from memory. With the skill it asked the Prozorro server and answered from today's data. On an easier question, the dollar rate, the skill made no difference. How to install it: [chapter 4](04-skills-and-mcp.md).
