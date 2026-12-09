import re
from pathlib import Path

import markdown


# 简单的 md 解析器，主要还是调用官方的 md 解析器，但针对 Anki 使用的 Mathjax 语法做了特化
# 由于直接输入 \[\] 在 Anki 中似乎无法生效，因此最好解析成 HTML 标签
def md_parser(text: str) -> str:
    # 由于 Anki 中只会涉及到单美元符号闭合，因此不用怕误伤双美元符号，直接将第一个捕获组用新的 <anki-mathjax> 标签包裹即可
    text = re.sub(
        r"\$([^$]+)\$", lambda m: f"<anki-mathjax>{m.group(1)}</anki-mathjax>", text
    )
    return markdown.markdown(text)


def ruby_parser(text: str):
    res = ""
    text = text[1:-1]  # 去掉大括号
    notation = text.split("|")
    characters = [notation[0]]
    notation = notation[1:]
    if len(notation) != 1:
        characters = [char for char in characters[0]]
    # if len(notation) != len(characters):
    #     raise SyntaxError("有语法错误。")
    for index, char in enumerate(characters):
        res += char
        temp = "<rt>" + notation[index] + "</rt>"
        res += temp
    return "<ruby>" + res + "</ruby>"


# md 文件读取器，用于从源文件中读取特定模式的 md 文本并处理
def md_reader(obj, file: Path | str, modelName: str = "") -> list[str]:
    if isinstance(obj, str):
        target = f"# {obj}"
    else:
        target = f"# {obj.lemma}"  # 寻找对应标题
    begin_header = "# 正文"
    with open(file=file, mode="r", encoding="utf-8") as f:
        raw_mean = f.read().strip()  # 读取全文
    if begin_header not in raw_mean:
        if input("未检测到正文标题，是否退出？[Y/n]").strip().upper() == "Y":
            raise IndexError("重新来喵！")
    else:
        temp = raw_mean.partition(begin_header)
        raw_mean = temp[2].lstrip("\r\n")
    start_pos = raw_mean.find(target)  # 定位起始区块
    if start_pos == -1:
        return []  # 查找失败直接返回空列表
    beg = start_pos + len(target)  # 更新起始区块，加上标题长度以去除标题
    pattern = re.compile(pattern=r"^#\s+", flags=re.MULTILINE)  # 匹配下一个标题
    match = pattern.search(
        string=raw_mean, pos=beg
    )  # 开始全文匹配，从刚才更新后的起始区块开始查找下一个标题
    end = (
        match.start() if match else len(raw_mean)
    )  # 如匹配成功，则更新结束区块为标题开头处，否则直接更新为文件末尾
    content = raw_mean[beg:end].strip()  # 截取目标区块并去除首尾空格
    res = collocation_parser(obj, content, modelName=modelName)
    return res


def collocation_parser(obj, content: str, modelName: str = ""):
    name = modelName if isinstance(obj, str) else getattr(obj, "modelName", modelName)
    if not name.endswith("invariable") and not name.endswith("expressions"):
        result = content.partition(
            "\n"
        )  # 可变词类和名词有屈折行，由于只可能有一行，因此可以直接用换行符划分
        if result[2].find("---") != -1:
            mean_list = re.split(
                pattern=r"\r?\n[ \t]*---[ \t]*\r?\n", string=result[2], maxsplit=1
            )
            mean = [
                result[0],
                md_parser(text=mean_list[0]),
                md_parser(text=mean_list[1]),
            ]
        else:
            mean = [result[0], md_parser(text=result[2])]  # 将屈折行和解释分开
    else:
        if content.find("---") != -1:
            mean_list = re.split(
                pattern=r"\r?\n[ \t]*---[ \t]*\r?\n", string=content, maxsplit=1
            )
            mean = [
                md_parser(text=mean_list[0]),
                md_parser(text=mean_list[1]),
            ]
        else:
            mean = [md_parser(text=content)]  # 不可变词类和短语没有屈折行，直接解析即可
    return mean
