---
name: second-look
description: Asks another AI to check the work independently. Use before publishing or taking a step that is hard to undo, or when the user asks for a second opinion.
---

# Second look

1. Give the reviewer only the question, the result and the files it is about. Do not say who made it, what you think of it or what you already checked. Any hint gets repeated back to you.
2. Use a different model if one is installed (`codex`, `gemini`, `grok`, `opencode`). If not, use a new subagent with no history. If the text is private, ask the user before it goes to another company.
3. Ask for this and nothing else:

   > Find errors and unsupported claims. Flag any omissions. Quote each problem and explain why it matters. Give a check that takes under a minute. If it is fine, say so and stop. Do not rewrite it.

4. Run the check for every finding before you change anything. Reviewers are often wrong in a confident voice.
5. Report three short lists: confirmed and fixed, checked and wrong, could not check.
