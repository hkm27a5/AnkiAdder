import os
import subprocess
import sys
from pathlib import Path

import modules.console.utils as console

from .utils import anki_check, entry_slicer, send

sys.stdout.reconfigure(encoding="utf-8")  # 确保输出流编码为 UTF-8
SUPPORTED_LANGUAGES = ["fr", "de", "la"]


def main() -> bool:
    """
    1. 准备工作
    """
    console.clear_screen()  # 清屏

    # 输入语言
    lang = input("请输入语言喵：")
    if lang not in SUPPORTED_LANGUAGES:
        print("该语言不支持，请重试喵。")
        console.pause()
        return True
    if lang == "q":
        return False
    """
    2. 读取 meaning.md 并切片词条
    """
    meaning_path = Path(f"meaning/{lang}_meaning.md")
    # src_path = Path(f"meaning/{lang}_src.txt")
    word_list = entry_slicer(meaning_path=meaning_path)

    """
    3. 子进程启动准备工作
    """
    # 为输出流缓冲区写入单词序号，以便知晓当前正在处理的单词
    for i, (input_word, word) in enumerate(iterable=word_list, start=1):
        sys.stdout.buffer.write(f"  {i:3d}. {input_word}\n".encode(encoding="utf-8"))

    # 初始化一系列变量
    current_word_idx = 0  # 当前处理的单词索引，从 0 开始
    word_sent = False  # 是否完成推送标志，初始为 False
    buffer = ""  # 缓冲区
    success_count = 0  # 成功个数计数器，初始为 0
    failed_words = []  # 推送失败的单词列表，初始为空

    # 拷贝环境变量并指定编码格式、解释器路径
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONPATH"] = "src"

    """
    4. 子进程
    """
    # 启动子进程
    proc = subprocess.Popen(
        args=[sys.executable, "-u", "src/project/main.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        bufsize=0,
    )

    # 确保子进程仍在运行
    while proc.poll() is None:
        # 每次从标准输出管道中读取 1 个字符，当子进程结束并关闭其标准输出管道时，其返回字符为空。一般来说如果返回字符为空，代表子进程要么执行完毕，要么因为异常退出了
        char = proc.stdout.read(1)
        if not char:
            break

        sys.stdout.write(char)
        sys.stdout.flush()
        buffer += char
        """
        4.1 成功情况
        """
        if "推送成功喵！" in buffer:
            success_count += 1  # 成功计数器加 1
            buffer = buffer.replace("推送成功喵！", "")  # 清空缓冲区

        """
        4.2 失败情况
        """
        if "推送失败" in buffer:
            # 如果中途遭遇推送失败，则将当前单词记录下来，否则就是遇到了未知错误
            w_curr = (
                word_list[current_word_idx][0]
                if current_word_idx < len(word_list)
                else "unknown"
            )

            # 如果当前单词不在推送失败列表，就加入
            if w_curr not in failed_words:
                failed_words.append(w_curr)

            buffer = buffer.replace("推送失败", "")  # 清空缓冲区
        """
        4.3 未查找到释义的情况
        """
        if "未查找到指定释义" in buffer:
            # 将当前单词记录下来
            w_curr = (
                word_list[current_word_idx][0]
                if current_word_idx < len(word_list)
                else "unknown"
            )

            # 如果当前单词不在推送失败列表，就加入
            if w_curr not in failed_words:
                failed_words.append(w_curr)

            buffer = buffer.replace("未查找到指定释义", "")  # 清空缓冲区

        """
        4.4 正常阶段
        """
        if "请输入指定功能喵：" in buffer:
            buffer = ""
            # 如果还有单词要添加就一直调用第一功能
            if current_word_idx < len(word_list):
                send("1", proc)
            else:
                send("q", proc)
        elif "请输入单词喵：" in buffer:
            buffer = ""
            # 如果推送进程未完成，就先给当前单词索引加 1
            if word_sent:
                current_word_idx += 1

            # 检查所有单词是否推送完毕
            if current_word_idx < len(word_list):
                w, h = word_list[current_word_idx]
                sys.stdout.write(
                    f"\n========================================\n[START {current_word_idx + 1}/{len(word_list)}]: {w}\n========================================\n"
                )  # 展示当前的推送单词
                send(w, proc)  # 直接把输入词头送进子进程
                word_sent = True  # 将完成标志位置为 1，代表当前推送进程未完成
            else:
                sys.stdout.write(
                    f"\n========================================\n[FINISHED ALL {len(word_list)} WORDS]\n========================================\n"
                )  # 直接展示推送完的单词数
                send("q", proc)  # 将退出符 q 送进子进程
                word_sent = False  # 将完成标志位置为 0，代表当前推送进程已完成

        elif "请输入语言喵：" in buffer:
            buffer = ""
            send(text=lang, proc=proc)  # 输入语言代码

        elif "请选择音频服务类型喵（默认 Azure）：" in buffer:
            buffer = ""
            send("", proc)  # 默认为 Azure

        elif "是否要作参数微调[y/N]：" in buffer:
            buffer = ""
            send("N", proc)  # EdgeTTS 的参数微调功能，自动化直接屏蔽

        elif "是否返回空值？(y/N)" in buffer:
            buffer = ""
            send("Y", proc)  # 音标查找失败时返回空值的选项，自动化直接全返回空值

        elif "音标查找失败，是否自行输入？[Y/n]" in buffer:
            buffer = ""
            send("n", proc)  # 音标查找失败时自行输入的选项，自动化直接屏蔽

        elif "卡组已就位，是否组装喵？[Y/n]" in buffer:
            buffer = ""
            send("Y", proc)  # 组装一律自动推进

        elif "组装成功喵，是否开始推送？[Y/n]" in buffer:
            buffer = ""
            send("Y", proc)  # 推送一律自动推进

        elif "按回车键继续喵..." in buffer:
            buffer = ""
            send("", proc)  # 自动按回车键输入下一词条
    proc.wait()  # 等待子进程结束
    rc = proc.returncode  # 获取退出代码
    print(f"\n进程结束，退出代码为：{rc}")
    print(f"小结：成功 {success_count}/{len(word_list)}，失败: {len(failed_words)}")
    if failed_words:
        print("推送失败的单词为：", failed_words)
    control_list = anki_check(lang, word_list)  # 检查 Anki 卡组

    # 如果没有缺失卡片、退出代码为 0 且成功数量刚好等于待推送数量，则证明推送完全成功
    if not control_list[1] and rc == 0 and success_count == len(word_list):
        print(f"\n成功导入 {len(word_list)} 张卡片！ 正在将正文标题移至末尾……")
        raw_lines = meaning_path.read_text(
            encoding="utf-8"
        ).splitlines()  # 将正文按行切分
        new_lines = [
            line for line in raw_lines if line.strip() != "# 正文"
        ]  # 把除正文标题外所有的行全部装进新列表
        new_lines.append("# 正文")  # 直接在新列表末尾添加正文标题即可
        new_content = "\n".join(new_lines) + "\n"  # 重新插入回车
        meaning_path.write_text(new_content, encoding="utf-8")  # 写回文件
        print("正文标题移动完成喵！")
        # # 清空单词列表
        # src_path.write_text("", encoding="utf-8")
        # print("成功清空单词列表")
        return True
    else:
        print(
            f"注意喵！还有 {len(control_list[1])} 张卡片未推送完成，正文标题未移动喵！"
        )
        return True
