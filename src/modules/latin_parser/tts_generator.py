import re
from pathlib import Path

import httpx

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64;x64) "
        "AppleWebKit/537.36 (KHTML, likeGecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

# 测试用 Payload
test_ssml_content = """<speak><!-- 形容词 līber：仅长音节 li- 变慢，末音节 -ber 保持常速或轻快 -->
<prosody rate="-30%"><phoneme alphabet="ipa" ph="ˈliː">li</phoneme></prosody><phoneme alphabet="ipa" ph="bɛr">ber</phoneme>

<break time="500ms"/>

<!-- 名词 liber：首音节使用短元音且不减速 -->
<prosody rate="+15%"><phoneme alphabet="ipa" ph="lɪ">li</phoneme></prosody><phoneme alphabet="ipa" ph="bɛr">ber</phoneme></speak>"""
test_json = {
    "ssml": test_ssml_content,
    "voice": "Bianca",
    "provider": "amazon",
    "voiceType": "generative",
    "language": "it-IT",
    "promptMode": "strict",
    "speakingRate": 1.0,
}


def post_url(ipa: str):
    # 匹配紧挨着长音符号 ː（或普通冒号 :）的前一个字符，并将它重复一次：
    res = re.sub(r"(.)[ː:]", r"\1\1", ipa.strip("[]/ "))
    print(res)
    json_data = {
        "phoneme": res,
        "alphabet": "ipa",
        "voice": "Bianca",
        # "voice": "Suvi",
        "provider": "amazon",
        "voiceType": "neural",
        "language": "it-IT",
        # "language": "fi-FI",
        "promptMode": "strict",
        "speakingRate": 0.8,
    }

    resp = httpx.post(
        url="https://api.capyschool.com/v1/public/speech/synthesize",
        json=json_data,
        headers=headers,
        follow_redirects=True,
        timeout=15.0,
    )
    return resp


def get_content(target_url: str, lemma: str):
    # 确保目录存在，如不存在则自动创建
    output_file = Path(__file__).resolve().parents[3] / "temp" / f"Latin_{lemma}.mp3"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # 发起 GET 请求下载文件
    with httpx.stream(
        method="GET", url=target_url, follow_redirects=True, timeout=30.0
    ) as resp:
        resp.raise_for_status()  # 确保状态正常

        # 分块写入本地文件
        with open(file=output_file, mode="wb") as f:
            for chunk in resp.iter_bytes(chunk_size=8192):
                if chunk:
                    f.write(chunk)

    print(f"音频已下载：{output_file}")
    return output_file


if __name__ == "__main__":
    ipa = input("请输入音标：")
    # ipa = ipa.strip("[]/ ")
    # print(ipa.split("ː"))
    resp = post_url(ipa)
    print(resp.json())
    lemma = input("请输入词头：")
    get_content(target_url=resp.json()["url"], lemma=lemma)
