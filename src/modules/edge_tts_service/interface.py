import asyncio
import sys
from pathlib import Path
from .utils import tts_client


def main():
    while 1:
        lang = input("请输入目标语言喵：")
        if lang.strip().capitalize() == "Q":
            return False
        while 1:
            word = input("请输入单词喵：")
            if word.strip().capitalize() == "Q" or word.strip().capitalize() == "CL":
                break
            asyncio.run(main=tts_client(lang=lang, text=word, output_dir="./"))
