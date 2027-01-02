import os
import platform
import re
import tempfile

import playsound3
import speech_recognition as sr
from gtts import gTTS

LISTEN_TIMEOUT = 8
MAX_SENTENCE_SECONDS = 15

muted = False
# hacky but works


def set_muted(should_be_muted):
    global muted
    muted = should_be_muted


def clean_for_speech(text):
    return re.sub(r"[*:;/\\|`#]", "", text)


def speak(text):
    if muted or not text.strip():
        return

    temp_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    mp3_path = temp_file.name
    temp_file.close()

    try:
        audio = gTTS(text=text, lang="hi", slow=False)
        audio.save(mp3_path)
        playsound3.playsound(mp3_path)
    except Exception as error:
        print(f"Could not speak: {error}")
    finally:
        if os.path.exists(mp3_path):
            os.remove(mp3_path)


def microphone_help():
    system = platform.system()

    if system == "Darwin":
        return "Open System Settings > Privacy & Security > Microphone."
    elif system == "Windows":
        return "Open Settings > Privacy & security > Microphone."
    else:
        return "Check your sound settings and that a microphone is plugged in."


def listen_to_user():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as microphone:
            print("\nListening...")
            recognizer.adjust_for_ambient_noise(microphone, duration=1)
            recognizer.energy_threshold *= 1.2  # Treats low background noise as silence
            recognizer.dynamic_energy_threshold = False  # Keeps the limit fixed while listening
            recognizer.pause_threshold = 0.8  # Stops after 0.8s of silence
            print("Speak Now...")
            audio = recognizer.listen(
                microphone,
                timeout=LISTEN_TIMEOUT,
                phrase_time_limit=MAX_SENTENCE_SECONDS,
            )
    except sr.WaitTimeoutError:
        print("I did not hear anything. Please try again.")
        return ""
    except Exception as error:
        print(f"I cannot use the microphone. {microphone_help()}")
        print(f"Details: {error}")
        return ""

    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        print("Sorry, I could not understand that.")
        return ""
    except sr.RequestError:
        print("I could not reach the speech service. Check your internet.")
        return ""
