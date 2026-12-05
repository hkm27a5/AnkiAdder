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

print(f"=== TOTAL SECTIONS: {len(sections)} ===\n")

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
    
    inf = raw_list[0] if (not w.modelName.endswith("expressions") and not w.modelName.endswith("invariable")) else ""
    
    issues = []
    if inf:
        if w.modelName == "Français nouns":
            if "," not in inf:
                issues.append(f"Noun inflection missing comma: '{inf}'")
        elif w.modelName == "Français variable":
            if inf in ["le", "la", "l'", "les"]:
                issues.append(f"Variable inflection is article: '{inf}'")
    
    if issues or "certains" in header or "bas" in header or "tort" in header or "faim" in header:
        print(f"[{i}] Header: {header} | Model: {w.modelName} | Inf: '{inf}' | Issues: {issues}")
