import sys
from pathlib import Path

# 将 src 目录加入搜索路径（parents[1] 即为 src 目录）
SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import modules.anki.interface as anki
import modules.anki.markdown_parser as parser
import modules.automation_service.interface as automation
import modules.console.utils as console
import modules.edge_tts_service.interface as edgeTTS


def temporary_interface():
    text = input("请输入文本：").strip()
    user_choice = text.upper()
    if user_choice == "Q":
        return False
    print(parser.ruby_parser(text))
    return True


def user_interface() -> None:
    while 1:
        console.clear_screen()
        print(
            "欢迎来到英梨梨的综合作业系统喵，目前功能有：\n1. 添加 Anki 闪卡\n2. 振假名处理器\n3. Edge TTS 独立调用\n4. 全自动化处理"
        )
        util = input("请输入指定功能喵：")
        match util:
            case "1":
                while anki.main():
                    pass
            case "2":
                while temporary_interface():
                    pass
            case "3":
                while edgeTTS.main():
                    pass
            case "4":
                while automation.main():
                    pass
            case "q":
                break
            case _:
                print("未知功能")
                console.pause()


if __name__ == "__main__":
    user_interface()
