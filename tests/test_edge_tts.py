import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import modules.edge_tts_service.utils as edge_utils
from modules.edge_tts_service import tts_client
import modules.anki.interface as anki_interface


class TestAdapters:
    def test_speed_rate_adapter_faster(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "1.25")
        assert edge_utils.speed_rate_adapter() == "+25%"

    def test_speed_rate_adapter_slower(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "0.85")
        assert edge_utils.speed_rate_adapter() == "-15%"

    def test_speed_rate_adapter_default_speed(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "1.0")
        assert edge_utils.speed_rate_adapter() == "+0%"

    def test_speed_rate_adapter_illegal_zero(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "0")
        assert edge_utils.speed_rate_adapter() is None

    def test_speed_rate_adapter_illegal_negative(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "-1.5")
        assert edge_utils.speed_rate_adapter() is None

    def test_volume_adapter_louder(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "120")
        assert edge_utils.volume_adapter() == "+20%"

    def test_volume_adapter_exact_100(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "100")
        assert edge_utils.volume_adapter() == "+0%"

    def test_volume_adapter_quieter(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "80")
        assert edge_utils.volume_adapter() == "-20%"

    def test_volume_adapter_zero(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "0")
        assert edge_utils.volume_adapter() == "-100%"

    def test_volume_adapter_illegal_negative(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "-10")
        assert edge_utils.volume_adapter() is None


class TestPureEdgeTTSSave:
    def test_pure_edge_tts_save_success(self, tmp_path):
        target = tmp_path / "audio" / "test.mp3"

        mock_communicate = MagicMock()

        async def fake_stream():
            yield {"type": "not_audio", "data": b"ignore"}
            yield {"type": "audio", "data": b"sample_audio_part1_"}
            yield {"type": "audio", "data": b"sample_audio_part2"}

        mock_communicate.stream = fake_stream

        asyncio.run(
            edge_utils.pure_edge_tts_save(
                mock_communicate, target_path=target, timeout=5.0
            )
        )
        assert target.exists()
        assert target.read_bytes() == b"sample_audio_part1_sample_audio_part2"

    def test_pure_edge_tts_save_timeout(self, tmp_path):
        target = tmp_path / "timeout.mp3"
        mock_communicate = MagicMock()

        async def hanging_stream():
            await asyncio.sleep(1.0)
            yield {"type": "audio", "data": b"too_late"}

        mock_communicate.stream = hanging_stream

        with pytest.raises(asyncio.TimeoutError):
            asyncio.run(
                edge_utils.pure_edge_tts_save(
                    mock_communicate, target_path=target, timeout=0.05
                )
            )


class TestTTSClient:
    def test_tts_client_default_pitch_zero(self, tmp_path, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "N")

        captured_kwargs = {}

        def mock_init(self, text, voice, rate, pitch, volume):
            captured_kwargs["text"] = text
            captured_kwargs["voice"] = voice
            captured_kwargs["rate"] = rate
            captured_kwargs["pitch"] = pitch
            captured_kwargs["volume"] = volume

        async def fake_save(comm, target_path, timeout=30.0):
            target_path.write_bytes(b"dummy_mp3")

        with patch("edge_tts.Communicate.__init__", mock_init), patch(
            "modules.edge_tts_service.utils.pure_edge_tts_save", fake_save
        ):
            result = asyncio.run(tts_client("fr", "bonjour", output_dir=tmp_path))

        assert result == tmp_path / "bonjour_fr-FR-EloiseNeural.mp3"
        assert result.exists()
        assert captured_kwargs["rate"] == "+0%"
        assert captured_kwargs["volume"] == "+0%"
        assert captured_kwargs["pitch"] == "+0Hz"
        assert captured_kwargs["voice"] == "fr-FR-EloiseNeural"

    def test_tts_client_fine_tune_positive_pitch(self, tmp_path, monkeypatch):
        inputs = iter(["Y", "1.1", "120", "20"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))

        captured_kwargs = {}

        def mock_init(self, text, voice, rate, pitch, volume):
            captured_kwargs["text"] = text
            captured_kwargs["voice"] = voice
            captured_kwargs["rate"] = rate
            captured_kwargs["pitch"] = pitch
            captured_kwargs["volume"] = volume

        async def fake_save(comm, target_path, timeout=30.0):
            target_path.write_bytes(b"dummy_mp3")

        with patch("edge_tts.Communicate.__init__", mock_init), patch(
            "modules.edge_tts_service.utils.pure_edge_tts_save", fake_save
        ):
            result = asyncio.run(tts_client("de", "Apfel", output_dir=tmp_path))

        assert result == tmp_path / "Apfel_de-DE-AmalaNeural.mp3"
        assert captured_kwargs["rate"] == "+10%"
        assert captured_kwargs["volume"] == "+20%"
        assert captured_kwargs["pitch"] == "+20Hz"

    def test_tts_client_fine_tune_negative_pitch(self, tmp_path, monkeypatch):
        inputs = iter(["Y", "0.9", "90", "-15"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))

        captured_kwargs = {}

        def mock_init(self, text, voice, rate, pitch, volume):
            captured_kwargs["text"] = text
            captured_kwargs["voice"] = voice
            captured_kwargs["rate"] = rate
            captured_kwargs["pitch"] = pitch
            captured_kwargs["volume"] = volume

        async def fake_save(comm, target_path, timeout=30.0):
            target_path.write_bytes(b"dummy_mp3")

        with patch("edge_tts.Communicate.__init__", mock_init), patch(
            "modules.edge_tts_service.utils.pure_edge_tts_save", fake_save
        ):
            result = asyncio.run(tts_client("jp", "neko", output_dir=tmp_path))

        assert result == tmp_path / "neko_ja-JP-NanamiNeural.mp3"
        assert captured_kwargs["rate"] == "-10%"
        assert captured_kwargs["volume"] == "-10%"
        assert captured_kwargs["pitch"] == "-15Hz"

    def test_tts_client_timeout_cleans_up(self, tmp_path, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "N")

        async def timeout_save(comm, target_path, timeout=30.0):
            target_path.write_bytes(b"corrupted_partial_data")
            raise asyncio.TimeoutError()

        with patch(
            "modules.edge_tts_service.utils.pure_edge_tts_save", timeout_save
        ):
            result = asyncio.run(
                tts_client("fr", "test_timeout", output_dir=tmp_path)
            )

        assert result is None
        expected_file = tmp_path / "test_timeout_fr-FR-EloiseNeural.mp3"
        assert not expected_file.exists()

    def test_tts_client_generic_error_cleans_up(self, tmp_path, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "N")

        async def error_save(comm, target_path, timeout=30.0):
            target_path.write_bytes(b"corrupted_partial_data")
            raise RuntimeError("Network disconnection")

        with patch("modules.edge_tts_service.utils.pure_edge_tts_save", error_save):
            result = asyncio.run(
                tts_client("fr", "test_error", output_dir=tmp_path)
            )

        assert result is None
        expected_file = tmp_path / "test_error_fr-FR-EloiseNeural.mp3"
        assert not expected_file.exists()


class TestInterfaceFetchAudio:
    def test_fetch_audio_expressions_success(self, tmp_path, monkeypatch):
        dummy_audio = tmp_path / "salut_fr-FR-EloiseNeural.mp3"
        dummy_audio.write_bytes(b"audio_bytes")

        monkeypatch.setattr(
            "modules.anki.interface.tts_client",
            AsyncMock(return_value=dummy_audio),
        )
        monkeypatch.setattr("builtins.input", lambda _: "Y")
        monkeypatch.setattr(
            "modules.anki.interface.push_to_anki", lambda payload, choice: True
        )
        moved_paths = []
        monkeypatch.setattr(
            "modules.anki.interface.audio_mover.main",
            lambda src_path: moved_paths.append(src_path),
        )

        payload = {
            "params": {
                "note": {
                    "modelName": "Français expressions",
                    "fields": {"Lemma": "salut"},
                }
            }
        }

        res = anki_interface.fetch_audio(payload, "fr", "salut")
        assert res is True
        assert (
            payload["params"]["note"]["fields"]["Lemma"]
            == "salut[sound:salut_fr-FR-EloiseNeural.mp3]"
        )
        assert moved_paths == [dummy_audio]

    def test_fetch_audio_regular_card_push_rejected(self, tmp_path, monkeypatch):
        dummy_audio = tmp_path / "pomme_fr-FR-EloiseNeural.mp3"
        dummy_audio.write_bytes(b"audio_bytes")

        monkeypatch.setattr(
            "modules.anki.interface.tts_client",
            AsyncMock(return_value=dummy_audio),
        )
        monkeypatch.setattr("builtins.input", lambda _: "n")
        monkeypatch.setattr(
            "modules.anki.interface.push_to_anki", lambda payload, choice: False
        )

        payload = {
            "params": {
                "note": {
                    "modelName": "Français nouns",
                    "fields": {"Lemma": "la pomme", "IPA": "/pɔm/"},
                }
            }
        }

        res = anki_interface.fetch_audio(payload, "fr", "la pomme")
        assert res is False
        assert (
            payload["params"]["note"]["fields"]["IPA"]
            == "/pɔm/[sound:pomme_fr-FR-EloiseNeural.mp3]"
        )
        # Verify temporary audio file was deleted when push was rejected
        assert not dummy_audio.exists()

    def test_fetch_audio_generation_failed(self, monkeypatch):
        monkeypatch.setattr(
            "modules.anki.interface.tts_client", AsyncMock(return_value=None)
        )
        payload = {
            "params": {
                "note": {
                    "modelName": "Français nouns",
                    "fields": {"Lemma": "la pomme", "IPA": "/pɔm/"},
                }
            }
        }
        res = anki_interface.fetch_audio(payload, "fr", "la pomme")
        assert res is False
