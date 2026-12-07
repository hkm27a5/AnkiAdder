import asyncio
import re
from pathlib import Path

import edge_tts

# 选定的音色
VOICE = {
    "jp": "ja-JP-MayuNeural",
    "ja": "ja-JP-MayuNeural",
    "jp1": "ja-JP-NanamiNeural",
    "ja1": "ja-JP-NanamiNeural",
    "fr": "fr-FR-EloiseNeural",
    "fr1": "fr-FR-DeniseNeural",
    "fr2": "fr-FR-VivienneMultilingualNeural",
    "de": "de-DE-GiselaNeural",
    "de1": "de-DE-AmalaNeural",
    "de2": "de-DE-KatjaNeural",
    "de3": "de-DE-SeraphinaMultilingualNeural",
    "ger": "de-DE-AmalaNeural",
    "ko": "ko-KR-SunHiNeural",
    "ru": "ru-RU-DariyaNeural",
    "us": "en-US-AnaNeural",
    "en": "en-US-AnaNeural",
    "uk": "en-GB-MaisieNeural",
    "vn": "vi-VN-HoaiMyNeural",
}


def speed_rate_adapter() -> str | None:
    rate = input("请输入音频速率：")
    if not rate:
        rate = 1.0
    else:
        try:
            rate = float(rate)
        except ValueError:
            print("非法数据，请重试。")
            return None
    if rate <= 0:
        print("非法数据，请重试。")
        return None
    rate = round((rate - 1) * 100)
    if rate >= 0:
        result = f"+{rate}%"
    else:
        result = f"{rate}%"
    return result


def volume_adapter() -> None | str:
    volume = input("请输入音量：")
    if not volume:
        volume = 0
    else:
        volume = int(volume)
    if volume >= 100:
        result = f"+{volume - 100}%"
    elif 0 <= volume < 100:
        result = f"{volume - 100}%"
    else:
        print("非法数据，请重试。")
        return None
    return result


def frequency_adapter() -> None | str:
    frequency = 0
    input_val = input("请输入音调调节参数(Hz)：").strip()
    if input_val:
        frequency = int(input_val)
    if 0 <= frequency <= 150:
        result = f"+{frequency}"
    elif -150 <= frequency < 0:
        result = f"{frequency}"
    else:
        print("非法数据，请重试。")
        return None
    return result


async def pure_edge_tts_save(
    communicate: edge_tts.Communicate, target_path: Path, timeout: float = 30.0
):
    """用 stream 替代垃圾 save()，确保文件句柄在退出时彻底关闭，杜绝句柄占用和卡死"""
    target_path.parent.mkdir(parents=True, exist_ok=True)

    async def _stream_write():
        with open(target_path, "wb") as f:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])

    # 超过 30 秒无响应直接斩杀，防止 edge-tts 无限假死
    await asyncio.wait_for(_stream_write(), timeout=timeout)


async def tts_client(lang: str, text: str, output_dir: Path | str = "./temp"):
    preset_rate = "+0%"
    preset_volume = "+0%"
    preset_pitch = "+0"
    choice = input("是否要作参数微调[y/N]：").strip().upper()
    if choice == "Y":
        while 1:
            preset_rate = speed_rate_adapter()
            if preset_rate:
                break
        while 1:
            preset_volume = volume_adapter()
            if preset_volume:
                break
        while 1:
            preset_pitch = frequency_adapter()
            if preset_pitch:
                break

    voice_name = VOICE[lang]
    # 对用于发音的文本清洗：将斜杠替换为自然停顿的逗号，避免发音引擎朗读出“barre oblique / slash”
    spoken_text = text.replace(" / ", ", ").replace("/", ", ")
    communicate = edge_tts.Communicate(
        text=spoken_text,
        voice=voice_name,
        rate=preset_rate,  # 语速调节，如 "+10%", "-5%"
        pitch=f"{preset_pitch}Hz",  # 音调调节，调高一点会更偏萝莉音，如 "+20Hz"
        volume=preset_volume,  # 音量调节
    )
    # 对文件名清洗非法字符（如斜杠等），避免在 Windows/Linux 写入非法文件路径
    safe_filename = re.sub(r'[\\/*?:"<>|]', "_", text).strip()
    out_dir = Path(output_dir)
    target_path = out_dir / f"{safe_filename}_{voice_name}.mp3"
    out_dir.mkdir(exist_ok=True)
    try:
        await pure_edge_tts_save(
            communicate, target_path=target_path, timeout=30.0
        )  # 保存为本地音频文件
        print(f"音频已生成：{target_path.name}")
        return target_path
    except asyncio.TimeoutError:
        print("EdgeTTS 响应超时卡死，已自动斩杀喵！")
    except Exception as e:
        print(f"音频生成失败：{e}")
    # 如果中途报错生成了半截损坏文件，随手清理
    if target_path.exists():
        target_path.unlink(missing_ok=True)
    return None
