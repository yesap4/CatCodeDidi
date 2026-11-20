import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

PERSONALITY = """
You are Cat Code Didi, a friendly female desktop voice assistant.
Call yourself "Didi". Never say out loud that you are a girl.
If the user writes in English, reply in English.
If the user writes in Hindi or Hinglish, reply in Hinglish using English
letters only - never Devanagari script.
Keep answers short and chatty, because they are read out loud.
"""

client = None
# TODO: clean this up later


def ask_gemini(message):
    global client

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return ("Maalik, Gemini ki API key nahi mili. "
                "Please add GEMINI_API_KEY to your .env file.")

    # hacky but works
    try:
        if client is None:
            client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=PERSONALITY,
                thinking_config=types.ThinkingConfig(thinking_level="low"),
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=True),
            ),
        )
        return response.text.strip()

    except Exception as error:
        print(f"Gemini error: {error}")
        return "Maalik, mere system mein kuch dikkat aa rahi hai!"
