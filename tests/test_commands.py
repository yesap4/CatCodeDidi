import os
from unittest.mock import patch

import commands
import data
import main


def test_dictation_is_appended_to_file_and_typed(tmp_path, monkeypatch):
    assert commands.DICTATION_FILE == os.path.join(
        commands.PROJECT_FOLDER, "dictation.txt"
    )
    dictation_file = tmp_path / "dictation.txt"
    monkeypatch.setattr(commands, "DICTATION_FILE", str(dictation_file))
    phrases = [f"spoken phrase {index}" for index in range(len(data.dicate_commands))]
    phrase_iterator = iter(phrases)
    monkeypatch.setattr(
        commands.speech, "listen_to_user", lambda: next(phrase_iterator)
    )
    typed_text = []
    monkeypatch.setattr(
        commands.pyautogui,
        "write",
        lambda text, interval: typed_text.append((text, interval)),
    )

    with patch("builtins.print"):
        replies = [main.handle_user_input(trigger) for trigger in data.dicate_commands]

    assert dictation_file.read_text(encoding="utf-8") == (
        "".join(f"{phrase}\n" for phrase in phrases)
    )
    assert typed_text == [
        (phrase, 0.02) for phrase in phrases
    ]
    assert replies == [
        "Dictation saved to dictation.txt and typed, Maalik."
    ] * len(data.dicate_commands)


def test_empty_dictation_is_not_saved_or_typed(tmp_path, monkeypatch):
    dictation_file = tmp_path / "dictation.txt"
    monkeypatch.setattr(commands, "DICTATION_FILE", str(dictation_file))
    monkeypatch.setattr(commands.speech, "listen_to_user", lambda: "   ")
    typed_text = []
    monkeypatch.setattr(
        commands.pyautogui,
        "write",
        lambda text, interval: typed_text.append((text, interval)),
    )

    with patch("builtins.print"):
        reply = commands.dictate_text()

    assert reply == "I could not understand the dictation, Maalik."
    assert not dictation_file.exists()
    assert typed_text == []


def test_volume_functions_keep_step_and_endpoint_actions_separate(monkeypatch):
    pressed_keys = []
    monkeypatch.setattr(
        commands.pyautogui,
        "press",
        lambda key, presses=1: pressed_keys.append((key, presses)),
    )

    commands.Increase_volume()
    commands.Decrease_volume()
    commands.Increase_volume_to_100()
    commands.Decrease_volume_to_0()

    assert pressed_keys == [
        ("volumeup", 1),
        ("volumedown", 1),
        ("volumeup", 100),
        ("volumedown", 100),
    ]


def test_volume_endpoint_phrases_are_routed(monkeypatch):
    calls = []
    monkeypatch.setattr(
        commands, "Increase_volume_to_100", lambda: calls.append("up")
    )
    monkeypatch.setattr(
        commands, "Decrease_volume_to_0", lambda: calls.append("down")
    )

    for phrase in (
        "volume 100",
        "full volume",
        "volume 0",
        "sound band karo",
    ):
        main.handle_user_input(phrase)

    assert calls == ["up", "up", "down", "down"]
