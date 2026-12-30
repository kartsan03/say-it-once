---
name: free-first
description: Finds a free source or tool before a paid one and proves that it answers. Use when a task needs outside data (prices, rates, weather, papers, tenders, posts, blockchain) or when the user asks which service, API or subscription to pay for.
---

# Free first

1. Run `python3 "${CLAUDE_SKILL_DIR}/../../free/sources.py"`. It asks about twenty public sources one question each, with no key, and shows which of them answer today.
2. If one fits, call it for the user's real question and show the answer you got. A source you only remember does not count.
3. If none fits, look for the official owner of the data first: the national bank for rates, the chain itself for balances, the project's own API for releases.
4. Tell the user in two or three lines: what it gives, what it does not give, and what happens when you ask too often. Point to the page where the owner states the limit. Do not quote a limit from memory.
5. Ask gently: one request at a time, keep the answer in a file, wait after a refusal. Never get around a limit with extra accounts.
6. Suggest a paid service only for something the free one could not do, and name that thing.
