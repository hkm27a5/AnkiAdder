# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path.cwd() / "src"))

import modules.anki.markdown_parser as parser
from modules.anki.lang_object import French

fr_meaning_path = Path("meaning/fr_meaning.md")
content = fr_meaning_path.read_text(encoding="utf-8")

pos = content.find("# 正文\n")
if pos == -1:
    print("ERROR: '# 正文' not found!")
    sys.exit(1)
if pos != 0:
    print(f"WARNING: '# 正文' is not at the start of the file (pos={pos})")

after_cursor = content[pos + len("# 正文\n"):].strip()
sections = [s.strip() for s in after_cursor.split("\n# ") if s.strip()]

print(f"Total sections after # 正文: {len(sections)}")

headers = []
errors = []

for idx, sec in enumerate(sections, 1):
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    header = lines[0].removeprefix("# ").strip()
    headers.append(header)
    
    has_inf = len(lines) > 1 and not lines[1].startswith("- ")
    
    if not has_inf:
        if " " in header or "'" in header or "..." in header:
            input_str = f"{header}, e"
        else:
            input_str = f"{header}, inv"
    else:
        if header.startswith(("le ", "la ", "l'", "les ")):
            input_str = header
        else:
            input_str = header

    w = French(input_str)
    raw_list = parser.md_reader(lemma=w.lemma, file=fr_meaning_path, modelName=w.modelName)
    
    if not w.modelName.endswith("expressions") and not w.modelName.endswith("invariable"):
        if len(raw_list) < 2:
            errors.append((idx, header, w.modelName, "Missing inflection or meaning", raw_list))
    else:
        if len(raw_list) < 1:
            errors.append((idx, header, w.modelName, "Missing meaning", raw_list))

print(f"Actual parse errors on fr_meaning.md: {len(errors)}")
if errors:
    for e in errors:
        print("ERROR:", e)
else:
    print("SUCCESS: All entries parse with 0 errors!")

# Verify shortest encoding principle for prefix collisions
prefix_collisions = []
for i in range(len(headers)):
    for j in range(i + 1, len(headers)):
        h1 = headers[i]
        h2 = headers[j]
        # If h2 is a prefix of h1, but appeared AFTER h1, that's a collision!
        if h1.startswith(h2) and h1 != h2:
            prefix_collisions.append((f"Longer '{h1}' is before shorter '{h2}'!"))

if prefix_collisions:
    print(f"PREFIX COLLISION ERRORS: {prefix_collisions}")
else:
    print("SHORTEST ENCODING PRINCIPLE VERIFIED: 0 prefix collisions! All short lemmas strictly precede longer matching lemmas!")
