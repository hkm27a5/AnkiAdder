import shutil
from pathlib import Path

pathlib = {
    "Ankiaudio": Path("C:/Users/HKEri/AppData/Roaming/Anki2/账户 1/collection.media/")
}


def main(src_path: Path) -> None:
    target_path = pathlib["Ankiaudio"] / src_path.name  # 定位移动后的路径
    target_path.parent.mkdir(parents=True, exist_ok=True)  # 确保该目录存在
    # 如果没有传入空值且路径存在
    if src_path and src_path.exists():
        shutil.move(src=src_path, dst=target_path)  # 移动文件，若文件已存在则覆盖
