# -*- coding: utf-8 -*-
import sys
import json
import urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

src_path = Path("meaning/fr_src.txt")
words = [l.strip() for l in src_path.read_text(encoding="utf-8").splitlines() if l.strip()]

duplicates = []
for w in words:
    # Query Anki
    query = f'deck:语言学习::法语 (Lemma:"{w}" or Lemma:"le {w}" or Lemma:"la {w}")'
    payload = {"action": "findNotes", "version": 6, "params": {"query": query}}
    req = urllib.request.Request("http://localhost:8765", data=json.dumps(payload).encode("utf-8"))
    res = json.loads(urllib.request.urlopen(req, timeout=3).read())["result"]
    if res:
        duplicates.append((w, res))

print(f"Checked {len(words)} words. Duplicates found: {duplicates}")
