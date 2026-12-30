# 7. Train your own small model

For the curious, and for people with one narrow job that runs thousands of times. You need no graphics card of your own.

## First: you probably should not

Training teaches a **habit**, not facts. Try these in order and stop at the first one that works.

| Try | Good when | Cost |
|---|---|---|
| 1. A clear prompt with four examples | almost always | model usage |
| 2. Give it the document in the chat | it lacks facts | model usage |
| 3. A plain script | the rule can be written down | nothing |
| 4. Train a small model | the text is private, there is no internet, or there are thousands of items a day | an exam, made-up data and a training run |

I tested step 1 on the job below: Haiku with four examples got 60 of 60 notes right on the original exam. That left no room to improve this score. It can give you a model that runs on your own computer, where nobody else sees what you spend.

## The job

Turn a messy note into rows. Ukrainian, Russian and English, mixed currencies:

```text
"client finally paid, $1,250"           →  client, 1250 USD, today, got
"bus 2.60€, museum 15€, postcards 3€"   →  three rows in EUR, today, spent
```

## Do this

**1. Keep the exam separate.** I wrote 60 multilingual notes by hand for the original test. The public [exam](../training/exam.jsonl) and the three saved answer files keep the original row numbers as IDs. We removed all note text and the unscored `what` labels. You can compare the scored fields for every row, but you cannot rerun the original prompts.

**2. Make a fresh English example.** From the repository root, run

```bash
python3 training/make_data.py
```

The script generates 6,000 training notes, 300 practice notes and 60 separate notes in [demo-exam.jsonl](../training/demo-exam.jsonl). No prompt repeats across the three sets. All use the same generator, so this exercise measures familiar patterns. Write an independent exam before drawing conclusions about real notes.

**3. Try a big model first.** This optional step sends the synthetic exam to Claude Code and can use paid quota. Choose a new output filename for each run.

```bash
python3 training/ask_big_model.py haiku demo-haiku.jsonl
python3 training/score.py --demo demo-haiku.jsonl
```

**4. Train.** Open the [notebook in Google Colab](https://colab.research.google.com/github/kartsan03/say-it-once/blob/main/training/train_money_notes.ipynb), choose `Runtime -> Change runtime type -> T4 GPU` and run the cells in order. The notebook generates the data on the Colab VM. Use synthetic text there. For private inference run the model on your own computer.

The notebook trains a small adapter for [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) with LoRA. It scores only the two new files in a fresh run directory. These results belong to the English demo.

With the same dependencies and a compatible GPU, you can also run `python3 training/train.py` from the repository root after step 2. The script prints the run directory. Pass both answer paths from that directory to `python3 training/score.py --demo`.

**5. Check the original results.** The following table covers the historical multilingual exam. The T4 run took about 24 minutes including setup and evaluation. Both training and the number of prompt examples changed.

| Model | Setup | Exact notes right | Amounts | Currency | Day | Spent or got | Missing required fields |
|---|---|---|---|---|---|---|---|
| Claude Haiku | 4 examples, no training | **60 / 60** | 60 | 60 | 60 | 60 | 0 |
| Qwen3-0.6B (untrained) | 4 examples | 25 / 60 | 47 | 48 | 44 | 38 | 1 |
| Qwen3-0.6B (LoRA, 24 min T4) | 0 examples | **36 / 60** | 48 | 50 | 46 | 44 | 0 |

All 180 saved answers parsed as JSON. Untrained Qwen gave 260 for the 2.60 bus fare in row 51 and omitted `days_ago` and `type`. A note counts only if all rows match on amount, currency, day and direction, in any order.

After training, Qwen got 20 additional notes right and missed 9 it had previously solved. For example, the tram fare in row 49 changed from 440 to 4.4 PLN and the client payment in row 45 switched to `got`.

Here are some patterns the original model still missed after training.
- Multiplication (`"three beers at 5 euro each"`): it kept `5` instead of `15`.
- One currency for two things (`"spent 40 on groceries and 12 on wine, both euro"`): it logged the `40` in hryvnia.
- Transfers (row 50). It read `sent` as money received.
- Empty days (`"nothing today"`): it emitted a zero-amount row instead of `[]`.

To check the historical scores from the repository root, run

```bash
python3 training/score.py training/answers-haiku.jsonl training/answers-untrained.jsonl training/answers-trained.jsonl
```

## What goes wrong

- If the exam looks like the practice notes, you measure memory. I wrote mine separately, in a different style.
- The free T4 card does not properly support bf16, the number format the training library picks by default. The script sets fp16.
- Only the answer should count in training, never the question. The library does this by itself if your data has two fields, `prompt` and `completion`.
- A model can repeat what it saw. Do not train on private chats. Use made-up data if you can.
