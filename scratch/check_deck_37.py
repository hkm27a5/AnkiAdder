# -*- coding: utf-8 -*-
import sys
import json
import urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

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

src_path = Path("meaning/fr_src.txt")
lines = [l.strip() for l in src_path.read_text(encoding="utf-8").splitlines() if l.strip()]

duplicates = []
for l in lines:
    variants = [l, f"le {l}", f"la {l}", f"l'{l}", f"{l}(n.)", f"le {l}(n.)", f"la {l}(n.)"]
    found = [v for v in variants if v in existing_lemmas]
    if found:
        duplicates.append((l, found))

print(f"Total notes in deck: {len(existing_lemmas)}")
print("Duplicates found in deck:", duplicates)
