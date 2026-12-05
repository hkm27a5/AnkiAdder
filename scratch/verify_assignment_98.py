# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "src"))

import modules.anki.markdown_parser as parser
from modules.anki.lang_object import French

# Draft of entries to append to fr_meaning.md
draft_entries = """# tôt
- $adv.$ 早

# laid
-s, -e
- $adj.$ 丑陋的

# d'abord
- $adv.$ 首先，起初

# ensuite
- $adv.$ 然后，接着

# en revanche
- $adv.$ 相反，却

# récemment
- $adv.$ 最近

# l'apprentissage
le, -s
- 学习，学徒期

# sous mes yeux
- 在我眼前

# voir clair
- 看清，明白

# clair
-s, -e
- $adj.$ 明亮的，晴朗的
- $adj.$ 清楚的，明白的

# bas
-, basse
- $adj.$ 低的，矮的
- $adv.$ 低声地，在下

# le bas(n.)
le, -
- 底部，下部
- 长袜

# coûter cher
- 昂贵，代价高昂

# frapper
frappe, frappai, frapperai, frappe, frappé
- $vt.$ 敲，打，击
- $vt.$ 击中，打动

# frapper dur
- 重重敲击，重打

# le vent
le, -s
- 风

# la chambre
la, -s
- 房间，卧室

# habiller
habille, habillai, habillerai, habille, habillé
- $vt.$ 给……穿衣服
- $ref.v.$ *s'habiller* 穿衣服

# habiller en
- 给……穿上……衣服，把……装扮成

# s'habiller en
- 穿着……衣服，装扮成

# traiter
traite, traitai, traiterai, traite, traité
- $vt.$ 对待
- $vt.$ 处理，加工
- $vt.$ 治疗
- $vi.$ *traiter de* 探讨，论述

# la note
la, -s
- 笔记，便条
- 账单
- 分数，成绩

# traiter qn en...
- 把某人当作……对待

# le long de
- $prep.$ 沿着，顺着

# faute de
- $prep.$ 由于缺乏

# afin de
- $prep.$ 为了

# inclure
inclus/incluons/incluent, inclus, inclurai, inclue/incluions/incluent, inclus
- $vt.$ 包含，包括

# plutôt
- $adv.$ 宁可，宁愿
- $adv.$ 相当，颇

# souvent
- $adv.$ 经常，常常

# mignon
-s, -ne
- $adj.$ 娇小的，可爱的

# offrir
offre/offrons/offrent, offris, offrirai, offre/offrions/offrent, offert
- $vt.$ 提供，赠送
- $ref.v.$ *s'offrir* 买给自己

# délicieux
-, délicieuse
- $adj.$ 美味的，可口的

# l'avenir
le, -s
- 未来，前途

# ailleurs
- $adv.$ 在别处，去别处

# n'importe où
- 随处，无论哪里

# n'importe
- 随便，无关紧要

# nulle part
- 哪里都不，无处

# quelque part
- 在某处，到某处

# partout
- $adv.$ 到处，处处

# le siècle
le, -s
- 世纪，时代

# dormir
dors/dormons/dorment, dormis, dormirai, dorme/dormions/dorment, dormi
- $vi.$ 睡觉

# sembler
semble, semblai, semblerai, semble, semblé
- $vi.$ 似乎，好像

# quelques-uns
-, quelques-unes
- $pron.$ 几个，某些人

# la bibliothèque
la, -s
- 图书馆
- 书架

# plusieurs
- $det.$ & $pron.$ 几个，若干

# à force de
- $prep.$ 由于不断，凭借

# souhaiter
souhaite, souhaitai, souhaiterai, souhaite, souhaité
- $vt.$ 希望，祝愿

# en forme
- $adj.$ 状态良好，精神饱满

# net
-s, -te
- $adj.$ 清楚的，明确的
- $adj.$ 净的

# apparent
-s, -e
- $adj.$ 明显的，显见的
- $adj.$ 表面的

# le chemin
le, -s
- 道路，路
- 途径

# en conclusion
- $adv.$ 总之，最后

# en dépit de
- $prep.$ [书面] 不管，尽管

# commander
commande, commandai, commanderai, commande, commandé
- $vt.$ 命令，指挥
- $vt.$ 订购，点菜

# aimer bien
- 挺喜欢，中意

# dessiner
dessine, dessinai, dessinerai, dessine, dessiné
- $vt.$ & $vi.$ 画，绘制
- $ref.v.$ *se dessiner* 显现，呈现

# avoir tort
- 错了，理亏

# après tout
- $adv.$ 毕竟，终究

# mettre l'accent sur
- 强调，着重于

# décidément
- $adv.$ 确实，果真

# insister
insiste, insistai, insisterai, insiste, insisté
- $vi.$ 坚持，执意
- $vi.$ *insister sur* 强调

# l'esprit
le, -s
- 精神，心灵
- 头脑，才智

# prévoir
prévois/prévoyons/prévoient, prévis, prévoirai, prévoie/prévoyions/prévoient, prévu
- $vt.$ 预见，预料
- $vt.$ 预备，规划

# la connaissance
la, -s
- 认识，了解
- 知识
- 熟人

# le nombre
le, -s
- 数，数字
- 数量

# la faim
la, -
- 饥饿

# réel
-s, -le
- $adj.$ 真实的，现实的

# séparer
sépare, séparai, séparerai, sépare, séparé
- $vt.$ 分开，隔离
- $ref.v.$ *se séparer* 分开，分手

# tout de suite
- 立即，马上

# retenir
retiens/retenons/retiennent, retins, retiendrai, retienne/retenions/retiennent, retenu
- $vt.$ 记住
- $vt.$ 扣留，挽留
- $vt.$ 预订

# il y a
- 有
- 距今，……以前

# sombre
-s, -
- $adj.$ 昏暗的，阴沉的

# propre
-s, -
- $adj.$ 干净的
- $adj.$ 自己的，特有的

# ancien
-s, -ne
- $adj.$ 古老的
- $adj.$ 前任的，以前的

# agir
agis, agis, agirai, agisse, agi
- $vi.$ 行动，起作用

# gros
-, grosse
- $adj.$ 大的，粗的
- $adj.$ 胖的

# il s'agit de
- 涉及，事关

# haut
-s, -e
- $adj.$ 高的
- $adv.$ 高声地，在高处

# le haut(n.)
le, -s
- 顶部，上方

# profond
-s, -e
- $adj.$ 深的，深邃的

# humain
-s, -e
- $adj.$ 人的，人类的
- $adj.$ 人道的，有人情味的

# l'humain(n.)
le, -s
- 人，人类

# général
-aux, -e
- $adj.$ 总的，普遍的

# le général(n.)
le, -aux
- 将军

# dernier
-s, dernière
- $adj.$ 最后的，最近的

# le dernier(n.)
le, -s, dernière
- 最后的人，最后的物

# doux
-, douce
- $adj.$ 甜的
- $adj.$ 温和的，柔和的

# blanc
-s, blanche
- $adj.$ 白色的

# le blanc(n.)
le, -s
- 白色
- 空白

# le monde
le, -s
- 世界
- 人，人们

# long
-s, longue
- $adj.$ 长的，长久的

# plein
-s, -e
- $adj.$ 满的，充满的

# seul
-s, -e
- $adj.$ 单独的，孤独的
- $adj.$ 唯一的

# jeune
-s, -
- $adj.$ 年轻的

# le jeune(n.)
le, -s, -
- 青年，年轻人

# d'ailleurs
- $adv.$ 此外，况且

# certain
-s, -e
- $det.$ 某些，某个
- $adj.$ 确定的，肯定的

# en fin de compte
- 归根结底，说到底

# quotidien
-s, -ne
- $adj.$ 每日的，日常的

# le quotidien(n.)
le, -s
- 日常生活
- 日报

# le but
le, -s
- 目标，目的
- 球门，进球

# être en train de
- 正在……

# moyen
-s, -ne
- $adj.$ 中等的，平均的

# le moyen(n.)
le, -s
- 方法，手段

# par le moyen de
- $prep.$ 借助于，通过
"""

# Test parsing with a temporary test file
temp_file = Path("scratch/test_meaning_98.md")
temp_file.parent.mkdir(exist_ok=True)
full_text = "# 正文\n" + draft_entries
temp_file.write_text(full_text, encoding="utf-8")

sections = [s.strip() for s in draft_entries.split("\n# ") if s.strip()]
print(f"Total sections: {len(sections)}")

errors = []
for sec in sections:
    lines = [line.strip() for line in sec.splitlines() if line.strip()]
    header = lines[0].removeprefix("# ").strip()
    # Determine input mode for main.py
    # 1. noun: starts with le, la, l', les
    # 2. inv: ends with , inv
    # 3. expr: ends with , e
    # 4. variable: other
    input_str = header
    if header.startswith(("le ", "la ", "l'", "les ")):
        input_str = header
    elif len(lines) > 1 and lines[1].startswith("- "):
        # No inflection line -> either inv or expr
        if " " in header or "'" in header or "..." in header:
            input_str = f"{header}, e"
        else:
            input_str = f"{header}, inv"
    
    w = French(input_str)
    # Check md_reader
    raw_list = parser.md_reader(lemma=w.lemma, file=temp_file, modelName=w.modelName)
    if not w.modelName.endswith("expressions") and not w.modelName.endswith("invariable"):
        if len(raw_list) < 2:
            errors.append((header, w.modelName, "Failed to get inflection and meaning", raw_list))
    else:
        if len(raw_list) < 1:
            errors.append((header, w.modelName, "Failed to get meaning", raw_list))

print(f"Parse errors: {len(errors)}")
if errors:
    for e in errors:
        print("ERROR:", e)
else:
    print("ALL SECTIONS SUCCESSFULLY PARSED WITH 0 ERRORS!")
