"""Writes conversations.json: made-up chats of a made-up person, in the shape of a ChatGPT export."""
import json, os
CHATS = [
 ("Cover letter", ["write a cover letter for a junior data analyst job in Lviv", "too formal, make it shorter", "are you sure this company has an office there?"]),
 ("Trip to Krakow", ["plan 3 days in Krakow for two, 200 euro", "which one is better, the salt mine or the zoo?", "are you sure the museum is open on Monday"]),
 ("Excel", ["formula to sum only the rows where column B says paid", "i dont understand what this does", "explain it simply", "double check it with an empty row"]),
 ("Instagram post", ["write a post about my ceramics workshop", "sounds like AI", "no emojis please", "shorter"]),
 ("Washing machine", ["washing machine shows E20, what do i do", "in simple words please", "should i call a repairman or buy a new one?"]),
 ("Ceramics site", ["make a landing page for my workshop", "why did you change the photo", "put it back", "don't touch the header", "what's left?"]),
 ("Ceramics site 2", ["continue where we stopped with the site", "as i said, the header stays", "status?"]),
 ("Newsletter", ["write an email to my clients about the december sale", "sounds too formal and generic", "make it shorter", "from now on always write prices in hryvnias"]),
 ("English", ["fix the grammar in this text", "i just told you to keep my words", "not my style"]),
 ("Loan", ["is it better to pay the loan early or save", "should i do it this month", "are you sure about the fee?", "explain it in plain english"]),
 ("Workshop prices", ["how much should i charge for a 2 hour class", "what would you recommend", "i already told you the equipment costs 9000", "double-check the sum"]),
]
data = []
for number, (title, texts) in enumerate(CHATS):
    start = 1764576000 + number * 86400
    data.append({"id": f"sample-{number}", "title": title, "create_time": start,
                 "mapping": {f"m{i}": {"message": {"author": {"role": "user"}, "create_time": start + i * 60, "content": {"parts": [t]}}} for i, t in enumerate(texts)}})
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "conversations.json"), "w") as file:
    json.dump(data, file, indent=1)
