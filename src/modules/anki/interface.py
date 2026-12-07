import sys
from pathlib import Path

from modules.azure_service import audio_generator as azure_audio
from modules.latin_parser import ipa_parser as Cicero

from . import pushing, utils

SRC_DIR = Path(__file__).resolve().parents[1]
if str(object=SRC_DIR) not in sys.path:
    sys.path.insert(0, str(object=SRC_DIR))


import modules.console.utils as console

from .lang_object import French, Latin

SERVICE_LIST = {"azure", "edgetts"}


def main() -> bool:
    """
    1. 清屏
    """
    console.clear_screen()

    """
    2. 单词和语言
    """
    lemma = input("请输入单词喵：")
    if lemma == "q":
        return False  # 退出程序
    lang = input("请输入语言喵：")
    word = utils.language_selector(lang, lemma)  # 选择语言并返回对应语言对象
    if not word:
        print("未知语言，请重试喵。")
        console.pause()
        return True
    service = input("请选择音频服务类型喵（默认 Azure）：").strip().lower()
    if not service:
        service = "azure"
    elif service not in SERVICE_LIST:
        print("未知服务，请重试喵。")
        console.pause()
        return True

    """
    3. 查找释义
    """
    if not utils.fetch_definition(lang, word):
        print("未查找到指定释义，请重新检查源文件喵。")
        console.pause()
        return True

    # 法文性别特化
    if isinstance(word, French) and word.gender == "undefined":
        word.gender = input("性判断失败，请重新输入喵：")

    """
    5. 词头处理
    """
    if isinstance(word, Latin):
        entry = word.lemma
    else:
        entry = word.article_deletion().strip()  # 去掉冠词之后的词头，用于向网站发请求

    if entry.endswith("(n.)"):
        entry = entry.removesuffix(
            "(n.)"
        )  # 对于可以原地转品的名词，会在词头标注的 (n.) 去除之后才能向网站发请求

    """
    6. 音标查找
    """
    if not isinstance(word, Latin):
        if not word.modelName.endswith("expressions"):
            ipa = utils.fetch_ipa(lang, entry)
            if not ipa:
                ipa_choice = input("音标查找失败，是否自行输入？[Y/n]").strip().upper()
                if ipa_choice == "Y":
                    word.ipa = input("请输入音标：")
                else:
                    print("已跳过音标检索环节。")
            else:
                word.ipa = ipa
        else:
            entry = word.lemma  # 表达无需获取音标
    else:
        entry = Cicero.fetch_ipa(lemma=entry)  # 调用维基词典 API 直接获取音标
        if not word.modelName.endswith("expressions"):
            word.ipa = entry  # 仅非表达有 IPA 字段

    """
    7. 最终组装
    """
    word.field_selector()  # 根据卡组选取对应的字段
    for item in word.field.items():
        print(f"{item[0]}: {item[1]}")  # 打印结果以便用户确认
    choice = input("卡组已就位，是否组装喵？[Y/n]")
    if choice == "n" or choice == "N":
        print("操作已取消。")
        console.pause()
        return True
    else:
        print("正在组装卡组喵……")
        payload = pushing.combine_payload(
            deckName=word.deckName, word=word
        )  # 组装字段等部分为最终的提交载荷
        if not payload:
            print("组装失败。")
            console.pause()
            return True

        # 针对表达中可能出现的文法符号统一替换
        if word.modelName.endswith("expressions") and not isinstance(word, Latin):
            entry = utils.grammar_symbol_clean(word=word, entry=entry)
        elif isinstance(word, Latin):
            entry = payload["params"]["note"]["fields"]["Lemma"]

        if service == "edgetts" or isinstance(word, Latin):
            audio_file = utils.fetch_audio(lang, entry)  # 生成音频文件
        else:
            audio_file = azure_audio(lemma=entry, lang=lang)
        utils.section_adder(payload, audio_file)
        user_choice = input("组装成功喵，是否开始推送？[Y/n]").strip().upper()
        res = utils.push_to_anki(payload, user_choice)
        res = utils.audio_manager(res, payload, audio_file)
        if not res:
            print("推送失败，行动已终止。")
    console.pause()
    return True
