# 1. Start here

For anyone who opens a chat, types, and is not sure they are doing it right. No installs.

## Why

Depending on the memory settings, a new chat may miss your preference for short answers or an earlier decision. So you type it again. I counted how often I do that and it was embarrassing: see [chapter 2](02-rules-that-work.md).

ChatGPT, Claude and Gemini each have a box for things you want them to know in every chat.

## Do this

**1. Put two lines in the box.**

| AI | Where the box is |
|---|---|
| ChatGPT, website or computer | Settings → Personalization → Custom instructions |
| ChatGPT, phone | Settings → Customize ChatGPT |
| Claude | your initials → Settings → Your Claude → Instructions |
| Gemini | Settings → Personal context (or Personal Intelligence) → instructions for Gemini. Google says it is not offered in every country |
| Claude Code | the file `~/.claude/CLAUDE.md` |
| Codex | the file `~/.codex/AGENTS.md` |

Start with these. Change the words to yours.

```text
Answer first, in one to three sentences. Add detail only if I ask, or if leaving it out would lead me to a wrong decision.
When I ask what to do, pick one. Give the two or three facts that decide it, and one fact that would change your mind. Do not list options you would not choose.
```

Both made answers shorter in [my test](02-rules-that-work.md). You can add a third:

```text
Before you say something is true, check it. If you could not check it, say "not checked".
```

The full checking rule gave the same 16 correct results as the no-rule setup. I keep it for long ones, and step 3 below is how I really check.

**2. Ask with four parts.** What you want, what you have, what must not happen, and what a good result looks like.

| Instead of | Write |
|---|---|
| "write an email about a late order" | "Write an email to an online shop. The order is five days late and the tracking page has not changed. Do not ask for a refund yet. Good result: a delivery date." |
| "best laptop?" | "Pick one laptop for me. Budget 35,000 UAH, I edit photos, I carry it every day. Not a gaming one. Good result: one model and the reason." |
| "explain staking" | "Explain staking to me. I have only ever bought SOL on an exchange. Do not explain what a blockchain is. Good result: I can say what I could lose." |

**3. Make it show its work.** When an answer matters, send one of these:

```text
Which part of this are you least sure about, and how can I check it in a minute?
```

```text
Give me the link and the exact sentence on that page that says so.
```

Then open the link. AI does invent links and quotes. If there are many, [`free/check_links.py`](../free/check_links.py) opens all of them and tells you which are real.

**4. Start a new chat for a new topic.** A long chat drags old mistakes along. If you need to carry something over, ask for a summary first and paste it in.

## What never goes in the box, or in a chat

Passwords, card numbers, seed phrases, private keys, other people's documents. If an AI, or a site that calls itself AI, asks for your seed phrase, somebody is trying to steal your money.

## Next

- You already use AI every day: [chapter 2](02-rules-that-work.md)
- You do not want to pay: [chapter 3](03-free-and-cheap.md)
- You hold crypto: [chapter 5](05-crypto.md)
