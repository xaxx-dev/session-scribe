"""Tests that run without the Whisper model, so they work in CI."""

import re
import sys

import pytest

import transcribe


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [
        (0, "0:00:00"),
        (59.9, "0:00:59"),
        (61, "0:01:01"),
        (3 * 3600 + 25 * 60 + 7, "3:25:07"),
    ],
)
def test_fmt_time(seconds, expected):
    assert transcribe.fmt_time(seconds) == expected


def test_pinned_revisions_are_full_commit_hashes():
    # A branch name like "main" could change under us; only a full commit hash pins the files.
    for size, rev in transcribe.PINNED_REVISIONS.items():
        assert re.fullmatch(r"[0-9a-f]{40}", rev), f"{size} is not pinned to a commit"


def run_main(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["transcribe.py", *args])
    return transcribe.main()


def test_missing_audio_file_fails_cleanly(monkeypatch, tmp_path, capsys):
    assert run_main(monkeypatch, str(tmp_path / "nope.wav")) == 1
    assert "File not found" in capsys.readouterr().err


def test_missing_model_refuses_to_download(monkeypatch, tmp_path, capsys):
    audio = tmp_path / "session.wav"
    audio.write_bytes(b"not really audio")
    monkeypatch.setattr(transcribe, "MODELS_DIR", tmp_path / "models")
    monkeypatch.setattr(transcribe, "SESSIONS_DIR", tmp_path / "sessions")

    def no_model_load(*args, **kwargs):
        raise AssertionError("must not load or download a model that isn't in models/")

    monkeypatch.setattr(transcribe, "WhisperModel", no_model_load)

    assert run_main(monkeypatch, str(audio)) == 1
    err = capsys.readouterr().err
    assert "isn't in" in err
    assert transcribe.PINNED_REVISIONS["small"] in err
