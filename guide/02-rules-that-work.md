# 2. Find what you repeat, and say it once

For people who use AI most days.

## Why

I went through my own chats: 2,807 messages in 547 chats, over 77 days. The same requests kept coming back.

| What I kept typing | Times | In how many chats |
|---|---|---|
| "recheck", "are you sure", "check it again" | 110 | 77 |
| "progress?", "what's the status" | 130 | 72 |
| "what do you recommend" | 95 | 69 |

Each of these can be one line in a file. I did not know that until I counted.

## Do this

**With no installs:** open [`index.html`](../index.html) in a browser and drop your export on it. It works with the internet switched off, so your chats stay on your computer. The page says where to get the export. ChatGPT's can take up to seven days to arrive, so ask for it now.

**With Python:**

```bash
python3 say_it_once.py                    # reads the Claude Code and Codex logs on this computer
python3 say_it_once.py export.zip         # reads a ChatGPT or Claude export
python3 say_it_once.py --sample           # shows a report on made-up chats
```

The report looks like this (made-up chats):

```text
1. Asking it to check itself: 5 times in 5 chats
   Why it keeps happening: You are the tester. It answers first and checks only when you push.
     you: are you sure this company has an office there?
     you: double check it with an empty row
   Say it once:
     Before you say something is done or true, check it: run it, open the source, or redo the sum
     another way. Tell me in one line what you checked. If you could not check it, say "not checked".
```

Pick the two or three that are really you, change the words, and paste them into the box from [chapter 1](01-start-here.md).

## Do such rules work? I tested them

I gave 26 small tasks to two Claude models, Haiku and Sonnet. Each task ran with no rules, with only the one rule it was about, with a short file of seven rules, and with my first, wordier version of the same seven. Each run started with a clean profile and only the files for that setup. Two rounds, 416 runs.

**"Answer first, in one to three sentences" works very well.** Middle length of an answer, in words:

| | no rules | this rule only | short file | long file |
|---|---|---|---|---|
| Haiku | 206 | **44** | 74 | 84 |
| Sonnet | 186 | **41** | 51 | 62 |

Each of 160 answers to ten questions matched one expected fact pattern. Other claims in each answer went unchecked.

**"Pick one" makes the advice shorter.** Haiku went from 209 words to 106 and Sonnet from 134 to 98. Both already named their choice in the first line without the rule. The short file gave even shorter advice, 94 words for Haiku and 74 for Sonnet.

**"Do only what I asked"** made no difference to extra lines added in the target file. I counted zero with and without the rule. The check did not cover every possible side effect.

**"Check it before you say it is done"** gave the same result on four small tasks. Both models together got 16/16 right without the rule and 16/16 with it. The short file scored 15/16. I keep this rule for long jobs, where I have yet to test it.

**Watch for unwanted work.** My long file asked for NOW.md after every session. In 18 of 32 small jobs I saw a Write call mentioning NOW.md. The shorter file limited that rule to handoffs. I saw 0 attempts in 32 jobs. The simple-language rule also changed, so this comparison cannot isolate the effect of one edit. The historical column “left a note file” counts these attempts. We did not save a final inventory of the folder.

So:

1. Start with a few rules. The brevity rule worked best alone.
2. Write the limit into the rule: when it applies and when it does not.
3. Delete a rule that changes nothing.

The test has limits. My first scoring marked two correct answers as wrong, so I fixed the scorer and scored every saved answer again. And these are 26 small tasks on two models from one company. Yours may behave differently.

## Check it yourself

The [416 records](https://github.com/kartsan03/say-it-once/tree/main/experiments/rules) keep the original word and token counts and scoring flags. We kept 373 answers in full and replaced 43 with `[redacted in public copy; scored on original text]`. The page shows a complete Haiku example from task 6 of `short`, repeat 1, with 244 words and 45 words.

`summary.py` reads the saved measurements. `rescore.py` skips marked answers and checks the remaining text tasks. File outcomes use saved flags. The public inputs for `short[8]`, `options[1]` and `check[3]` differ from the originals. Keep new runs separate. The optional command below uses Claude Code and can incur charges. It runs 104 jobs on one model. The full design used two models and two rounds.

```bash
cd experiments/rules
python3 summary.py results-haiku.jsonl results-sonnet.jsonl     # rebuilds the tables above
python3 run.py --models haiku --repeats 1 --out mine.jsonl      # new public tasks on your account
```
