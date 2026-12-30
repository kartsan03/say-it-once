---
name: say-it-once
description: Finds what the user keeps repeating to AI in their past chats and turns it into a short rules file. Use when they ask what they repeat, want a CLAUDE.md or AGENTS.md made from their own history, or complain that they keep telling you the same thing.
---

# Say it once

1. Run `python3 "${CLAUDE_SKILL_DIR}/../../say_it_once.py"`. It reads the chat logs on this computer and sends nothing anywhere. If the user has an export from ChatGPT or Claude, add its path.
2. Show the three habits that appear in the most chats, each with one of the user's own sentences as proof.
3. Propose at most five rules, only for habits that were found. Keep the file short: in our test the same length rule cut answers to 44 words on its own and to 84 inside a seven-rule file.
4. Write each rule in the user's own words with a short reason. A rule that could apply to a small job by accident needs a limit, such as "only when work continues in another chat".
5. If CLAUDE.md or AGENTS.md exists, read it first, show what you would add or remove, and wait for a yes. Never overwrite it.
6. Repeated openings, such as the same request every Monday, become a skill or a saved prompt and not a rule.
