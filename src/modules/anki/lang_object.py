from pathlib import Path
from typing import Optional

from . import markdown_parser as parser


# 语言基类
class Language:
    # 语言名称，子类必须覆写
    lang_name: str = ""
    lang_name_CN: str = ""
    # 特殊缩写表
    grammar_symbols: dict[str, str] = {}

    def __init__(self, lemma: str) -> None:
        self.deckName: str = f"语言学习::{self.lang_name_CN}"  # 卡组名
        self.modelName: str = ""  # 模板名
        self.lemma: str = lemma  # 词头
        self.ipa: str = ""  # 音标
        self.collocation: str = ""  # 固定搭配
        self.inf: str = ""  # 屈折
        self.mean: str = ""  # 释义
        self.field: dict[str, str] = {}  # 卡片aa

        # 统一执行初始化逻辑
        self.model_selector()
        self.field_selector()

    # 通用模板选择器，用于处理通用后缀与基础派发
    def model_selector(self) -> None:
        if self.lemma.endswith(", inv"):
            self.modelName = f"{self.lang_name} invariable"
            self.lemma = self.lemma.removesuffix(", inv")
        elif self.lemma.endswith(", e"):
            self.modelName = f"{self.lang_name} expressions"
            self.lemma = self.lemma.removesuffix(", e")
        else:
            # 名词判断等留给子类定制，如果子类没命中则归为 variable
            model = self.custom_model_detect()
            self.modelName = model if model else f"{self.lang_name} variable"

    # 钩子方法，子类扩展的模板判断逻辑
    def custom_model_detect(self) -> Optional[str]:
        return None

    # 由于有些语言没有冠词，默认不裁剪冠词，由子类按需实现
    def article_deletion(self) -> str:
        return self.lemma

    # 通用的字段裁切器
    def field_selector(self) -> None:
        # 以字段最多的可变词类和名词为基础
        self.field = {
            "Lemma": self.lemma,
            "IPA": self.ipa,
            "Inflection": self.inf,
            "Meaning": self.mean,
        }
        # 字段删减通用规则
        if self.modelName.endswith("expressions"):
            self.field.pop("IPA", None)
            self.field.pop("Inflection", None)
        elif self.modelName.endswith("invariable"):
            self.field.pop("Inflection", None)


# 德语
class German(Language):
    lang_name = "Deutsch"
    lang_name_CN = "德语"
    grammar_symbols = {
        "etw.": "etwas",
        "irgw.": "irgendwo",
        "jmd.": "jemand",
        "jmdm.": "jemandem",
        "jmds.": "jemandes",
        "jmdn.": "jemanden",
        "irgwann.": "irgendwann",
        "irgwie.": "irgendwie",
    }

    # 通过冠词分流名词
    def custom_model_detect(self) -> Optional[str]:
        if self.lemma.startswith(("der ", "die ", "das ")):
            return f"{self.lang_name} nouns"
        return None

    # 如果是名词，直接裁切冠词
    def article_deletion(self) -> str:
        if self.lemma.startswith(("der ", "die ", "das ")):
            return self.lemma[4:].replace("|", "")
        return self.lemma.replace("|", "")


# 法语
class French(Language):
    lang_name = "Français"
    lang_name_CN = "法语"
    grammar_symbols = {
        "qn.": "quelqu'un",
        "qch.": "quelque chose",
        "qt.": "quelque temps",
        "qf.": "quelquefois",
        "qp.": "quelque part",
    }

    # 通过冠词分流名词
    def custom_model_detect(self) -> Optional[str]:
        if self.lemma.startswith(("le ", "la ", "l'", "les ")):
            return f"{self.lang_name} nouns"
        return None

    # 直接去除前缀
    def article_deletion(self) -> str:
        for prefix in ("le ", "la ", "les ", "l'"):
            if self.lemma.startswith(prefix):
                return self.lemma.removeprefix(prefix)
        return self.lemma

    # 额外增设搭配字段
    def field_selector(self) -> None:
        super().field_selector()
        # 法语额外需要的字段
        self.field["Collocation"] = self.collocation


# 拉丁语
class Latin(Language):
    lang_name = "Latin"
    lang_name_CN = "拉丁语"

    # 特化逻辑：直接读取 meaning.md 文件，看词条究竟有没有屈折行。如果有，
    def custom_model_detect(self):
        file = Path(__file__).parents[3] / "meaning" / "la_meaning.md"
        definition = parser.md_reader(obj=self, file=file)  # 读取 meaning.md 全文

        # 如果读取失败而文件存在，直接读入全文查找词条标题
        if not definition and file.exists():
            target = f"# {self.lemma}"
            raw = file.read_text(encoding="utf-8")
            pos = raw.find(target)  # 读入全文并查找词条标题
            if pos != -1:
                chunk = raw[pos + len(target) :].strip()
                lines = [
                    l.strip() for l in chunk.splitlines() if l.strip()
                ]  # 标题之后的全文按行切分

                # 由于屈折行只可能有一行，剩下的其他行可以全部抽象成“释义文本”
                if lines and not lines[0].startswith("#"):
                    definition = [lines[0]]

        if definition:
            first_line = definition[0].strip().split("\n")[0]  # 只拿第一行

            # 如果屈折行以性别开头，则必然是名词
            if first_line.startswith(("m,", "f,", "n,")):
                return f"{self.lang_name} nouns"
        return None
