import commands
import gemini_ai
import personality
import speech
import wakeword
from config import BOT_NAME
import data
import browser
import re
import sys



def open_website_reply(lowered_input):
    search_keyword = re.sub(
        r"\b(?:open|on website|on web|on browser|website pe|website par|"
        r"browser me|browser pe|web pe|website|browser|web)\b",
        " ",
        lowered_input,
    )
    search_keyword = " ".join(search_keyword.split())

    if not search_keyword:
        return "Kaunsi website kholni hai?"

    try:
        if not browser.open_website(search_keyword):
            return "Maalik, website kholne mein dikkat aa gayi."
        return f"Thik hai Maalik, {search_keyword} khol rahi hu."
    except Exception:
        return "Maalik, website kholne mein dikkat aa gayi."

def browser_agent_reply(mode, instruction):
    if not instruction:
        return "Maalik, browser mein kya karna hai?"
    try:
        import browser_agent 
        return browser_agent.run_browser_command(mode, instruction)
    except Exception as error:
        print(f"Browser agent error: {error}")
        return "Maalik, browser agent mein dikkat aa gayi."


def handle_user_input(user_input):
    words = user_input.split()
    if not words:
        return ""

    first_word = words[0].lower()
    lowered_input = user_input.lower()
    keyboard_commands = (
        data.open_new_tab_commands + data.close_tab_commands
        + data.open_history_commands + data.open_bookmarks_commands
        + data.open_browser_menu_commands + data.open_dev_tools_commands
        + data.open_private_window_commands + data.refresh_page_commands
    )
    is_keyboard = False
    if lowered_input.strip() in keyboard_commands:
        is_keyboard = True


    if first_word in data.browser_commands and not is_keyboard:
        # For click and search we send the whole sentence
        if first_word == "click" or first_word == "search":
            instruction = user_input
        else:
            instruction = " ".join(words[1:])

        return browser_agent_reply(first_word, instruction)

    # Check if the user wants to open a website
    is_website_command = False
    if first_word == "open":
        for phrase in data.website_commands:
            if re.search(rf"\b{re.escape(phrase)}\b", lowered_input):
                is_website_command = True

    if is_website_command:
        return open_website_reply(lowered_input)          

    elif first_word == "open" and len(words) > 1 and not is_keyboard:
        return commands.open_application(" ".join(words[1:]))   

    elif first_word == "close" and len(words) > 1 and not is_keyboard:
        return commands.close_application(" ".join(words[1:]))   
    elif "screenshot" in user_input.lower():
        return commands.take_screenshot()

    elif commands.is_creator_question(user_input):
        return "Mere Creator Anant Hai!"

    elif first_word == "mute":
        speech.set_muted(True)
        print("Voice turned off. Say 'unmute' to turn it back on.")
        return ""

    elif first_word == "unmute":
        speech.set_muted(False)
        return "Maalik, ab mai phir se bol sakti hu!"

    elif user_input.strip().lower() in data.increase_volume_to_100_commands:
        commands.Increase_volume_to_100()

    elif user_input.strip().lower() in data.decrease_volume_to_0_commands:
        commands.Decrease_volume_to_0()

    elif user_input.strip().lower() in data.increase_volume_commands:
        commands.Increase_volume()

    elif user_input.strip().lower() in data.decrease_volume_commands:
        commands.Decrease_volume()

    elif user_input.strip().lower() in data.open_new_tab_commands:
        commands.open_new_tab()

    elif user_input.strip().lower() in data.close_tab_commands:
        commands.close_tab()

    elif user_input.strip().lower() in data.open_browser_menu_commands:
        commands.open_browser_menu()

    elif user_input.strip().lower() in data.zoom_in_commands:
        commands.zoom_in()

    elif user_input.strip().lower() in data.zoom_out_commands:
        commands.zoom_out()

    elif user_input.strip().lower() in data.refresh_page_commands:
        commands.refresh_page()

    elif user_input.strip().lower() in data.next_tab_commands:
        commands.switch_to_next_tab()

    elif user_input.strip().lower() in data.previous_tab_commands:
        commands.switch_to_previous_tab()

    elif user_input.strip().lower() in data.open_history_commands:
        commands.open_history()

    elif user_input.strip().lower() in data.open_bookmarks_commands:
        commands.open_bookmarks()

    elif user_input.strip().lower() in data.go_back_commands:
        commands.go_back()

    elif user_input.strip().lower() in data.go_forward_commands:
        commands.go_forward()

    elif user_input.strip().lower() in data.open_dev_tools_commands:
        commands.open_dev_tools()

    elif user_input.strip().lower() in data.toggle_full_screen_commands:
        commands.toggle_full_screen()

    elif user_input.strip().lower() in data.open_private_window_commands:
        commands.open_private_window()

    elif user_input.strip().lower() in data.scroll_up_commands:
        commands.scroll_up()

    elif user_input.strip().lower() in data.scroll_down_commands:
        commands.scroll_down()

    elif user_input.strip().lower() in data.scoll_to_top_commands:
        commands.scroll_to_top()

    elif user_input.strip().lower() in data.scoll_to_end_commands:
        commands.scroll_to_bottom()

    elif user_input.strip().lower() in data.dicate_commands:
        return commands.dictate_text()

    elif user_input.strip().lower() in data.development_mode_commands:
        commands.start_development_mode()

    elif user_input.strip().lower() in data.study_mode_commands:
        commands.start_study_mode()
    elif user_input.strip().lower() in data.chill_mode_commands:
        commands.start_chill_mode()
    else:
        return gemini_ai.ask_gemini(user_input)

def show_and_speak(reply):
    if not reply:
        return

    print(f"\n{BOT_NAME}: {reply}")
    speech.speak(speech.clean_for_speech(reply))


def main():
    print(f"{BOT_NAME} is starting up. Press Ctrl+C to quit.\n")

    use_wake_word = wakeword.is_wake_word_ready()
    # hacky but works
    if not use_wake_word:
        print('Tip: install the wake word with "pip install -r requirements-wake.txt"')

    show_and_speak(personality.get_greeting())

    while True:
        if use_wake_word:
            wakeword.wait_for_wake_word()

        user_input = speech.listen_to_user()

        if not user_input:
            continue

        print(f"\nYou: {user_input}")

        if user_input.strip().lower() in data.exit_commands:
            show_and_speak("Good Bye, Maalik! Meowww")
            break

        reply = handle_user_input(user_input)
        show_and_speak(reply)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!")
    finally:
        if "browser_agent" in sys.modules:
            sys.modules["browser_agent"].stop_browser()