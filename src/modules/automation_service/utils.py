import json
import sys
import urllib.request


def entry_slicer(meaning_path):
    """
    1. 初始化和内容读取
    """

    word_list = []  # 初始化待添加单词列表
    raw_content = meaning_path.read_text(
        encoding="utf-8"
    )  # 以 UTF-8 读取 meaning.md 全文
    pos = raw_content.find("# 正文\n")  # 寻找正文标题
    if pos == -1:
        print("Error: '# 正文' not found in fr_meaning.md")  # 未找到正文标题直接退出
        return word_list
    content = raw_content[
        pos + len("# 正文\n") :
    ].strip()  # 将正文标题之后的所有内容作为待处理内容
    sections = [
        s.strip() for s in content.split("\n# ") if s.strip()
    ]  # 使用换行符和一级标题符作为分隔符，将正文划分为若干词条，并清除其中的空白行，最后组成一个词条列表

    """
    2. 遍历词条列表并将词条加入待添加单词列表
    """

    for sec in sections:
        lines = [
            line.strip() for line in sec.splitlines() if line.strip()
        ]  # 对每个词条按行分隔成列表，并去除其中的空行
        header = lines[0].removeprefix("# ").strip()  # 将每个词条标题处的一级标题符去除
        # 防呆机制，避免正文标题被误录入
        if header == "正文":
            continue

        # 一个正常的词条至少有两行（标题和一条释义），如果第二行开头不是无序列表，则第二行一定是屈折行
        has_inf = len(lines) > 1 and not lines[1].startswith("- ")

        # 一个投机取巧的判断逻辑：没有屈折行的词类只可能是多词表达或不可变单词
        if not has_inf:
            if " " in header or "'" in header or "..." in header:
                input_str = f"{header}, e"  # 一旦词条标题含有省音撇、省略号或是空格，这个词条就是多词表达，可以直接分流进表达卡组中
            else:
                input_str = f"{header}, inv"  # 不是多词表达就一定是不可变单词
        else:
            input_str = header  # 有屈折行不需要做特殊处理，直接拿标题输入即可

        word_list.append(
            (input_str, header)
        )  # 将 (输入词头, 词条标题) 元组加入待添加单词列表
    print(f"总待处理单词数为：{len(word_list)}")
    return word_list


# 简单的发送输出函数
def send(text, proc):
    sys.stdout.write(f"\n--> [INPUT] {text}\n")
    sys.stdout.flush()
    proc.stdin.write(text + "\n")
    proc.stdin.flush()


# 检查 Anki 卡组情况
def anki_check(lang, word_list):
    existing_lemmas = set()  # 初始化已存在卡片集合
    still_missing = []  # 初始化仍缺失卡片列表
    LANG_CN = {"fr": "法语", "de": "德语", "la": "拉丁语"}

    # 查看 Anki 对应卡组里的所有卡片
    payload = {
        "action": "findNotes",
        "version": 6,
        "params": {"query": f"deck:语言学习::{LANG_CN[lang]}"},
    }
    req = urllib.request.Request(
        "http://localhost:8765", data=json.dumps(payload).encode("utf-8")
    )
    res = json.loads(urllib.request.urlopen(req).read().decode("utf-8"))
    note_ids = res["result"]  # 获取所有的卡片 ID

    # 用卡片 ID 查看对应的卡片信息
    payload2 = {
        "action": "notesInfo",
        "version": 6,
        "params": {"notes": note_ids},
    }
    req2 = urllib.request.Request(
        "http://localhost:8765", data=json.dumps(payload2).encode("utf-8")
    )
    res2 = json.loads(urllib.request.urlopen(req2).read().decode("utf-8"))

    # 遍历所有卡片详细信息
    for n in res2["result"]:
        fields = n.get("fields", {})  # 从中提取字段，键不存在就返回一个空字典
        if "Lemma" in fields:
            val = (
                fields["Lemma"]["value"].split("[sound:")[0].strip()
            )  # 将真正的词头提取出来
            existing_lemmas.add(val)  # 加入已存在卡片集合

    # 检查已存在卡片集合中是否有待添加词汇列表中的词汇，用输入词头和实际标题同时检查
    for w, h in word_list:
        if h not in existing_lemmas and w not in existing_lemmas:
            still_missing.append(h)  # 如果未检索到，就将其添加进仍缺失卡片列表

    print(
        f"\n卡组检查完毕：已检查 {len(word_list) - len(still_missing)}/{len(word_list)} 张卡片。"
    )
    return [existing_lemmas, still_missing]
