"""
CatCodeDidi ke browser feature ke automatic tests.

Koi asli browser nahi khulta, koi mic/speaker/Gemini call nahi hoti.
Sab kuch mock hai.

Kahan rakhna hai:  CatCodeDidi/tests/test_browser_routing.py
Kaise chalana hai: pytest -q tests/test_browser_routing.py
"""

import os
import sys
from unittest.mock import MagicMock

import pytest

# Project ka root folder path mein jodo, taaki `import main` chale
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

import browser  # noqa: E402
import data  # noqa: E402
import main  # noqa: E402


# ---------------------------------------------------------------
# Helper: har test se pehle asli functions ko mock se badal do
# ---------------------------------------------------------------
@pytest.fixture
def fake_actions(monkeypatch):
    """Ye sab functions asli kaam nahi karenge, bas record karenge ki call hue ya nahi."""
    fake_open_website = MagicMock()
    fake_open_application = MagicMock(return_value="app opened")
    fake_open_browser_menu = MagicMock()
    fake_ask_gemini = MagicMock(return_value="gemini ka jawab")

    monkeypatch.setattr(main.browser, "open_website", fake_open_website)
    monkeypatch.setattr(main.commands, "open_application", fake_open_application)
    monkeypatch.setattr(main.commands, "open_browser_menu", fake_open_browser_menu)
    monkeypatch.setattr(main.gemini_ai, "ask_gemini", fake_ask_gemini)

    return {
        "open_website": fake_open_website,
        "open_application": fake_open_application,
        "open_browser_menu": fake_open_browser_menu,
        "ask_gemini": fake_ask_gemini,
    }


# ---------------------------------------------------------------
# Test 1: "open deadshot on browser" -> website khule
# ---------------------------------------------------------------
@pytest.mark.parametrize(
    "spoken_command, expected_site",
    [
        ("open deadshot on browser", "deadshot"),
        ("open github on website", "github"),
        ("open youtube on web", "youtube"),
        ("Open Deadshot On Browser", "deadshot"),
    ],
)
def test_website_command_routes_to_open_website(fake_actions, spoken_command, expected_site):
    reply = main.handle_user_input(spoken_command)

    fake_actions["open_website"].assert_called_once_with(expected_site)
    fake_actions["open_application"].assert_not_called()
    fake_actions["ask_gemini"].assert_not_called()
    assert expected_site in reply.lower()


def test_empty_website_name_returns_friendly_reply(fake_actions):
    reply = main.handle_user_input("open on browser")

    fake_actions["open_website"].assert_not_called()
    assert reply == "Kaunsi website kholni hai?"


def test_open_website_failure_returns_safe_reply(fake_actions):
    fake_actions["open_website"].side_effect = RuntimeError("browser crash")

    reply = main.handle_user_input("open deadshot on browser")

    assert "dikkat" in reply.lower()


# ---------------------------------------------------------------
# Test 2: "open chrome" -> purana app opener
# ---------------------------------------------------------------
@pytest.mark.parametrize("app_command, expected_app", [
    ("open chrome", "chrome"),
    ("open notepad", "notepad"),
])
def test_plain_open_command_goes_to_app_opener(fake_actions, app_command, expected_app):
    reply = main.handle_user_input(app_command)

    fake_actions["open_application"].assert_called_once_with(expected_app)
    fake_actions["open_website"].assert_not_called()
    assert reply == "app opened"


# ---------------------------------------------------------------
# Test 3: "open browser menu" -> menu khule, website nahi
# Data.py ki list ka HAR phrase check hota hai, sirf ek nahi.
# ---------------------------------------------------------------
BROWSER_MENU_PHRASES = list(dict.fromkeys(
    ["open browser menu"] + list(data.open_browser_menu_commands)
))


@pytest.mark.parametrize("menu_phrase", BROWSER_MENU_PHRASES)
def test_browser_menu_phrases_are_not_hijacked(fake_actions, menu_phrase):
    main.handle_user_input(menu_phrase)

    fake_actions["open_website"].assert_not_called()
    fake_actions["open_browser_menu"].assert_called_once()


# ---------------------------------------------------------------
# Test 4: "python kya hai" -> Gemini jawab de
# ---------------------------------------------------------------
@pytest.mark.parametrize("question", [
    "python kya hai",
    "python web development kya hai",
    "open london web series",
])
def test_normal_question_goes_to_gemini_or_not_to_website(fake_actions, question):
    main.handle_user_input(question)

    fake_actions["open_website"].assert_not_called()


def test_normal_question_gets_gemini_reply(fake_actions):
    reply = main.handle_user_input("python kya hai")

    fake_actions["ask_gemini"].assert_called_once_with("python kya hai")
    assert reply == "gemini ka jawab"


# ---------------------------------------------------------------
# browser.py ke andar ka flow (Playwright poora mock hai)
# ---------------------------------------------------------------
def make_fake_playwright(final_url):
    """Aisa nakli Playwright banata hai jisme page.url = final_url ho."""
    fake_page = MagicMock()
    fake_page.url = final_url

    fake_context = MagicMock()
    fake_context.new_page.return_value = fake_page

    fake_chrome = MagicMock()
    fake_chrome.new_context.return_value = fake_context

    fake_play = MagicMock()
    fake_play.chromium.launch.return_value = fake_chrome

    fake_manager = MagicMock()
    fake_manager.__enter__.return_value = fake_play
    fake_manager.__exit__.return_value = False  # errors ko dabana nahi hai
    return fake_manager, fake_page


def test_direct_site_open_skips_redirect_notice_check(monkeypatch, capsys):
    """Site seedha khul gayi: 5 second wala redirect-notice check chalna hi nahi chahiye."""
    fake_manager, fake_page = make_fake_playwright("https://deadshot.io/")
    monkeypatch.setattr(browser, "sync_playwright", lambda: fake_manager)

    browser.open_website("deadshot")

    fake_page.get_by_text.assert_not_called()      # redirect notice dhundha hi nahi
    fake_page.wait_for_selector.assert_not_called()  # h3 ka 15 second wait bhi nahi
    assert "Successfully Opened new tab!!" in capsys.readouterr().out


def test_redirect_notice_path_prints_success(monkeypatch, capsys):
    """Redirect notice aaya aur click ho gaya: success print ho, 'Couldn't Find' nahi."""
    fake_manager, fake_page = make_fake_playwright("https://www.google.com/url?q=https://deadshot.io")
    monkeypatch.setattr(browser, "sync_playwright", lambda: fake_manager)

    browser.open_website("deadshot")

    output = capsys.readouterr().out
    assert "Successfully Opened new tab!!" in output
    assert "Couldn't Find Search Result" not in output
    fake_page.wait_for_selector.assert_not_called()


def test_google_url_contains_search_keyword(monkeypatch):
    fake_manager, fake_page = make_fake_playwright("https://deadshot.io/")
    monkeypatch.setattr(browser, "sync_playwright", lambda: fake_manager)

    browser.open_website("my project")

    visited_url = fake_page.goto.call_args[0][0]
    assert "q=my+project" in visited_url
    assert "btnI=1" in visited_url