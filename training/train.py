"""Trains Qwen3-0.6B on the made-up money notes and takes the exam before and after. Runs on a free Colab T4.

In a Colab cell:   !python3 make_data.py && python3 train.py
Reads train.jsonl and demo-exam.jsonl. Writes both answers and the adapter inside a new run directory.
"""
import json, os, time, tempfile
from pathlib import Path
import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

HERE = Path(__file__).resolve().parent
output = Path(os.environ["MONEY_RUN"]) if "MONEY_RUN" in os.environ else Path(tempfile.mkdtemp(dir=HERE, prefix="run-"))
if not output.is_dir() or any(output.iterdir()):
    raise ValueError("Use a new empty run directory")
print("Output:", output, flush=True)
adapter = str(output / "money-notes")
MODEL = os.environ.get("MODEL", "Qwen/Qwen3-0.6B")
ROWS = int(os.environ.get("ROWS", 6000))
SHOTS = "".join(json.loads(l)["prompt"] + json.loads(l)["completion"] + "\n\n" for l in (HERE / "train.jsonl").read_text(encoding="utf-8").splitlines()[:4])
started = time.time()
say = lambda *words: print(f"[{time.time() - started:.0f}s]", *words, flush=True)

tokenizer = AutoTokenizer.from_pretrained(MODEL, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).cuda()
notes = [json.loads(l)["note"] for l in (HERE / "demo-exam.jsonl").read_text(encoding="utf-8").splitlines()]


@torch.no_grad()
def exam(model, name, before=""):
    """Every note gets one try and no luck: the most likely answer, not a sampled one."""
    model.eval()
    begin = time.time()
    with open(output / f"answers-{name}.jsonl", "x", encoding="utf-8") as file:
        for i in range(0, len(notes), 15):
            part = notes[i:i + 15]
            batch = tokenizer([before + f"Money note: {n}\nRows:" for n in part], return_tensors="pt", padding=True).to("cuda")
            out = model.generate(**batch, max_new_tokens=260, do_sample=False, pad_token_id=tokenizer.pad_token_id)
            for note, text in zip(part, tokenizer.batch_decode(out[:, batch["input_ids"].shape[1]:], skip_special_tokens=True)):
                file.write(json.dumps({"note": note, "answer": text.split("\n\n")[0]}) + "\n")
    say(name, "exam took", round(time.time() - begin, 1), "s")


exam(model, "untrained", SHOTS)          # the untrained model gets four examples, or it does not know the format
trainer = SFTTrainer(
    model=model,
    processing_class=tokenizer,
    train_dataset=load_dataset("json", data_files=str(HERE / "train.jsonl"), split=f"train[:{ROWS}]"),
    peft_config=LoraConfig(r=16, lora_alpha=32, target_modules="all-linear", task_type="CAUSAL_LM"),
    args=SFTConfig(output_dir=adapter, num_train_epochs=2, per_device_train_batch_size=16, learning_rate=2e-4, warmup_steps=20, fp16=True, bf16=False,
                   max_length=512, logging_steps=50, save_strategy="no", report_to="none", seed=7),
)
trainer.train()
say("trained on", ROWS, "notes, peak memory", round(torch.cuda.max_memory_allocated() / 1e9, 1), "GB")
exam(trainer.model, "trained")
trainer.save_model(adapter)
