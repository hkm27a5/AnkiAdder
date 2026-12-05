from pathlib import Path

from . import markdown_parser as parser

GRAMMAR_SYMBOL_LIST = {
    "German": {
        "etw.": "etwas",  # 某物，某事
        "irgw.": "irgendwo",  # 某处
        "jmd.": "jemand",  # 某人
        "jmdm.": "jemandem",
        "jmds.": "jemandes",
        "jmdn.": "jemanden",
        "irgwann.": "irgendwann",  # 某时
        "irgwie.": "irgendwie",  # 某种方式
    },
    "French": {
        "qn.": "quelqu'un",  # 某人
        "qch.": "quelque chose",  # 某物
        "qt.": "quelque temps",  # 某时
        "qf.": "quelquefois",  # 某时
        "qp.": "quelque part",  # 某处
    },
}


# 德语类
class German:
    def __init__(self, lemma: str) -> None:
        self.deckName = "语言学习::德语"  # 卡组
        self.modelName = ""  # 模板
        self.lemma = lemma  # 词头
        self.ipa = ""  # IPA
        self.inf = ""  # 屈折形式
        self.mean = ""  # 释义
        self.model_selector()  # 调用卡组选择器

    def model_selector(self):
        modelName = self.modelName
        lemma = self.lemma
        # 先处理带标记的条目
        if self.lemma.endswith(", inv"):
            modelName = "Deutsch invariable"
            lemma = self.lemma.removesuffix(", inv")
        elif self.lemma.endswith(", e"):
            modelName = "Deutsch expressions"
            lemma = self.lemma.removesuffix(", e")
        # 排除表达、名词和非人称代词、介词等不变词类后，德语剩下的词类只有动词、形容词、名词
        else:
            modelName = "Deutsch variable"
        self.modelName = modelName
        self.lemma = lemma

    # 用于删除冠词，提供纯正的名词词头

    def article_deletion(self) -> str:
        if self.lemma.startswith(("der ", "die ", "das ")):
            lemma_lookup = self.lemma[4:]
        else:
            lemma_lookup = self.lemma  # 避免有其他词类输入导致误切片
        return lemma_lookup.replace("|", "")

    # 字段裁切器
    def field_selector(self):
        # 以字段最多的可变词类为基础
        self.field = {
            "Lemma": self.lemma,
            "IPA": self.ipa,
            "Inflection": self.inf,
            "Meaning": self.mean,
        }
        # 匹配模板名以决定字段
        match self.modelName:
            case "Deutsch expressions":
                del self.field["IPA"], self.field["Inflection"]
            case "Deutsch invariable":
                del self.field["Inflection"]
            case _:
                pass


# 法语类
class French:
    def __init__(self, lemma: str) -> None:
        self.deckName = "语言学习::法语"  # 卡组
        self.modelName = ""  # 模板
        self.lemma = lemma  # 词头
        self.ipa = ""  # IPA
        self.collocation = ""  # 搭配
        self.inf = ""  # 屈折形式
        self.gender = ""  # 性别
        self.mean = ""  # 释义
        self.model_selector()  # 调用卡组选择器
        self.gender_determiner()  # 调用性别生成器

    # 卡组选择器
    def model_selector(self):
        modelName = self.modelName
        lemma = self.lemma
        # 先处理带标记的条目
        if self.lemma.endswith(", inv"):
            modelName = "Français invariable"
            lemma = self.lemma.removesuffix(", inv")
        elif self.lemma.endswith(", e"):
            modelName = "Français expressions"
            lemma = self.lemma.removesuffix(", e")
        # 处理名词
        elif self.lemma.startswith(("le ", "la ", "l'", "les ")):
            modelName = "Français nouns"
        # 排除表达、名词和非人称代词、介词等不变词类后，法语剩下的词类只有动词、形容词
        else:
            modelName = "Français variable"
        self.modelName = modelName
        self.lemma = lemma

    # 用于删除冠词，提供纯正的名词词头
    def article_deletion(self) -> str:
        if self.lemma.startswith("l'"):
            lemma_lookup = self.lemma.removeprefix("l'")
        elif self.lemma.startswith(("le ", "la ")):
            lemma_lookup = self.lemma[3:]
        elif self.lemma.startswith("les "):
            lemma_lookup = self.lemma.removeprefix("les ")
        else:
            lemma_lookup = self.lemma  # 避免有其他词类输入导致误切片
        return lemma_lookup

    # 性别生成器
    def gender_determiner(self) -> None:
        # 名词输入时必然带冠词，否则就不是正确的输入方式
        if self.modelName != "Français nouns" or not self.lemma.startswith(
            ("le ", "la ", "l'", "les ")
        ):
            self.gender = "NaN"  # Not a Noun，也是个烂梗
        elif self.lemma.startswith("le "):
            self.gender = "m"  # 阳性
        elif self.lemma.startswith("la "):
            self.gender = "f"  # 阴性
        elif self.lemma.startswith(("l'", "les ")):
            self.gender = "undefined"  # 无法通过简单的冠词特征判定词性
        else:
            self.gender = "m"  # 法语中阳性词占比更高，且新词几乎都归作阳性

    # 字段裁切器
    def field_selector(self):
        # 以字段最多的名词为基础
        self.field = {
            "Lemma": self.lemma,
            "Gender": self.gender,
            "IPA": self.ipa,
            "Inflection": self.inf,
            "Meaning": self.mean,
            "Collocation": self.collocation,
        }
        # 匹配模板名以决定字段
        match self.modelName:
            case "Français expressions":
                del self.field["Gender"], self.field["IPA"], self.field["Inflection"]
            case "Français invariable":
                del self.field["Gender"], self.field["Inflection"]
            case "Français variable":
                del self.field["Gender"]
            case _:
                pass


class Latin:
    def __init__(self, lemma: str) -> None:
        self.deckName = "语言学习::拉丁语"  # 卡组
        self.modelName = ""  # 模板
        self.lemma = lemma  # 词头
        self.ipa = ""  # IPA
        self.inf = ""  # 屈折形式
        self.gender = ""  # 性别
        self.mean = ""  # 释义
        self.latin_parser()  # 调用拉丁文综合处理器

    # 卡组选择器
    def latin_parser(self):
        modelName = self.modelName
        lemma = self.lemma
        gender = self.gender

        # 试验拉丁文新型特化功能：如果没有屈折行直接放到表达和不可变词中，有屈折行看情况
        file = Path(__file__).parents[3] / "meaning" / "la_meaning.md"
        definition = parser.md_reader(obj=self, file=file)
        if not definition and file.exists():
            target = f"# {self.lemma}"
            raw = file.read_text(encoding="utf-8")
            pos = raw.find(target)
            if pos != -1:
                chunk = raw[pos + len(target) :].strip()
                lines = [l.strip() for l in chunk.splitlines() if l.strip()]
                if lines and not lines[0].startswith("#"):
                    definition = [lines[0]]
        if definition:
            first_line = definition[0].strip().split("\n")[0]
            # 屈折行以性别开头者直接判断为名词
            if first_line.startswith(("m,", "f,", "n,")):
                modelName = "Latin nouns"
                if first_line.startswith("m,"):
                    gender = "m."
                elif first_line.startswith("f,"):
                    gender = "f."
                else:
                    gender = "n."
        # 然后继续按通用逻辑处理
        if not modelName:
            if self.lemma.endswith(", inv"):
                modelName = "Latin invariable"
                lemma = self.lemma.removesuffix(", inv")
            elif self.lemma.endswith(", e"):
                modelName = "Latin expressions"
                lemma = self.lemma.removesuffix(", e")
            else:
                modelName = "Latin variable"
        self.modelName = modelName
        self.lemma = lemma
        self.gender = gender

    # 字段裁切器
    def field_selector(self):
        # 以字段最多的名词为基础
        self.field = {
            "Lemma": self.lemma,
            "Gender": self.gender,
            "IPA": self.ipa,
            "Inflection": self.inf,
            "Meaning": self.mean,
        }
        # 匹配模板名以决定字段
        match self.modelName:
            case "Latin expressions":
                del self.field["Gender"], self.field["IPA"], self.field["Inflection"]
            case "Latin invariable":
                del self.field["Gender"], self.field["Inflection"]
            case "Latin variable":
                del self.field["Gender"]
            case _:
                pass
