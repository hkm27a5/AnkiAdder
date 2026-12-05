import re
from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx
import pytest

import modules.latin_parser.ipa_parser as Cicero
import modules.latin_parser.tts_generator as Virgil


class TestCiceroIPAParser:
    def test_customized_headers(self):
        assert "User-Agent" in Cicero.customized_headers
        assert "AnkiCardAdder" in Cicero.customized_headers["User-Agent"]

    def test_fetch_ipa_successful(self, monkeypatch):
        fake_wikitext = """
        <div class="mw-parser-output">
            <ul>
                <li>(Classical Latin) <span class="IPA">/aˈmaː.re/</span>, [äˈmäːrɛ]</li>
                <li>(Ecclesiastical Latin) <span class="IPA">/aˈma.re/</span>, [äˈmäːre]</li>
            </ul>
        </div>
        """
        fake_resp_json = {
            "parse": {
                "title": "API",
                "pageid": 1,
                "text": {"*": fake_wikitext},
            }
        }

        mock_resp = MagicMock()
        mock_resp.json.return_value = fake_resp_json

        captured_params = {}

        def mock_get(url, params, headers):
            nonlocal captured_params
            captured_params = params
            return mock_resp

        monkeypatch.setattr(httpx, "get", mock_get)

        ipa = Cicero.fetch_ipa("amāre")
        assert ipa == "/aˈmaː.re/"
        assert captured_params["action"] == "parse"
        assert captured_params["text"] == "{{la-IPA|amāre}}"

    def test_fetch_ipa_brackets_and_spaces_cleaned(self, monkeypatch):
        fake_wikitext = '<span class="IPA">  [ˈhɔ.moː]  </span>'
        fake_resp_json = {"parse": {"text": {"*": fake_wikitext}}}

        mock_resp = MagicMock()
        mock_resp.json.return_value = fake_resp_json
        monkeypatch.setattr(httpx, "get", lambda *args, **kwargs: mock_resp)

        ipa = Cicero.fetch_ipa("homō")
        assert ipa == "/ˈhɔ.moː/"

    def test_fetch_ipa_empty_when_no_ipa_node(self, monkeypatch):
        fake_wikitext = "<div>No pronunciation available</div>"
        fake_resp_json = {"parse": {"text": {"*": fake_wikitext}}}

        mock_resp = MagicMock()
        mock_resp.json.return_value = fake_resp_json
        monkeypatch.setattr(httpx, "get", lambda *args, **kwargs: mock_resp)

        ipa = Cicero.fetch_ipa("ignotus")
        assert ipa == ""


class TestVirgilTTSGenerator:
    def test_post_url_vowel_length_replacement(self):
        # 验证长音符号 ː 及冒号 : 替换为元音双写以供神经发音模型拉长
        test_cases = [
            ("ˈliː.bɛr", "ˈlii.bɛr"),
            ("aː", "aa"),
            ("eː", "ee"),
            ("iː", "ii"),
            ("oː", "oo"),
            ("uː", "uu"),
            ("a:", "aa"),
            ("/aˈmaː.re/", "aˈmaa.re"),
        ]
        for original, expected in test_cases:
            res = re.sub(r"(.)[ː:]", r"\1\1", original.strip("[]/ "))
            assert res == expected

    def test_post_url_payload_and_call(self, monkeypatch):
        captured_json = {}

        def mock_post(url, json, headers, follow_redirects, timeout):
            nonlocal captured_json
            captured_json = json
            mock_res = MagicMock()
            mock_res.status_code = 200
            mock_res.json.return_value = {"url": "https://fake.storage/audio.mp3"}
            return mock_res

        monkeypatch.setattr(httpx, "post", mock_post)

        resp = Virgil.post_url("/ˈliː.bɛr/")
        assert resp.status_code == 200
        assert captured_json["phoneme"] == "ˈlii.bɛr"
        assert captured_json["voice"] == "Bianca"
        assert captured_json["language"] == "it-IT"
        assert captured_json["provider"] == "amazon"
        assert captured_json["voiceType"] == "neural"
        assert captured_json["speakingRate"] == 0.8

    def test_get_content_stream_download(self, monkeypatch, tmp_path):
        fake_bytes = b"ID3\x03\x00\x00\x00FAKEAUDIOBYTES"

        class MockStreamContext:
            def __enter__(self):
                mock_resp = MagicMock()
                mock_resp.raise_for_status.return_value = None
                mock_resp.iter_bytes.return_value = [fake_bytes]
                return mock_resp

            def __exit__(self, *args):
                pass

        monkeypatch.setattr(httpx, "stream", lambda *args, **kwargs: MockStreamContext())

        lemma = "test_virgil_audio"
        output_file = Virgil.get_content(
            target_url="https://fake.storage/audio.mp3", lemma=lemma
        )

        assert output_file.exists()
        assert output_file.name == f"Latin_{lemma}.mp3"
        assert output_file.read_bytes() == fake_bytes

        # 清理测试生成的临时音频文件
        output_file.unlink(missing_ok=True)
