# 4. Skills and tools (MCP)

For people who use Claude Code or a similar agent. Everything here also reads as plain text, so you can copy the idea into any AI.

## Why

- A **rule** is for every chat: "answer first".
- A **skill** is a recipe for one kind of job. The model reads it only when the job comes up, so ten skills cost almost nothing until you need one.
- A **tool** (through MCP, a common plug for AI tools) lets the model do or read something it could not reach before.

If you typed the same long request three times, it wants to be a skill. If you copied the same data into the chat three times, it wants to be a tool.

## Do this

Install the four skills and the token tool from this repo. In Claude Code:

```text
/plugin marketplace add kartsan03/say-it-once
/plugin install say-it-once@say-it-once
```

Read the files first. They are short, and you should never install instructions you have not read. That goes for mine too.

| Skill | Say this | What it does |
|---|---|---|
| [say-it-once](../skills/say-it-once/SKILL.md) | "what do I keep repeating to you?" | counts it in your logs and proposes at most five rules |
| [handoff](../skills/handoff/SKILL.md) | "I'm stopping for today" | writes `NOW.md`, so the next chat starts where this one ended |
| [second-look](../skills/second-look/SKILL.md) | "get a second opinion on this" | gives the work to an AI that does not know who wrote it |
| [free-first](../skills/free-first/SKILL.md) | "where do I get this data?" | tries free sources live before it names a paid one |

## Do they work? With and without

I compared three of the four included skills on a clean second account. For each task I tried a run with the skill and one without it.

| Skill | Without | With | Verdict |
|---|---|---|---|
| handoff | "I don't have a record of the earlier session" | did the next step, got the sum right, kept every earlier decision | clear win |
| free-first | answered from memory | asked the live server | win on hard questions, none on easy ones |
| second-look | found all 3 planted mistakes | found the same 3, and also redid the sums | no clear win on an easy text |

These are a few runs each, enough to see a big effect and too few for a small one.

## Write your own in five steps

1. Do the job once by hand with the AI. Note every place where you had to correct it. Those corrections are the skill.
2. Make a folder `~/.claude/skills/my-skill` with a file `SKILL.md`.
3. Start it with a name and a description. The description decides when it is used, so write the words you would really say: "Use when the user asks for a weekly report or says 'the usual report'".
4. Write the steps. Say what to do, and what never to do. Leave out what the model already knows.
5. Test it in a new chat, once with it and once without. If you cannot see a difference, delete it.

```markdown
---
name: weekly-report
description: Builds my Monday report from sales.csv. Use when I say "Monday report" or ask how last week went.
---

1. Read sales.csv. Never change it.
2. Compare last week with the four weeks before it.
3. Three lines: the number, what moved it, what I should do.
4. If a day is missing, say which one. Do not guess it.
```

## A tool nobody told the model to use

My token tool ([chapter 5](05-crypto.md)) was installed and connected. I asked about a well-known token twice, and both times the model answered from memory and never touched the tool.

The fix was one sentence in the tool's `instructions` field: call this before you answer, even if you recognise the token. After that it used the tool in 3 of 3 runs, and gave the current answer from the chain.

So when a tool "does not work", check first whether the model was told when to use it.

## Before you connect any tool

- Can it only read, or can it also send, delete and pay? Start with read-only ones.
- Whose text will it bring into the chat? A web page, an email or a token name can contain orders written for your AI.
- Does it need a key? Give it one with the smallest rights and a spending limit.
