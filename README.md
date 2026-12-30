# Say it once

**Your AI makes you repeat yourself. This finds what you repeat, tests which rules work, and gives you a working offline toolkit.**

I audited 77 days of my own chats with AI (2,807 messages across 547 chats). In 77 chats I typed some version of "are you sure, check again". In 72 I asked "progress?". In 69 I asked "so what do you recommend?". Each of those fits on one line in a settings box, yet I had been typing them by hand.

So I wrote a zero-dependency local tool that counts those habits, ran a 416-run experiment to see which rules hold up, and put everything from three months of daily AI use into one offline page and eight short chapters.

![Forty sample messages fall into three rules. The meter compares rule counts with the original test. The same question answered in 244 words and in 45. The tool limits the length of a token name.](docs/demo.gif)

## What changes right away

| Before | After | Evidence |
|---|---|---|
| Getting long answers to short questions | One rule cut Haiku’s median from 206 words to 44 | 160 short answers passed one fact check each ([chapter 2](guide/02-rules-that-work.md)) |
| Pasting a long `CLAUDE.md` from the internet | 1 to 3 scoped rules instead of 7+ | Haiku gave 44 words with one rule and 84 with the long file. NOW.md write attempts occurred in 18/32 long-file runs and 0/32 short-file runs |
| New chat misses a decision | `NOW.md` handoff note preserves goal, decisions and next 3 steps | Clean-account test: next chat finished the task vs "no record" ([chapter 6](guide/06-long-work.md)) |
| AI guesses prices, rates and token safety from memory | 19 zero-key public APIs + read-only Solana Token-2022 MCP | Tool calls went from 0/2 to 3/3 with a trigger ([sources in chapter 3](guide/03-free-and-cheap.md), [MCP in chapter 4](guide/04-skills-and-mcp.md), [token check in chapter 5](guide/05-crypto.md)) |

## How everything connects

![Five steps on one line: count what you repeat, write it once, look up live facts, hand a long job over, check with a different AI. A mistake that comes back is the next thing to count.](docs/workflow.svg)

## Start in 30 seconds

### 1. In your browser (no installs, offline)

Open [the page](https://kartsan03.github.io/say-it-once/), or download [`index.html`](index.html) and open it. It is one file, and its own security policy (`Content-Security-Policy: default-src 'none'`) blocks every network request, so your chats stay on your device and it works with the wifi off.

The page scrolls top to bottom, with a contents list that stays in reach:

1. **Your chats.** Open or drop a ChatGPT or Claude export (`.zip` or `.json`), or paste a few messages. It counts what you keep asking for in English, Ukrainian and Russian, with your own words highlighted. A made-up sample of 40 messages is already loaded.
2. **Your rules.** Start from a profile, tick rules on and off, edit the text, and see reference lengths from the test. Copy or download it for ChatGPT, Claude, Gemini, `CLAUDE.md`, `AGENTS.md` or a Cursor `.mdc` file.
3. **The test.** The same question answered in 244 words and in 45, one stroke per word, and the numbers from all 416 runs.
4. **Token names.** Type a name for a Solana token and compare what reaches your AI with and without `token_check.py`. Three real mints saved from mainnet and one made-up scam.
5. **Free sources.** 19 sources that need no key, searchable, each with the real answer it gave on 25 December 2026 and a prompt to copy.

The meter uses the original Haiku runs as a reference. It interpolates between one and seven rules. Without the brevity rule it shows the no-rule baseline. Editing the wording does not run a model.

<details>
<summary>See the page</summary>

![The opening of the page after one click: 25 of 40 sample messages repeat a request, and three rules replace the most common ones](docs/page.png)

![The rules part of the page: profiles, a list of rules, a reference answer length drawn as strokes, and the file to copy](docs/builder.png)

![The token part of the page: a name that carries an order, what the model reads without the tool, and what it reads through token_check.py](docs/toolbox.png)

</details>

### 2. Hand it to your coding agent (1-prompt setup)

A coding agent may send your quotes to its provider. For local counts only, use the browser or run the CLI with `--no-quotes`. If you want the agent to read the quotes, paste this in Claude Code, Codex or Cursor.

```text
Audit my local AI chat history with https://github.com/kartsan03/say-it-once and build a short rules file.
1. Run python3 say_it_once.py (read-only, sends nothing over the network).
2. Show the top 3 habits I repeat most across chats, with 1 real quote per habit.
3. Propose at most 4 short, scoped rules (each stating when it applies and when it does not).
4. If CLAUDE.md or AGENTS.md exists, show the diff first and wait for my yes before editing.
```

### 3. Command line or Claude Code plugin

**Python 3.8+ (stdlib only, nothing to install):**

```bash
git clone https://github.com/kartsan03/say-it-once && cd say-it-once
python3 say_it_once.py              # reads local Claude Code and Codex logs
python3 say_it_once.py --sample     # tries made-up chats first
python3 free/sources.py             # pings all 19 free no-key APIs live
python3 mcp/token_check.py 2b1kV6DkPAnxd5ixfnxCpjxmKwqjjaYmCZfHsFu24GXo
```

**Claude Code plugin (4 included skills + Solana token MCP):**

```text
/plugin marketplace add kartsan03/say-it-once
/plugin install say-it-once@say-it-once
```

## What I measured

![Middle answer length for Claude Haiku: 206 words with no rules, 44 with one rule, 74 and 84 in files of seven. NOW.md write attempts in the long and short files occurred in 18 of 32 jobs and 0 of 32. Tool calls: 0 of 2, then 3 of 3. Money notes read right: 60 of 60.](docs/experiment-416.svg)

- **Short answers.** The brevity rule alone cut the median from 206 words to 44 for Haiku and from 186 to 41 for Sonnet. Each of the 160 answers to ten questions matched its expected fact pattern.
- **Handoffs.** I saw a NOW.md write attempt in 18 of 32 small jobs with the long file and 0 of 32 with the short file. Two rules differed between the files.
- **Tool calls.** In a separate trial, the model called the connected Solana tool 0 of 2 times. With a sentence telling it when to call, it did so 3 of 3 times.
- **Money notes.** On a separate multilingual exam, Haiku with four examples scored 60/60. Qwen3-0.6B scored 25/60 with four examples and 36/60 with LoRA and no examples. The Colab T4 run took about 24 minutes including setup and evaluation. On untrained Qwen row 51, “Missing required fields” means the JSON parsed but lacked `days_ago` and `type`.

### What you can reproduce

[Chapter 2](guide/02-rules-that-work.md) covers all 416 runs. The public copy keeps 373 answers in full. For 43 others the answer reads `[redacted in public copy; scored on original text]`. The saved word counts, token counts and flags are unchanged. `summary.py` uses those fields. `rescore.py` skips the marked rows. Three tasks have new public inputs, so use a separate results file for new runs.

[Chapter 7](guide/07-train-your-own.md) shows how to rescore the historical exam by row ID. We removed note text and unscored names from the labels and answers. The [Colab notebook](training/train_money_notes.ipynb) generates synthetic English data and uses a separate exam. Its scores belong to your run.

## Pick your starting chapter

Every chapter stands alone and follows the same order: why, exact steps, and what came out when tested.

| You are | Chapter | What you walk away with |
|---|---|---|
| New to AI | [1. Start here](guide/01-start-here.md) | 2 starter lines for ChatGPT, Claude and Gemini, plus the 4-part prompt |
| Using AI daily | [2. Find what you repeat](guide/02-rules-that-work.md) | Your own rules from your own logs + the 416-run proof |
| Cutting AI costs | [3. Free and cheap](guide/03-free-and-cheap.md) | 19 free no-key APIs, multi-model router, and hallucinated-link checker |
| Using Claude Code / Codex | [4. Skills and tools](guide/04-skills-and-mcp.md) | 4 included skills and how to make MCP tools get called |
| Holding crypto | [5. Crypto safety](guide/05-crypto.md) | Read-only Solana Token-2022 checker + prompt-injection defense |
| Running long jobs / agents | [6. Long work](guide/06-long-work.md) | `NOW.md` handoffs, memory limits, blind second-look reviews, habits that get a PR merged |
| Curious about fine-tuning | [7. Train your own](guide/07-train-your-own.md) | Decision ladder, redacted exam results, and [Colab notebook](training/train_money_notes.ipynb) |
| Here for the failures | [8. What went wrong](guide/08-mistakes.md) | 7 real mistakes (wrong stats, OOM crashes, silent build fails) and their fixes |

## What is in the repository

| Path | What it holds |
|---|---|
| [`index.html`](index.html), [`page.src.html`](page.src.html), [`build_page.py`](build_page.py) | The offline page, its source, and the script that packs it into one file |
| [`fonts/`](https://github.com/kartsan03/say-it-once/tree/main/fonts) | Sofia Sans Extra Condensed and Fixel, cut down to the letters the page needs, with their Open Font License texts |
| [`say_it_once.py`](say_it_once.py), [`habits.json`](habits.json) | Zero-dependency CLI counter and 10 habit patterns for English, Ukrainian and Russian. Both clients transliterate input for matching and display quotes in the original script |
| [`guide/`](https://github.com/kartsan03/say-it-once/tree/main/guide) | The eight standalone chapters |
| [`skills/`](https://github.com/kartsan03/say-it-once/tree/main/skills) | Four Claude Code skills (`say-it-once`, `handoff`, `second-look`, `free-first`) |
| [`mcp/token_check.py`](mcp/token_check.py) | Single-file read-only Solana Token-2022 MCP server with metadata sanitization |
| [`free/`](https://github.com/kartsan03/say-it-once/tree/main/free) | Live checker for 19 zero-key APIs (`sources.py`) and AI link/quote verifier (`check_links.py`) |
| [`training/`](https://github.com/kartsan03/say-it-once/tree/main/training) | English generator, demo exam and notebook, plus historical scores by ID |
| [`experiments/rules/`](https://github.com/kartsan03/say-it-once/tree/main/experiments/rules) | 416 records with original measurements and a script to rebuild the rule tables |
| [`tests/`](https://github.com/kartsan03/say-it-once/tree/main/tests) | Offline unit tests covering regexes, log parsing, JS/Python parity, MCP and link checks |

## Privacy and licence

`say_it_once.py` and `index.html` run locally and send nothing over the network (`--no-quotes` omits your own sentences if you want to share counts). All personal numbers in this guide are aggregate counts, and every example chat is synthetic.

MIT licence. The two fonts are under the Open Font License. Translations are welcome.
