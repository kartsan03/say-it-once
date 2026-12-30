# 8. What went wrong

The lessons I paid for, short.

| What happened | Why | What I do now |
|---|---|---|
| I published that job openings fell 5% in a week. It was 1.3% | The AI's query was correct code and the wrong question: jobs that closed and opened again were counted as open the whole time | Before I publish a number, I get it a second way from a different table. If the two disagree, nobody sees either |
| Three agents took down the server they were working on | Each was fine alone. Nobody added up the memory | At most two heavy jobs at once, and a memory check before the third |
| A five-hour limit was gone in 23 minutes | Three huge chats, each re-reading itself on every message | Short chats, a note to hand over |
| An agent said the build passed. It had failed | The command cut the output to its last lines, and the error code got lost with the rest | "Done" means the command's own result, not its last lines |
| A share looked 104% too expensive | A hidden multiplier in the token | Ask for the units first |
| A connected tool was never used | Nothing told the model when to use it | One sentence: "call this before you answer" |
| The long file prompted 18 NOW.md write attempts in 32 jobs | It asked for a note after every session | Every rule says when it does not apply |

And one that went right. A media server kept stuttering on 4K films. The Wi-Fi was the easy thing to blame. The AI measured it, found it fast enough, and then watched the server while a film was playing. The TV app did not accept the film's format, so the server was converting every film on the fly and could not keep up. One setting in the app fixed it, for free.

The wrong job number and the "passed" build came from answers nobody had checked. Here the AI measured first.
