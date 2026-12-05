# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

src_path = Path("meaning/fr_src.txt")
lines = [l.strip() for l in src_path.read_text(encoding="utf-8").splitlines() if l.strip()]

print(f"Total lines in fr_src.txt: {len(lines)}")
for i, l in enumerate(lines, 1):
    print(f"{i:2d}. {l}")
