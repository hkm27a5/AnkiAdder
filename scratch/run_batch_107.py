# -*- coding: utf-8 -*-
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

fr_meaning_path = Path("meaning/fr_meaning.md")
fr_src_path = Path("meaning/fr_src.txt")
content = fr_meaning_path.read_text(encoding="utf-8")

pos = content.find("# 正文\n")
if pos == -1:
    print("Error: '# 正文' not found in fr_meaning.md")
    sys.exit(1)

after_cursor = content[pos + len("# 正文\n") :].strip()
sections = [s.strip() for s in after_cursor.split("\n# ") if s.strip()]

words_to_add = []

for sec in sections:
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    header = lines[0].removeprefix("# ").strip()
    if header == "正文":
        continue

    has_inf = len(lines) > 1 and not lines[1].startswith("- ")

    gender = ""
    if not has_inf:
        if " " in header or "'" in header or "..." in header:
            input_str = f"{header}, e"
        else:
            input_str = f"{header}, inv"
    else:
        if header.startswith(("le ", "la ", "l'", "les ")):
            input_str = header
            if header.startswith(("l'", "les ")):
                if len(lines) > 1 and lines[1].startswith("la"):
                    gender = "f"
                else:
                    gender = "m"
        else:
            input_str = header

    words_to_add.append((input_str, gender, header))

print(f"Total words to process: {len(words_to_add)}")
for i, (w, g, h) in enumerate(words_to_add, 1):
    g_str = f" [gender: {g}]" if g else ""
    sys.stdout.buffer.write(f"  {i:3d}. {w}{g_str}\n".encode("utf-8"))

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

current_word_idx = 0
word_sent = False
buffer = ""
success_count = 0
failed_words = []


def send(text):
    sys.stdout.write(f"\n--> [INPUT] {text}\n")
    sys.stdout.flush()
    proc.stdin.write(text + "\n")
    proc.stdin.flush()


while proc.poll() is None:
    char = proc.stdout.read(1)
    if not char:
        break
    sys.stdout.write(char)
    sys.stdout.flush()
    buffer += char

    if "推送成功喵！" in buffer:
        success_count += 1
        buffer = buffer.replace("推送成功喵！", "")

    if "推送失败" in buffer:
        w_curr = (
            words_to_add[current_word_idx][0]
            if current_word_idx < len(words_to_add)
            else "unknown"
        )
        if w_curr not in failed_words:
            failed_words.append(w_curr)
        buffer = buffer.replace("推送失败", "")

    if "未查找到指定释义" in buffer:
        w_curr = (
            words_to_add[current_word_idx][0]
            if current_word_idx < len(words_to_add)
            else "unknown"
        )
        if w_curr not in failed_words:
            failed_words.append(w_curr)
        buffer = buffer.replace("未查找到指定释义", "")

    if "请输入指定功能喵：" in buffer:
        buffer = ""
        if current_word_idx < len(words_to_add):
            send("1")
        else:
            send("q")

    elif "请输入单词喵：" in buffer:
        buffer = ""
        if word_sent:
            current_word_idx += 1
        if current_word_idx < len(words_to_add):
            w, g, h = words_to_add[current_word_idx]
            sys.stdout.write(
                f"\n========================================\n[START {current_word_idx + 1}/{len(words_to_add)}]: {w}\n========================================\n"
            )
            send(w)
            word_sent = True
        else:
            sys.stdout.write(
                f"\n========================================\n[FINISHED ALL {len(words_to_add)} WORDS]\n========================================\n"
            )
            send("q")
            word_sent = False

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

    elif "性判断失败，请重新输入喵：" in buffer:
        buffer = ""
        w, g, h = words_to_add[current_word_idx]
        sys.stdout.write(f"\n[GENDER INPUT FOR {w}]: {g}\n")
        send(g)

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
print(f"\nProcess finished with exit code {rc}")
print(
    f"Summary: Success: {success_count}/{len(words_to_add)}, Failed: {len(failed_words)}"
)
if failed_words:
    print("Failed words:", failed_words)

# Double check with AnkiConnect
payload = {
    "action": "findNotes",
    "version": 6,
    "params": {"query": "deck:语言学习::法语"},
}
req = urllib.request.Request(
    "http://localhost:8765", data=json.dumps(payload).encode("utf-8")
)
res = json.loads(urllib.request.urlopen(req).read().decode("utf-8"))
note_ids = res["result"]

payload2 = {"action": "notesInfo", "version": 6, "params": {"notes": note_ids}}
req2 = urllib.request.Request(
    "http://localhost:8765", data=json.dumps(payload2).encode("utf-8")
)
res2 = json.loads(urllib.request.urlopen(req2).read().decode("utf-8"))
existing_lemmas = set()
for n in res2["result"]:
    fields = n.get("fields", {})
    if "Lemma" in fields:
        val = fields["Lemma"]["value"].split("[sound:")[0].strip()
        existing_lemmas.add(val)

still_missing = []
for w, g, h in words_to_add:
    if h not in existing_lemmas and w not in existing_lemmas:
        still_missing.append(h)

print(
    f"\nDeck verification: {len(words_to_add) - len(still_missing)}/{len(words_to_add)} verified in Anki."
)
if not still_missing and rc == 0 and success_count == len(words_to_add):
    print(
        "\nALL 107 CARDS SUCCESSFULLY IMPORTED! Now updating cursor (# 正文) to the end of fr_meaning.md..."
    )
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
    print(f"Warning: {len(still_missing)} cards still missing. Cursor was NOT moved.")
