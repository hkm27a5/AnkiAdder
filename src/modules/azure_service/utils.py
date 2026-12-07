import json
import re
from pathlib import Path

import azure.cognitiveservices.speech as AzureService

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

config_file = Path(__file__).resolve().parents[3] / "config" / "azure.json"
output_dir = Path(__file__).resolve().parents[3] / "temp"


def audio_generator(lemma: str, lang: str) -> Path | None:
    # 读取密钥和终结点
    with open(file=config_file, mode="r", encoding="utf-8") as f:
        obj = json.load(fp=f)
    speech_config = AzureService.SpeechConfig(
        subscription=obj["speech_key"], endpoint=obj["endpoint"]
    )

    # 对用于发音的文本清洗：将斜杠替换为自然停顿的逗号，避免发音引擎朗读出“barre oblique / slash”
    lemma = lemma.replace(" / ", ", ").replace("/", ", ")

    # 对文件名清洗非法字符（如斜杠等），避免在 Windows/Linux 写入非法文件路径
    safe_filename = re.sub(r'[\\/*?:"<>|]', "_", lemma).strip()

    # 设置输出文件名
    output_file = output_dir / f"{safe_filename}_{VOICE[lang]}.mp3"
    output_dir.mkdir(parents=True, exist_ok=True)  # 确保文件夹存在
    # audio_config = AzureService.audio.AudioOutputConfig(filename=str(output_file))
    # 设置输出格式
    speech_config.set_speech_synthesis_output_format(
        AzureService.SpeechSynthesisOutputFormat.Audio24Khz96KBitRateMonoMp3
    )
    # 设置音色
    speech_config.speech_synthesis_voice_name = VOICE[lang]
    # 开始生成音频
    speech_synthesizer = AzureService.SpeechSynthesizer(
        speech_config=speech_config, audio_config=None
    )
    speech_synthesis_result = speech_synthesizer.speak_text_async(text=lemma).get()
    if (
        speech_synthesis_result.reason
        == AzureService.ResultReason.SynthesizingAudioCompleted
    ):
        print("音频生成成功。")
        with open(file=output_file, mode="wb") as opt_f:
            opt_f.write(speech_synthesis_result.audio_data)
        return output_file
    else:
        cancellation_details = speech_synthesis_result.cancellation_details
        print(f"音频生成失败，原因为{cancellation_details.reason}")
        if (
            cancellation_details.reason == AzureService.CancellationReason.Error
            and cancellation_details.error_details
        ):
            print(f"错误详细: {cancellation_details.error_details}")
        output_file.unlink(missing_ok=True)
        return None
