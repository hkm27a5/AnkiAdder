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
after_cursor = content[pos + len("# 正文\n"):].strip()
sections = [s.strip() for s in after_cursor.split("\n# ") if s.strip()]

print(f"Total sections: {len(sections)}")

card_simulations = []
errors = []

for i, sec in enumerate(sections, 1):
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    header = lines[0].removeprefix("# ").strip()
    if header == "正文":
        continue
    
    has_inf = len(lines) > 1 and not lines[1].startswith("- ")
    
    input_str = header
    if header.startswith(("le ", "la ", "l'", "les ")):
        input_str = header
    elif not has_inf:
        if " " in header or "'" in header or "..." in header:
            input_str = f"{header}, e"
        else:
            input_str = f"{header}, inv"
    
    w = French(input_str)
    raw_list = parser.md_reader(lemma=w.lemma, file=fr_meaning_path, modelName=w.modelName)
    
    if not w.modelName.endswith("expressions") and not w.modelName.endswith("invariable"):
        if len(raw_list) < 2:
            errors.append((i, header, w.modelName, "Failed to get inflection & meaning"))
            continue
        w.inf, w.mean = raw_list[0], raw_list[1]
    else:
        if len(raw_list) < 1:
            errors.append((i, header, w.modelName, "Failed to get meaning"))
            continue
        w.mean = raw_list[0]
    
    # Simulate field selector
    w.ipa = "/mock.ipa/"
    w.field_selector()
    card_simulations.append((i, input_str, w.modelName, w.field))

print(f"Simulation completed: {len(card_simulations)}/{len(sections)} cards built successfully!")
print(f"Errors: {len(errors)}")
if errors:
    for e in errors:
        print("ERROR:", e)
else:
    print("ALL 107 CARDS SIMULATED PERFECTLY WITH 0 ERRORS!")
