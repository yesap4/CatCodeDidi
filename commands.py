import datetime
import glob
import os
import platform
import shutil
import pyautogui
import subprocess
import speech
import pyscreenshot

from data import Creator_Related_Questions

SYSTEM = platform.system()

PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))
SCREENSHOT_FOLDER = os.path.join(PROJECT_FOLDER, "screenshots")
DICTATION_FILE = os.path.join(PROJECT_FOLDER, "dictation.txt")


def find_mac_app(app_name):
    folders = ["/Applications",
               "/Applications/Utilities", "/System/Applications"]
    wanted = app_name.lower()

    for folder in folders:
        for path in glob.glob(os.path.join(folder, "*.app")):
            name = os.path.basename(path)[:-4]
            if wanted in name.lower():
                return name

    return None


def linux_command_names(app_name):
    lowercase = app_name.lower()
    return [app_name, lowercase, lowercase.replace(" ", "-")]


def open_application(app_name):
    try:
        if SYSTEM == "Darwin":
            real_name = find_mac_app(app_name) or app_name
            subprocess.run(["open", "-a", real_name],
                           check=True, capture_output=True)

        elif SYSTEM == "Windows":
            from AppOpener import open as open_windows_app
            open_windows_app(app_name, match_closest=True, throw_error=True)

        else:
            command = None
            for name in linux_command_names(app_name):
                if shutil.which(name):
                    command = name
                    break
            if command is None:
                raise Exception(f"{app_name} is not installed")
            subprocess.Popen([command])

        return f"Thik hai Maalik! Mai {app_name} ko open kar deti hu"

    except Exception as error:
        print(f"Could not open {app_name}: {error}")
        return f"Maalik, {app_name} naam ka koi software hai hi nahi system mai!"


def close_application(app_name):
    try:
        if SYSTEM == "Darwin":
            real_name = find_mac_app(app_name) or app_name
            subprocess.run(["osascript", "-e", f'quit app "{real_name}"'],
                           check=True, capture_output=True)

        elif SYSTEM == "Windows":
            from AppOpener import close as close_windows_app
            close_windows_app(app_name, match_closest=True)

        else:
            closed = False
            for name in linux_command_names(app_name):
                if subprocess.run(["pkill", "-i", name]).returncode == 0:
                    closed = True
                    break
            if not closed:
                raise Exception(f"{app_name} is not running")

        return f"Maalik, {app_name} ko band kar deti hu!"

    except Exception as error:
        print(f"Could not close {app_name}: {error}")
        return f"Maalik, {app_name} naam ka koi software open nahi hai toh chinta mat kijiye"


def take_screenshot():
    try:
        os.makedirs(SCREENSHOT_FOLDER, exist_ok=True)

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        screenshot_path = os.path.join(
            SCREENSHOT_FOLDER, f"screenshot_{timestamp}.png")

        image = pyscreenshot.grab()

        if image.convert("L").getextrema() == (0, 0):
            print("The screenshot was blank. On macOS, allow Screen Recording "
                  "in System Settings > Privacy & Security.")
            return "Maalik, screenshot ke liye permission chahiye!"

        image.save(screenshot_path)
        print(f"Screenshot saved to {screenshot_path}")
        return "Screenshot le liya Maalik!"

    except Exception as error:
        print(f"Could not take a screenshot: {error}")
        return "Maalik, screenshot lene mein dikkat aa gayi!"


def is_creator_question(user_input):
    return user_input.strip().lower() in Creator_Related_Questions


def Increase_volume():
    pyautogui.press("volumeup")


def Decrease_volume():
    pyautogui.press("volumedown")


def Increase_volume_to_100():
    pyautogui.press("volumeup", presses=100)


def Decrease_volume_to_0():
    pyautogui.press("volumedown", presses=100)


def greet_user_back():
    print("Mai Badhiya Hu Maalik, Aap Kaise Hai?")
    speech.speak("Mai Badhiya Hu Maalik, Aap Kaise Hai?")

def scroll_up():
    pyautogui.press('up', presses=5)


def scroll_down():
    pyautogui.press('down', presses=5)


def scroll_to_top():
    pyautogui.hotkey('home')


def scroll_to_bottom():
    pyautogui.hotkey('end')


def open_new_tab():
    pyautogui.hotkey('ctrl', 't')


def close_tab():
    pyautogui.hotkey('ctrl', 'w')


def open_browser_menu():
    pyautogui.hotkey('alt', 'f')


def zoom_in():
    pyautogui.hotkey('ctrl', '+')


def zoom_out():
    pyautogui.hotkey('ctrl', '-')


def refresh_page():
    pyautogui.hotkey('ctrl', 'r')


def switch_to_next_tab():
    pyautogui.hotkey('ctrl', 'tab')


def switch_to_previous_tab():
    pyautogui.hotkey('ctrl', 'shift', 'tab')


def open_history():
    pyautogui.hotkey('ctrl', 'h')


def open_bookmarks():
    pyautogui.hotkey('ctrl', 'b')


def go_back():
    pyautogui.hotkey('alt', 'left')


def go_forward():
    pyautogui.hotkey('alt', 'right')


def open_dev_tools():
    pyautogui.hotkey('ctrl', 'shift', 'i')


def toggle_full_screen():
    pyautogui.hotkey('f11')


def open_private_window():
    pyautogui.hotkey('ctrl', 'shift', 'n')


def dictate_text():
    print("Start Dictating")
    dictated_text = speech.listen_to_user()

    if not dictated_text or not dictated_text.strip():
        return "I could not understand the dictation, Maalik."

    with open(DICTATION_FILE, "a", encoding="utf-8") as dictation_file:
        dictation_file.write(f"{dictated_text}\n")

    pyautogui.write(dictated_text, interval=0.02)
    return "Dictation saved to dictation.txt and typed, Maalik."

APP_ALIASES = {
    "Visual Studio Code": ["vs code", "vscode", "vs-code", "v s code", "visual studio code"],
}
# hacky but works for now


def normalize_app_name(name):
    cleaned = name.strip().lower()

    for full_name in APP_ALIASES:
        for possible_name in APP_ALIASES[full_name]:
            if cleaned == possible_name:
                return full_name

    return name.strip()


def ask_for_apps():
    speech.speak("Maalik, Mujhe Bataiye kon kon se app open karne hai?")
    app_names = speech.listen_to_user()

    app_names = app_names.replace(" aur ", ",")
    app_names = app_names.replace(" and ", ",")

    app_list = []
    parts = app_names.split(",")
    for part in parts:
        if part.strip() != "":
            fixed_name = normalize_app_name(part)
            app_list.append(fixed_name)

    return app_list


def open_mode_apps(saved_apps):
    # hacky but works
    if saved_apps == []:
        saved_apps = ask_for_apps()

    for app_name in saved_apps:
        open_application(app_name)

    return saved_apps


development_apps = []
study_apps = []
chill_apps = []


def start_development_mode():
    global development_apps
    development_apps = open_mode_apps(development_apps)


def start_study_mode():
    global study_apps
    study_apps = open_mode_apps(study_apps)


def start_chill_mode():
    global chill_apps
    chill_apps = open_mode_apps(chill_apps)


