from pathlib import Path
import importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("say_it_once", os.path.join(ROOT, "say_it_once.py")); tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
HABITS = json.loads(Path(ROOT, "habits.json").read_text(encoding="utf-8")); SAMPLE = os.path.join(ROOT, "sample", "conversations.json")
HITS = {
 "check": [
  "Are you sure?",
  "recheck pls",
  "did you really test",
  "verify everything"
 ],
 "short": [
  "make it shorter",
  "be brief"
 ],
 "simple": [
  "i dont understand this",
  "explain it simply"
 ],
 "voice": [
  "sounds like AI",
  "no emojis"
 ],
 "ask": [
  "why did you delete it",
  "put it back"
 ],
 "status": [
  "progress ?",
  "what's left",
  "status"
 ],
 "resume": [
  "continue where we stopped",
  "as i said"
 ],
 "options": [
  "what would you recommend",
  "is it worth it"
 ],
 "others": [
  "ask gemini",
  "second opinion"
 ],
 "standing": [
  "from now on use euros",
  "never mention this"
 ]
}
MISSES = {
 "check": [
  "pay by check",
  "unchecked"
 ],
 "status": [
  "the project is done by monday and paid",
  "they finished on time"
 ],
 "short": [
  "shorten the dress"
 ],
 "standing": [
  "she never used it"
 ],
 "others": [
  "claude code is installed"
 ],
 "options": [
  "he should know"
 ]
}


class Tool(unittest.TestCase):
    def test_phrases_hit_and_miss(self):
        for habit in HABITS:
            words = tool.pattern(habit)
            for text in HITS[habit["id"]]: self.assertTrue(words.search(text), (habit["id"], text))
            for text in MISSES.get(habit["id"], []): self.assertFalse(words.search(text), (habit["id"], text))

    def test_what_a_person_did_not_type_is_left_out(self):
        self.assertEqual(tool.clean("<system-reminder>are you sure</system-reminder>"), "")
        self.assertEqual(tool.clean("fix it\n> are you sure\n```\nare you sure\n```"), "fix it")
        self.assertEqual(tool.clean('see <pasted_content id="1">are you sure</pasted_content> ok'), "see ok")
        self.assertEqual(tool.clean("<command-name>/recipe</command-name>\n<command-args>are you sure</command-args>"), "/recipe are you sure")
        self.assertEqual(tool.clean("x" * 1501), "")

    def test_logs(self):
        rows = [{"type": "user", "timestamp": "2026-01-02T00:00:00Z", "entrypoint": "cli", "message": {"content": "are you sure"}},
                {"type": "user", "timestamp": "2026-01-02T00:00:00Z", "entrypoint": "sdk-cli", "message": {"content": "written by a script"}},
                {"type": "user", "timestamp": "2026-01-02T00:00:00Z", "origin": {"kind": "peer"}, "message": {"content": "written by an agent"}},
                {"type": "user", "timestamp": "2026-01-02T00:00:00Z", "message": {"content": [{"type": "tool_result", "content": "output"}]}},
                {"type": "event_msg", "timestamp": "2026-01-03T00:00:00Z", "payload": {"type": "user_message", "message": "from codex"}}]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "a.jsonl")
            with open(path, "w") as file: file.write("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\nnot json\n")
            self.assertEqual([m[1:] for m in tool.read([path])], [("2026-01-02", "are you sure"), ("2026-01-03", "from codex")])

    def test_zip_with_numbered_files_and_claude_shape(self):
        claude = [{"uuid": "c1", "chat_messages": [{"sender": "human", "created_at": "2026-02-01T10:00:00Z", "text": "too long"}, {"sender": "assistant", "text": "no"}]}]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "export.zip")
            with zipfile.ZipFile(path, "w") as box:
                box.write(SAMPLE, "conversations-000.json"); box.writestr("data/conversations-001.json", json.dumps(claude)); box.writestr("user.json", "{}")
            rows = list(tool.read([path])); self.assertEqual(rows[-1], ("c1", "2026-02-01", "too long")); self.assertGreater(len(rows), 30)

    def test_a_resumed_chat_is_not_counted_twice(self):
        text = "are you sure about the opening hours"
        self.assertEqual(tool.analyse([("a", "2026-01-01", text), ("b", "2026-01-01", text)], HABITS)["messages"], 1)

    def test_no_quotes_prints_none_and_rules_never_overwrite(self):
        run = lambda *a: subprocess.run([sys.executable, os.path.join(ROOT, "say_it_once.py"), "--sample", *a], capture_output=True, text=True)
        self.assertIn("salt mine", run().stdout)
        for shape in ([], ["--json"]): self.assertNotIn("salt mine", run("--no-quotes", *shape).stdout)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "rules.md"); self.assertEqual(run("--rules", path).returncode, 0); self.assertNotEqual(run("--rules", path).returncode, 0)
            self.assertIn("How to work with me", Path(path).read_text())

    def test_page_is_built_and_agrees_with_the_script(self):
        before = Path(ROOT, "index.html").read_text(encoding="utf-8")
        subprocess.run([sys.executable, os.path.join(ROOT, "build_page.py")], check=True)
        self.assertEqual(Path(ROOT, "index.html").read_text(encoding="utf-8"), before, "run build_page.py")
        if not shutil.which("node"): self.skipTest("no node")
        script = before.rsplit("<script>", 1)[1].split("</script>")[0].split("async function unzip")[0]
        stub = "const T={habits:%s,sample:''};const document={getElementById:i=>({textContent:T[i]})};" % json.dumps(json.dumps(HABITS))
        code = stub + script + "const r=analyse(messages(JSON.parse(require('fs').readFileSync(process.argv[1],'utf8'))));console.log(JSON.stringify({m:r.messages,h:r.habits.map(h=>[h.id,h.times,h.chats]).sort()}))"
        page = json.loads(subprocess.run(["node", "-e", code, SAMPLE], capture_output=True, text=True, check=True).stdout)
        mine = tool.analyse(tool.read([SAMPLE]), HABITS)
        self.assertEqual(page, {"m": mine["messages"], "h": sorted([h["id"], h["times"], h["chats"]] for h in mine["habits"])})


if __name__ == "__main__":
    unittest.main()
