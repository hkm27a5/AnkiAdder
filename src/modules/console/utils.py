import os


# 清理终端屏幕
def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


# 暂停等待用户查看日志，避免清屏刷掉相关错误消息
def pause(prompt: str = "\n按回车键继续喵...") -> None:
    input(prompt)
