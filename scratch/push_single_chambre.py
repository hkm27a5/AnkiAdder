# -*- coding: utf-8 -*-
import subprocess
import sys
import os
import json
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

fr_meaning_path = Path("meaning/fr_meaning.md")
fr_src_path = Path("meaning/fr_src.txt")

env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"
env["PYTHONPATH"] = "src"

proc = subprocess.Popen(
    [sys.executable, "-u", "src/project/main.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
    errors="replace",
    env=env,
    bufsize=0,
)

def send(text):
    sys.stdout.write(f"\n--> [INPUT] {text}\n")
    sys.stdout.flush()
    proc.stdin.write(text + "\n")
    proc.stdin.flush()

buffer = ""
word_sent = False
success = False

while proc.poll() is None:
    char = proc.stdout.read(1)
    if not char:
        break
    sys.stdout.write(char)
    sys.stdout.flush()
    buffer += char

    if "推送成功喵！" in buffer:
        success = True
        buffer = buffer.replace("推送成功喵！", "")

    if "请输入指定功能喵：" in buffer:
        buffer = ""
        if not word_sent:
            send("1")
        else:
            send("q")

    elif "请输入单词喵：" in buffer:
        buffer = ""
        if not word_sent:
            sys.stdout.write("\n========================================\n[START]: la chambre\n========================================\n")
            send("la chambre")
            word_sent = True
        else:
            send("q")

    elif "请输入语言喵：" in buffer:
        buffer = ""
        send("fr")

    elif "是否要作参数微调[y/N]：" in buffer:
        buffer = ""
        send("N")

    elif "是否返回空值？(y/N)" in buffer:
        buffer = ""
        send("Y")

    elif "音标查找失败，是否自行输入？[Y/n]" in buffer:
        buffer = ""
        send("n")

    elif "卡组已就位，是否组装喵？[Y/n]" in buffer:
        buffer = ""
        send("Y")

    elif "组装成功喵，是否开始推送？[y/N]" in buffer:
        buffer = ""
        send("Y")

    elif "按回车键继续喵..." in buffer:
        buffer = ""
        send("")

proc.wait()
rc = proc.returncode
print(f"\nProcess finished with exit code {rc}, success={success}")

# Check with AnkiConnect for all 107
payload = {
    "action": "findNotes",
    "version": 6,
    "params": {"query": "deck:语言学习::法语"}
}
req = urllib.request.Request("http://localhost:8765", data=json.dumps(payload).encode("utf-8"))
res = json.loads(urllib.request.urlopen(req).read().decode("utf-8"))
note_ids = res["result"]

payload2 = {
    "action": "notesInfo",
    "version": 6,
    "params": {"notes": note_ids}
}
req2 = urllib.request.Request("http://localhost:8765", data=json.dumps(payload2).encode("utf-8"))
res2 = json.loads(urllib.request.urlopen(req2).read().decode("utf-8"))
existing_lemmas = set()
for n in res2["result"]:
    fields = n.get("fields", {})
    if "Lemma" in fields:
        val = fields["Lemma"]["value"].split("[sound:")[0].strip()
        existing_lemmas.add(val)

# Check all 107 words
content = fr_meaning_path.read_text(encoding="utf-8")
pos = content.find("# 正文\n")
after_cursor = content[pos + len("# 正文\n"):].strip()
sections = [s.strip() for s in after_cursor.split("\n# ") if s.strip()]

all_headers = []
for sec in sections:
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    h = lines[0].removeprefix("# ").strip()
    if h != "正文":
        all_headers.append(h)

still_missing = [h for h in all_headers if h not in existing_lemmas]
print(f"\nAll 107 words check: {len(all_headers) - len(still_missing)}/{len(all_headers)} verified in Anki.")

if not still_missing and success:
    print("\nALL 107 CARDS VERIFIED IN ANKI! Now moving cursor (# 正文) to the end of fr_meaning.md...")
    raw_lines = fr_meaning_path.read_text(encoding="utf-8").splitlines()
    new_lines = [line for line in raw_lines if line.strip() != "# 正文"]
    new_lines.append("# 正文")
    new_content = "\n".join(new_lines) + "\n"
    fr_meaning_path.write_text(new_content, encoding="utf-8")
    print("Cursor moved to the end of fr_meaning.md successfully!")
    # Clear fr_src.txt
    fr_src_path.write_text("", encoding="utf-8")
    print("Cleaned fr_src.txt!")
else:
    print(f"Warning: {len(still_missing)} cards still missing: {still_missing}")
