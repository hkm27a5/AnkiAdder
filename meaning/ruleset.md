# EririToolset 词典与导入规范文档

本规范由英梨梨确立，记录了 `EririToolset` 在词典赋值层（`*_meaning.md`）整理、词条编纂、屈折标注以及 Anki 处理层的全套标准，供后续维护与处理严格遵循。

---

## 目录
1. [双层架构与游标时序](#1-双层架构与游标时序)
2. [词头命名、词性分立与最短编码原则](#2-词头命名与词性分立原则)
3. [名词屈折规范](#3-名词屈折规范)
4. [形容词屈折规范](#4-形容词屈折规范)
5. [动词屈折式标准](#5-动词屈折式标准)
6. [自反动词处理准则](#6-自反动词处理准则)
7. [不可变词、短语与释义规范](#7-不可变词短语与释义规范)
8. [德语词条特化规则](#8-德语词条特化规则)

---

# 1 总论
一个完整的词表录入和 Anki 推送过程可以分成以下四步：
1. **原始词表**：依据语言不同，分为 `fr_src.txt`、`de_src.txt` 等，由用户人工整理并动态添加，对于智能体来说此文件是只读的。
2. **赋值层**：依据语言不同，分为 `fr_meaning.md`、`de_meaning.md` 等，AI 智能体需要对词表中的条目通过浏览器智能体查询详细的屈折、义项等，并形成结构化条目，附加到对应文件的末尾处。用户偶尔也会直接向里面添加结构化条目，此时不用理会，直接添加到文件末尾即可。在此过程中，`# 正文` 这一游标严禁移动，仅用户可根据自身需求动态移动游标。
3. **处理层**：当用户确认无误并下达“开始处理”的指令后，智能体应启动 `./src/project/main.py` 逐词读入、生成卡片并由脚本自动推送至 Anki。
4. **关闭脚本**：任务完成后，先关闭脚本文件，再将 `# 正文` 游标移至当前文末。

> [!warning] 注意
> 1. `meaning.md` 中有一个 `# 正文` 标题，该标题被设计为游标，只有该标题之后的内容才会被脚本读取。
> 2. 在赋值层将结构化词条写入 `meaning.md` 时，`# 正文` 必须固定在当前位置，严禁移动。
> 3. 只有在用户发出“开始处理”指令后，脚本才会逐条导入 Anki；只有在全部导入完成并关闭脚本时，才触发将 `# 正文` 游标移至文末的操作。

---
# 2 法语

## 2.1 词头命名

- **名词**：标题中**必须包含定冠词**：
	- `# le ...`, `# la ...`, `# l'...`, `# les ...`
- **变位词类（动词、形容词）**：使用原形/阳性单数形式：
	- 动词：`# aimer`, `# finir`, `# prendre`
	- 形容词：`# rouge`, `# grand`, `# beau`
- **不变词类与短语**：
	- 副词/介词/代词：`# demain`, `# toujours`, `# rien`
	- 短语与固定搭配：`# à pied`, `# tout le monde`, `# s'il vous plaît`

---

## 2.2 词性分立原则

这是最重要的原则：不同词性绝对不能合并在同一个条目内！
若一个单词兼具名词与其他词性（形容词、副词、动词等），必须拆分为两个独立词条。原本的词性不作处理，名词须冠以定冠词，并在词头后方加上 `(n.)`。
- `# bête`（$adj.$ 愚蠢的）与 `# la bête`（$n.$ 动物）
- `# dîner`（$vi.$ 吃晚饭）与 `# le dîner`（$n.$ 晚饭）
- `# froid`（$adj.$ 寒冷的）与 `# le froid`（$n.$ 寒冷）
- `# mal`（$adv.$ 不好，差）与 `# le mal`（$n.$ 痛苦，邪恶）
- `# calme`（$adj.$ 平静的）与 `# le calme`（$n.$ 平静）
- `# rose`（$adj.$ 粉红色的）与 `# la rose`（$n.$ 玫瑰花）

---

## 2.3 最短编码原则（短词头排在长词头之前）

在 `md_reader` 的底层实现中，系统通过正向查找 `raw_mean.find(f"# {lemma}")` 定位词条。
如果长词头排在短词头之前（如 `# renoncer à` 排在 `# renoncer` 之前），当解析短词头时，系统会错误匹配到长词头的前缀，引发前缀匹配串扰！

**硬性铁律**：
所有条目必须严格遵循**最短编码原则**：**短的词头一律排到长的词头之前**！
- 动词与动词固定搭配：`# renoncer` 必须排在 `# renoncer à` 之前；`# proposer` 必须排在 `# se proposer` 之前。
- 名词与含该名词的成语/表达：`# le cœur` 必须排在 `# lire dans le cœur de qn.` 之前。
- 原形形容词与名词化词条：`# droit` 必须排在 `# le droit(n.)` 之前。
- 动词与名词化词条：`# conseiller` 必须排在 `# le conseiller(n.)` 之前。
- 短表达与长表达：`# se faire à qch.` 必须排在 `# faire la sourde oreille` 之前。

---

## 2.4 名词屈折规范

名词屈折行位于词头标题的下一行，标准格式为：
$$\text{冠词}, \text{复数形式}, \text{阴性形式}$$

### 3.1 冠词位标准
- **第一项必须是单数定冠词 `le` 或 `la`，严禁使用 `les`**！
- 即使是复数专用名词（如 `les vacances`），屈折冠词也必须标明其**内在语法性属**（`la` 或 `le`），写作：
  ```markdown
  # les vacances
  la, -
  - 假期
  ```

### 3.2 后缀优先原则（能后缀解决的就后缀解决）
- 严禁非必要地拼写完整词干，凡能用后缀表达的必须使用连接号 `-` 加后缀：
  - 规则复数加 `-s`：`le, -s` / `la, -s`
  - 规则复数加 `-x`：`le, -x` / `la, -x`（如 `# le bateau`: `le, -x`）
  - 以 `-al` 结尾变 `-aux` 的：**必须写作 `-aux`**，不写完整词形（如 `# le journal`: `le, -aux`；`# l'animal`: `le, -aux`；`# le mal`: `le, -aux`）
  - 单复数同形（词尾为 -s, -x, -z）：写作 `-`（如 `# le pays`: `le, -`；`# le prix`: `le, -`；`# le repas`: `le, -`；`# le héros`: `le, -`）
  - 仅在词干不可预测地剧烈异化时，才写出完整单词（如 `# la madame`: `la, mesdames`）

### 3.3 阴性形式标准
- **阴性形式部分严禁携带冠词**（错误示例：`le, -s, l'actrice` ❌；正确示例：`le, -s, actrice` ✔️）
- 能后缀解决的同样以后缀表达：
  - 规则加 `-e`：`le, -s, -e`（如 `# l'étudiant`: `le, -s, -e`）
  - 阴阳同形：使用 `-` 占位（如 `# l'élève`: `le, -s, -`；`# l'interprète`: `le, -s, -`）
  - 特殊后缀变化：`actrice`（如 `# l'acteur`: `le, -s, actrice`）
- 无阴性对应的普通名词，直接省略第三项：`le, -s` / `la, -s`

---

## 4. 形容词屈折规范

形容词屈折行格式为：
$$\text{复数形式}, \text{阴性形式} [, \text{特殊阳单联诵形}]$$

### 4.1 规范要点
- **后缀优先与阴阳完整占位**：
  - 规则变阴加 `-e`，复数加 `-s`：`-s, -e`（如 `# noir`: `-s, -e`）
  - **词尾已为 `-e`（阴阳同形）**：
    > [!IMPORTANT]
    > **新规范变更**：以前对于 `rose`、`facile` 这类本身以 `-e` 结尾的形容词，屈折行仅写单项 `-s`；现为了**兼顾并显式标明阴性**（除非真不能接阴性），**一律写为 `-s, -`**（即复数加 `-s`，阴性用 `-` 占位表示同形）。
    - 正确标准：`-s, -`（如 `# rose`: `-s, -`；`# facile`: `-s, -`；`# rouge`: `-s, -`；`# classique`: `-s, -`；`# calme`: `-s, -`）
    - 旧写法（作废）：`-s` ❌
  - 词尾为 `-s` 或 `-x`，复数同形：`-, -e`（如 `# mauvais`: `-, -e`；`# heureux`: `-, heureuse`；`# vieux`: `-, vieille, vieil`）
  - 双写辅音后缀：`-s, -ne`（如 `# bon`: `-s, -ne`）；`-s, -le`（如 `# quel`: `-s, -le`）
  - 词尾音变后缀：`-s, -ve`（如 `# vif`: `-s, -ve`）
- **具特殊变体的形容词**：
  - `# beau`: `-x, belle, bel`
  - `# nouveau`: `-x, nouvelle, nouvel`
  - `# vieux`: `-, vieille, vieil`
  - `# fou`: `-s, folle, fol`

---

## 5. 动词屈折式标准

动词屈折行包含 5 个核心控制时态（用逗号分隔，逗号后留空格）：
$$\text{直陈式现在时}, \text{简单过去时}, \text{简单将来时}, \text{虚拟式现在时}, \text{过去分词}$$

### 5.1 第一、第二类规则动词：统一不展开
- 规则一类动词（-er）和二类动词（-ir），现在时与虚拟式现在时**统一仅保留单数第一人称单形**：
  - `# aimer`: `aime, aimai, aimerai, aime, aimé`
  - `# fermer`: `ferme, fermai, fermerai, ferme, fermé`
  - `# habiter`: `habite, habitai, habiterai, habite, habité`
  - `# finir`: `finis, finis, finirai, finisse, fini`
  - `# remplir`: `remplis, remplis, remplirai, remplisse, rempli`
  - 注：仅含正字法发音辅助字母的词（如 `manger` 的 `mangeai`、`commencer` 的 `commençai`），现在时与虚拟式同样不展开。

### 5.2 具特殊音变的一类动词：三项展开
- 词干有双写字母或开闭口元音变化的动词，现在时与虚拟式现在时必须按 `1sg/1pl/3pl` 展开：
  - `# appeler`: `appelle/appelons/appellent, appelai, appellerai, appelle/appelions/appellent, appelé`
  - `# acheter`: `achète/achetons/achètent, achetai, achèterai, achète/achetions/achètent, acheté`
  - `# préférer`: `préfère/préférons/préfèrent, préférai, préférerai, préfère/préférions/préfèrent, préféré`
  - `# envoyer`: `envoie/envoyons/envoient, envoyai, enverrai, envoie/envoyions/envoient, envoyé`

### 5.3 第三类动词（不规则动词）：双三项（或更多）强制同步展开
- **核心铁律**：如果是第三类动词，只要直陈式现在时展开为三项（1sg/1pl/3pl），**不论其虚拟式现在时词干是否规则，虚拟式现在时必须强制同步展开为三项**！
  - `# sortir`: `sors/sortons/sortent, sortis, sortirai, sorte/sortions/sortent, sorti`
  - `# mettre`: `mets/mettons/mettent, mis, mettrai, mette/mettions/mettent, mis`
  - `# conduire`: `conduis/conduisons/conduisent, conduisis, conduirai, conduise/conduisions/conduisent, conduit`
  - `# lire`: `lis/lisons/lisent, lus, lirai, lise/lisions/lisent, lu`
  - `# devenir`: `deviens/devenons/deviennent, devins, deviendrai, devienne/devenions/deviennent, devenu`
  - `# courir`: `cours/courons/courent, courus, courrai, coure/courions/courent, couru`
  - `# entendre`: `entends/entendons/entendent, entendis, entendrai, entende/entendions/entendent, entendu`
  - `# servir`: `sers/servons/servent, servis, servirai, serve/servions/servent, servi`
  - `# revenir`: `reviens/revenons/reviennent, revins, reviendrai, revienne/revenions/reviennent, revenu`
  - `# ouvrir`: `ouvre/ouvrons/ouvrent, ouvris, ouvrirai, ouvre/ouvrions/ouvrent, ouvert`
  - `# vouloir`: `veux/voulons/veulent, voulus, voudrai, veuille/voulions/veuillent, voulu`
  - `# devoir`: `dois/devons/doivent, dus, devrai, doive/devions/doivent, dû`
  - `# recevoir`: `reçois/recevons/reçoivent, reçus, recevrai, reçoive/recevions/reçoivent, reçu`
  - `# boire`: `bois/buvons/boivent, bus, boirai, boive/buvions/boivent, bu`
  - `# croire`: `crois/croyons/croient, crus, croirai, croie/croyions/croient, cru`
  - `# rire`: `ris/rions/rient, ris, rirai, rie/riions/rient, ri`
- **超不规则多项展开**：
  - `# faire`: `fais/faisons/faites/font, fis, ferai, fasse/fassions/fassent, fait`
  - `# avoir`: `ai/as/a/avons/ont, eus, aurai, aie/ait/ayons/aient, eu`
  - `# être`: `suis/es/est/sommes/êtes/sont, fus, serai, sois/soyons/soient, été`

---

## 6. 自反动词处理准则

### 6.1 紧密联系：直接合并
- 如果自反动词与主动词在语义上有紧密联系，**直接合并在主动词条目内**，使用 `- $ref.v.$ *se ...*` 标注，不另设独立词条：
  ```markdown
  # préoccuper
  préoccupe, préoccupai, préoccuperai, préoccupe, préoccupé
  - $vt.$ 使担心
  - $ref.v.$ *se préoccuper de* 担心，操心
  
  # aider
  aide, aidai, aiderai, aide, aidé
  - $vt.$ *aider qn.* 帮助
  - $ref.v.$ *s'aider* 互相帮助
  
  # arrêter
  arrête, arrêtai, arrêterai, arrête, arrêté
  - $vt.$ & $vi.$ 阻止，使停下
  - $vt.$ 逮捕
  - $ref.v.$ *se arrêter* 停下
  ```

### 6.2 独立成条的自反动词屈折规则
- 仅当自反动词语义与主动词差别过大（或作为核心词单独考查）时分立词条。
- **屈折行存在条件**：**只有形如纯 `se + v.`（或 `s' + v.`）的独立条目才有屈折行**！
- **屈折行书写规范**：**直接照抄主动词的屈折形式**，严禁逐个加 `me/te/se`：
  ```markdown
  # coucher
  couche, couchai, coucherai, couche, couché
  - $vt.$ 躺下
  
  # se coucher
  couche, couchai, coucherai, couche, couché
  - $ref.v.$ 睡觉
  - $ref.v.$ （太阳）西沉
  
  # entendre
  entends/entendons/entendent, entendis, entendrai, entende/entendions/entendent, entendu
  - $vt.$ 听见
  
  # s'entendre
  entends/entendons/entendent, entendis, entendrai, entende/entendions/entendent, entendu
  - $ref.v.$ 相处
  ```
- **带介词结构均算作短语**：如果含有 `de`、`à` 等介词（如 `se douter de`, `se servir de`, `servir à`），一律视为短语，**无屈折行**：
  ```markdown
  # se douter de
  - 料想
  
  # se servir de
  - 使用
  ```

---

## 7. 不可变词、短语与释义规范

### 7.1 释义直击核心（拒绝同义词堆砌）
- 释义力求简洁有力，直指本质。避免为了韵律做同义词并列：
  - 推荐：`肉`、`电影`、`游泳`、`哭泣`、`大衣`、`电话`
  - 避免：`肉，肉类`、`电影，影片`、`游泳，游泳运动`、`哭泣，流泪`
- 语义差异明显的义项，**必须分立为独立列表项 `- `**：
  ```markdown
  # l'hôtel
  le, -s
  - 旅馆，饭店
  - 府邸
  - 大厦
  ```

### 7.2 词性标记标准
释义行以 `- $pos.$ 释义内容` 开头，常用词性符号如下：
- 及物动词：`$vt.$`
- 不及物动词：`$vi.$`
- 间接及物动词（带固定介词与间接宾语的不及物用法）：`$vti.$`（如 `*plaire à qn./qch.*`, `*renoncer à (qch./faire)*`, `*craindre pour qn./qch.*`。注：若是接 `dans` 等泛用空间介词则保持 `$vi.$` 不特化写死）
- 动词兼类：`$vt.$ & $vi.$`
- 自反动词：`$ref.v.$`
- 形容词：`$adj.$`
- 副词：`$adv.$`
- 限定词：`$det.$`（法语与德语中的各类冠词、不定代词作限定词时统一使用 `$det.$`，如 `quel`, `certain`, `aucun`, `tout`）
- 代词：`$pron.$`（如 `rien`）
- 介词：`$prep.$`
- 感叹词：`$int.$`

> [!TIP] **及物动词可选介词槽位记法**
> 若 `$vt.$` 的某些间接宾语或不定式搭配是可选的，统一在固定搭配中使用圆括号标注其可省略属性：
> - `*exiger qch. (de qn.)*`
> - `*proposer (à qn.) (de faire)*`
> - `*regretter (de faire)*`
> - `*interdire (à qn.) (de faire)*`
> - `*conseiller (à qn.) (de faire)*`

### 7.3 短语与文法代词标准
- **无屈折行**：短语与不可变词条不包含屈折行，直接列出释义。
- **语序**：短语采用自然语序（SVO）。
- **语法占位符标准集**：
  - 法语：`qn.`（某人）, `qch.`（某物）, `qp.`（某处）, `qf.`（某时）
  - 德语：`jmds.`（二格）, `jmdm.`（三格）, `jmdn.`（四格）, `etw.(G/D/A)`（物）, `irgw.`（某处）
- 短语外部不需要额外加括号。

---

# 2 德语
德语：`# der ...`, `# die ...`, `# das ...`
1. **词头语序**：采用自然语序（如 `machen Urlaub`，与英文相同，而不采用德语词典的尾语序 `Urlaub machen`）。
2. **动词屈折式**：包含 3 个核心形式（`3sg 现在时, 1/3sg 过去时, 第二分词`）：
   ```markdown
   # lesen
   liest, las, gelesen
   - $vt.$ & $vi.$ 读，阅读
   - $ref.v.$ 读起来
   ```
3. **可分动词**：在词头使用竖线 `|` 标明可分前缀：
   ```markdown
   # ab|lehnen
   lehnt ab, lehnte ab, abgelehnt
   - $vt.$ 拒绝，推辞，否决
   ```
4. **名词屈折式**：格式为 `冠词, 二格词尾, 复数词尾/形式`：
   ```markdown
   # der Apfel
   der, -s, ⸚
   - 苹果，苹果树
   
   # das Museum
   das, -s, Museen
   - 博物馆
   ```
5. **限定词**：符号统一为 `$det.$`（如 `# einige`: `- $det.$ 几个，一些`）。
