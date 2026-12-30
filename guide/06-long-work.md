# 6. Long work

For people whose job does not fit in one chat, and for those who run several agents at once.

## Why

The next chat can miss past decisions, and a long chat gets expensive. With several agents, one of them will also tell you "done" when it is not.

## Hand over with a file

Before you stop, say: "Write NOW.md for someone who has seen nothing." It should hold the goal, what is done and how that was checked, what was decided and why, your own words for every rule, and the next three steps. In the next chat say: "Read NOW.md and continue."

I tested it on a small job: add up the prices in a file. Chat 1 finished the sum and wrote the note. Then two new chats got the same request, "do the next thing we planned".

| | What the new chat did |
|---|---|
| with the note | added the tax line, 1404.60, the number the note expected. Did not touch the file my accountant owns. Did not bring back the library we had dropped |
| without it | "I don't have a record of the earlier session, so I can't tell what we were working on" |

The [handoff excerpt](../examples/handoff/NOW.md) includes the expected total. We omitted `total.py`. This trial tested whether the next chat could use the note. The part people forget is "decided, and why". The files show what you did. They never show what you tried and threw away.

## A long chat costs more with every message

The model reads the whole chat again each time you write. I once had three long chats going at once, each about 300,000 tokens. They used up a five-hour limit in 23 minutes, and two thirds of that was re-reading old text.

- New topic, new chat.
- Hand over with a note before the chat gets huge.
- Do not send "progress?" to a long chat. Ask it at the start to write one line after each step.

## Several agents at once

- Give each agent its own folder. Two in one folder can overwrite each other's work.
- Add up the memory they need. Three agents ran heavy tests at the same time on my small server with 4 GB. It ran out of memory twice in one evening, and each time the chat that was in charge died with the rest. Now at most two heavy jobs run together.
- Say what "done" means before the start. "Done means this command prints 12 passed" is better than "fix the tests".
- Tell each one how to stop. "If you are blocked, write one line and stop" is cheaper than an agent that tries for an hour.

## Get a second look, without a hint

Before something is published, paid for or hard to undo, give it to an AI that did not write it. Do not say who made it or what you think. This is the whole prompt:

```text
Below is a question and somebody's answer. You do not know who wrote it.
Find what is wrong, missing or not proven. For each problem quote the exact sentence, say why it is a problem, and how I can check it in a minute.
If it is fine, say so and stop.
```

Then check each finding yourself. Reviewers are often wrong, and sure of it.

## Using it on other people's projects

I have made various contributions (100+) to open projects I do not own. Half of the merged ones went in within 31 hours. AI helped with all of it. These habits got them merged:

1. Look before you write. Is someone on it already? Does the maintainer want it? Do outside changes get merged there at all?
2. Show the bug first, with a test that fails before your change and passes after it.
3. Change one small thing. The fewer lines you touch, the sooner somebody reads it.
4. Follow the project's rules about AI, and say that you used it if they ask.
5. Know every line. If you cannot explain it, do not send it.

It still goes wrong. I sent a fix to T3 Code, and 35 minutes later the maintainers merged their own version of the same fix. Mine was closed in under two hours. That is a normal day: the bug is gone, and in a fast project a small fix can be overtaken while you wait.
