# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path.cwd() / "src"))

import modules.anki.markdown_parser as parser
from modules.anki.lang_object import French

draft = """# nul
-s, -le
- $adj.$ 无效的
- $adj.$ 极差的
- $pron.$ 没有人

# droit
-s, -e
- $adj.$ 直的
- $adj.$ 正直的
- $adj.$ 右侧的
- $adv.$ 笔直地

# triste
-s, -
- $adj.$ 悲伤的，难过的

# autrui
- $pron.$ 别人，他人

# exiger
exige, exigeai, exigerai, exige, exigé
- $vt.$ 要求，强求

# plaire
plais/plaisons/plaisent, plus, plairai, plaise/plaisions/plaisent, plu
- $vi.$ *plaire à* 讨人喜欢
- $ref.v.$ *se plaire à* 喜欢做某事

# presque
- $adv.$ 几乎，差不多

# capable
-s, -
- $adj.$ 有能力的
- $adj.$ *capable de* 能够……的

# craindre
crains/craignons/craignent, craignis, craindrai, craigne/craignions/craignent, craint
- $vt.$ 害怕，恐惧
- $vt.$ 担心

# ignorer
ignore, ignorai, ignorerai, ignore, ignoré
- $vt.$ 不知道
- $vt.$ 忽视，不理睬

# surpris
-, -e
- $adj.$ 感到惊讶的，吃惊的

# le cœur
le, -s
- 心脏
- 内心

# le désir
le, -s
- 愿望，欲望

# le reste
le, -s
- 其余部分，剩下的

# proposer
propose, proposai, proposerai, propose, proposé
- $vt.$ 提议，建议
- $vt.$ *proposer à qn. de faire* 建议某人做

# renoncer
renonce, renonçai, renoncerai, renonce, renoncé
- $vi.$ 放弃

# détaillé
-s, -e
- $adj.$ 详细的，详尽的

# quiconque
- $pron.$ 任何人，无论谁

# exhaustif
-s, -ve
- $adj.$ 详尽的，彻底的

# incapable
-s, -
- $adj.$ 无能力的
- $adj.$ *incapable de* 不能……的

# regretter
regrette, regrettai, regretterai, regrette, regretté
- $vt.$ 遗憾，后悔
- $vt.$ 惋惜，怀念

# interdire
interdis/interdisons/interdisent, interdis, interdirai, interdise/interdisions/interdisent, interdit
- $vt.$ 禁止
- $vt.$ *interdire à qn. de faire* 禁止某人做

# la moitié
la, -s
- 一半，半数

# la couleur
la, -s
- 颜色，色彩

# le médecin
le, -s
- 医生

# conseiller
conseille, conseillai, conseillerai, conseille, conseillé
- $vt.$ 建议，劝告
- $vt.$ *conseiller à qn. de faire* 劝告某人做

# incroyable
-s, -
- $adj.$ 难以置信的

# abandonner
abandonne, abandonnai, abandonnerai, abandonne, abandonné
- $vt.$ 抛弃，遗弃
- $vt.$ 放弃

# renoncer à
- 放弃……

# le droit(n.)
le, -s
- 权利
- 法律，法学

# l'un l'autre
- $pron.$ 相互，彼此

# se proposer
- 打算，意图
- 自荐，毛遂自荐

# significatif
-s, -ve
- $adj.$ 有意义的，意味深长的
- $adj.$ 显著的，重大的

# se faire à qch.
- 习惯于，适应

# se souvenir de
- 记得，回忆起

# le souvenir(n.)
le, -s
- 回忆，记忆
- 纪念品

# le conseiller(n.)
le, -s, conseillère
- 顾问

# faire la sourde oreille
- 装聋作哑，充耳不闻

# lire dans le cœur de qn.
- 看穿某人的心思
"""

# Test in a mock file
test_file = Path("scratch/mock_fr_meaning.md")
# Read current fr_meaning.md
current_content = Path("meaning/fr_meaning.md").read_text(encoding="utf-8")
full_test_content = current_content + "\n" + draft
test_file.write_text(full_test_content, encoding="utf-8")

sections = [s.strip() for s in draft.split("\n# ") if s.strip()]
print(f"Total sections to add: {len(sections)}")

errors = []
for sec in sections:
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    header = lines[0].removeprefix("# ").strip()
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

    w = French(input_str)
    raw_list = parser.md_reader(lemma=w.lemma, file=test_file, modelName=w.modelName)
    if not w.modelName.endswith("expressions") and not w.modelName.endswith("invariable"):
        if len(raw_list) < 2:
            errors.append((header, w.modelName, "Missing inflection or meaning", raw_list))
    else:
        if len(raw_list) < 1:
            errors.append((header, w.modelName, "Missing meaning", raw_list))

print(f"Parse errors: {len(errors)}")
if errors:
    for e in errors:
        print("ERROR:", e)
else:
    print("ALL 39 SECTIONS VERIFIED PERFECTLY WITH 0 ERRORS!")
