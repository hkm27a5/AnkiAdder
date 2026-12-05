# -*- coding: utf-8 -*-
import sys
import json
import urllib.request
sys.stdout.reconfigure(encoding="utf-8")

payload = {"action": "notesInfo", "version": 6, "params": {"notes": [1791826503495]}}
req = urllib.request.Request("http://localhost:8765", data=json.dumps(payload).encode("utf-8"))
res = json.loads(urllib.request.urlopen(req).read().decode("utf-8"))
for n in res["result"]:
    print("Model:", n["modelName"])
    for k, v in n["fields"].items():
        print(f"  {k}: {v['value']}")
