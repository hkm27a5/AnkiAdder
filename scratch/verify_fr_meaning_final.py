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
if pos != 0:
    print(f"ERROR: '# 正文' is not at the start of the file (pos={pos})")
    sys.exit(1)

after_cursor = content[pos + len("# 正文\n"):].strip()
sections = [s.strip() for s in after_cursor.split("\n# ") if s.strip()]

print(f"Total sections after # 正文: {len(sections)}")
assert len(sections) == 46, f"Expected 46 sections, got {len(sections)}"

# 1. Check POS tags integrity
assert "$adj.$" in content, "Missing $adj.$!"
assert "$vt.$" in content, "Missing $vt.$!"
assert "$vi.$" in content, "Missing $vi.$!"
assert "$ref.v.$" in content, "Missing $ref.v.$!"
assert "$pron.$" in content, "Missing $pron.$!"
assert "$adv.$" in content, "Missing $adv.$!"

# 2. Check specific verb / phrase collocations
assert "*se proposer de faire*" in content and "*se proposer pour*" in content, "se proposer collocations missing!"
assert "*se souvenir de*" in content and "*se souvenir que*" in content, "se souvenir collocations missing!"
assert "*exiger qch. de qn.*" in content and "*exiger de faire*" in content, "exiger collocations missing!"
assert "*craindre pour*" in content and "*craindre de faire*" in content, "craindre collocations missing!"
assert "*regretter de faire*" in content, "regretter collocations missing!"
assert "*surpris de*" in content, "surpris collocations missing!"
assert "*triste de*" in content, "triste collocations missing!"
assert "*s'abandonner à*" in content, "abandonner collocations missing!"
assert "*faire la sourde oreille à*" in content, "faire la sourde oreille collocations missing!"
assert "*le désir de faire*" in content, "le désir collocations missing!"
assert "*avoir le droit de faire*" in content, "le droit(n.) collocations missing!"

# 3. Check Shortest Encoding Principle (lengths of new 39 headers)
new_headers = []
for sec in sections[7:]:
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    header = lines[0].removeprefix("# ").strip()
    new_headers.append(header)

print(f"New headers count: {len(new_headers)}")
assert len(new_headers) == 39

for i in range(len(new_headers) - 1):
    h1 = new_headers[i]
    h2 = new_headers[i+1]
    assert len(h1) <= len(h2), f"Length ordering violation: {h1} ({len(h1)}) > {h2} ({len(h2)})"

# Check prefix collision safety specifically:
assert new_headers.index("renoncer") < new_headers.index("renoncer à")
assert new_headers.index("proposer") < new_headers.index("se proposer")
assert new_headers.index("droit") < new_headers.index("le droit(n.)")
assert new_headers.index("conseiller") < new_headers.index("le conseiller(n.)")
assert new_headers.index("le cœur") < new_headers.index("lire dans le cœur de qn.")
assert new_headers.index("se faire à qch.") < new_headers.index("faire la sourde oreille")

# 4. Check parser and lang_object for all 46 entries
errors = []
for idx, sec in enumerate(sections, 1):
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    header = lines[0].removeprefix("# ").strip()
    has_inf = len(lines) > 1 and not lines[1].startswith("- ")
    
    if not has_inf:
        if " " in header or "'" in header or "..." in header:
            input_str = f"{header}, e"
        else:
            input_str = f"{header}, inv"
    else:
        input_str = header
        
    try:
        w = French(input_str)
        raw_list = parser.md_reader(lemma=w.lemma, file=fr_meaning_path, modelName=w.modelName)
        
        if not w.modelName.endswith("expressions") and not w.modelName.endswith("invariable"):
            if len(raw_list) < 2:
                errors.append((idx, header, w.modelName, "Missing inflection or meaning", raw_list))
        else:
            if len(raw_list) < 1:
                errors.append((idx, header, w.modelName, "Missing meaning", raw_list))
    except Exception as exc:
        errors.append((idx, header, "EXCEPTION", str(exc)))

print(f"Checked all {len(sections)} sections: {len(errors)} errors found.")
if errors:
    for e in errors:
        print("ERROR:", e)
    sys.exit(1)

print("SUCCESS: ALL 46 SECTIONS VALIDATED WITH 0 ERRORS!")
