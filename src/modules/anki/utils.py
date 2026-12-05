import asyncio
import re
from pathlib import Path

from modules.edge_tts_service import tts_client
from modules.latin_parser import tts_generator as Virgil

from . import audio_mover, ipa_parser, pushing
from . import markdown_parser as parser
from .lang_object import GRAMMAR_SYMBOL_LIST, French, German, Latin

# 保留的站点列表
siteList = {
    "wiki": "https://en.wiktionary.org",
    "anki": "http://localhost:8765",
}

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64;x64) "
        "AppleWebKit/537.36 (KHTML, likeGecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


# 语言选择器，所有语言全部封装为类。日后可能会做基类抽离，但现在先睡觉吧
def language_selector(lang: str, lemma: str, modelName: str = ""):
    match lang:
        case "fr":
            word = French(lemma)
        case "de":
            word = German(lemma)
        case "la":
            word = Latin(lemma)
        case _:
            word = None
    return word


def grammar_symbol_clean(entry: str, word: French | German) -> str:
    # 根据语言，遍历语法符号表，将词头中所有的语法符号替换为对应单词
    if isinstance(word, French):
        for key, value in GRAMMAR_SYMBOL_LIST["French"].items():
            entry = entry.replace(key, value)
    elif isinstance(word, German):
        for key, value in GRAMMAR_SYMBOL_LIST["German"].items():
            entry = entry.replace(key, value)
    # 替换德文的格标记，如(A)、(D/G)
    pattern = re.compile(pattern=r"\(\S+\)")
    entry = re.sub(pattern=pattern, repl="", string=entry)
    return entry


def fetch_definition(
    lang: str,
    word,
) -> bool:
    PROJECT_ROOT = Path(__file__).resolve().parents[3]  # 恒定定位至 EririToolset 根目录

    src_md_document = (
        PROJECT_ROOT / "meaning" / f"{lang}_meaning.md"
    )  # 释义文件所在路径

    # 用 md_reader 切分释义和屈折
    raw_list = parser.md_reader(obj=word, file=src_md_document)
    if not word.modelName.endswith("expressions") and not word.modelName.endswith(
        "invariable"
    ):
        try:
            if len(raw_list) == 3:
                word.inf, word.mean, word.collocation = (
                    raw_list[0],
                    raw_list[1],
                    raw_list[2],
                )
            else:
                word.inf, word.mean = raw_list[0], raw_list[1]  # 解构屈折和释义
        except IndexError:
            # 由于在 md_parser 中做了边界截断，因此最后一定会返回列表，所以只有可能出现空列表索引异常
            return False
    else:
        try:
            if len(raw_list) == 2:
                word.mean, word.collocation = (
                    raw_list[0],
                    raw_list[1],
                )
            else:
                word.mean = raw_list[0]  # 直接获取释义
        except IndexError:
            return False
    return True


def fetch_ipa(lang: str, entry: str):
    ipa = ""
    resp = ipa_parser.get_content(
        website=siteList["wiki"].strip(),
        headers=ipa_parser.customized_headers,
        lemma=entry,
    )
    if not resp:
        print("获取失败，网络连接异常。")
        return None
    elif resp.status_code == 200:
        print("获取成功。\n")
    else:
        print(f"获取失败，状态码{resp.status_code}。\n")
        return None
    try:
        ipa_list = ipa_parser.ipa_getter(
            srccode=resp.text, lang=lang
        )  # 用 ipa_getter 清洗 HTML 原文并找到对应的音标
        ipa = ipa_list[0] if ipa_list else ""  # 找不到音标时回退到人工输入
    except IndexError:
        return None
    return ipa


def push_to_anki(payload, user_choice):
    res = (
        False
        if user_choice == "N"
        else pushing.push_remote(
            website=siteList["anki"], headers=headers, payload=payload
        )
    )  # 推送并返回状态
    return res


def fetch_audio(payload, lang: str, entry: str):
    audio_file = None
    if lang in ("fr", "de"):
        audio_file = asyncio.run(tts_client(lang, entry))  # 生成音频文件并返回路径
    elif lang == "la":
        resp = Virgil.post_url(ipa=entry)
        if resp and resp.status_code == 200:
            audio_file = Virgil.get_content(
                target_url=resp.json()["url"],
                lemma=payload["params"]["note"]["fields"]["Lemma"],
            )

    # 如果组装成功且音频生成成功
    if payload and audio_file and audio_file.exists():
        # 如果是表达，直接在词头字段附加音频即可
        if payload["params"]["note"]["modelName"].endswith("expressions"):
            payload["params"]["note"]["fields"]["Lemma"] += f"[sound:{audio_file.name}]"
        # 否则在IPA字段后附加音频
        else:
            payload["params"]["note"]["fields"]["IPA"] += f"[sound:{audio_file.name}]"
        user_choice = input("组装成功喵，是否开始推送？[Y/n]").strip().upper()
        res = push_to_anki(payload, user_choice)
        if not res:
            audio_file.unlink()  # 删除临时生成的音频文件
            return False

        audio_mover.main(src_path=audio_file)  # 将音频文件搬运到 Anki 存储文件夹
        return True
    # 载荷组装失败但音频生成成功
    elif audio_file and audio_file.exists():
        deletion = (
            input("音频生成成功，但组装出现了问题喵，是否删除文件？[Y/n]")
            .strip()
            .upper()
        )
        None if deletion == "N" else audio_file.unlink()  # 默认删除临时文件
        return False
    else:
        print("组装和音频都出问题了喵。")
        return False
