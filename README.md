# CatCodeDidi

CatCodeDidi is a friendly, Hindi-English-speaking voice assistant you run in the
terminal. You talk to her, she opens apps, takes screenshots, or answers your
question using Google's Gemini AI — and replies out loud.

This project is written to be **easy to read**. Every file is short, there are
no classes, and the whole program flow fits on one screen.

---

## What she can do

| Say this | What happens |
|---|---|
| `open Google Chrome` | opens the app |
| `open github on website` / `open youtube on browser` / `open github on web` | opens a website |
| `open new tab` / `open history` | controls the browser |
| `browser click the Sign in button` | uses the browser agent for a browser action |
| `research the latest Python release` | asks the browser agent to research a topic |
| `close Google Chrome` | closes the app |
| `open new tab` / `close tab` / `open history` | controls browser tabs and pages |
| `zoom in` / `zoom out` / `refresh` | adjusts or refreshes the current page |
| `scroll up` / `scroll down` / `scroll to top` / `scroll to end` | scrolls the page |
| `increase volume` / `decrease volume` / `mute` / `unmute` | controls sound and the assistant's voice |
| `take a screenshot` | saves a picture of your screen |
| `dictate` / `jo mai bolu likho` | appends the next spoken phrase to `dictation.txt` and types it into the focused app |
| `development mode` / `study mode` / `chill mode` | remembers and opens a set of apps for that mode |
| `who is your father` | she tells you who made her |
| `shutdown`, `bye`, `good night` | quits |
| anything else | Gemini AI answers it |

---

## Installing

You need **Python 3.10 or newer** and an internet connection.
Node.js and `npx` are required for Playwright MCP browser commands. An internet
connection is also needed for speech recognition, text-to-speech, Gemini, and
wake-word model setup.

**1. Install Node.js and the sound library**

Install Node.js from <https://nodejs.org/> and verify `npx`:

```bash
npx --version
```

Then install the sound library:

```bash
brew install portaudio                                # macOS
sudo apt install python3-venv portaudio19-dev         # Ubuntu / Debian
sudo dnf install portaudio-devel                      # Fedora
```

Windows needs nothing extra.

**2. Set up the project**

```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows PowerShell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

With the virtual environment active:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

**3. Add your Gemini key** (optional — everything except AI answers works without it)

Get a free key from <https://aistudio.google.com/apikey>, then:

```bash
cp .env.example .env
```

Open `.env` and paste your key next to `GEMINI_API_KEY=`.
On Windows PowerShell, copy it with:

```powershell
Copy-Item .env.example .env
```

**4. Run it**

```bash
python main.py
```

---

## How the program works

The whole journey is easy to follow:

```
        you speak
            |
            v
   speech.listen_to_user()          turns your voice into text
            |
            v
   main.handle_user_input()         decides what to do
            |
      +-----+------+
      |            |
  a command      not a command
      |            |
      v            v
  commands.py   gemini_ai.ask_gemini()
      |
      v
browser/research
      |
      v
browser_agent.run_browser_command()
      |            |
      +-----+------+
            |
            v
   main.show_and_speak()            prints it, then says it out loud
```

### The files

| File | What it does |
|---|---|
| `main.py` | the program flow — listens, decides, replies |
| `speech.py` | listening to the microphone and speaking out loud |
| `commands.py` | opening apps, closing apps, taking screenshots |
| `gemini_ai.py` | asking Gemini AI a question |
| `browser_agent.py` | researching webpages and performing requested browser actions |
| `browser.py` | opening standalone websites with Playwright |
| `personality.py` | the greeting, based on the time of day |
| `wakeword.py` | optional: waiting for you to say "Didi" |
| `config.py` | her name and language |
| `data.py` | the lists of words she recognises |

Each file has a few short functions, and each function does one job.

---

## The Gemini AI part

Your key lives in `.env`, which is never committed to git, so it stays private.

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite     # optional
```

We use **`gemini-3.5-flash-lite`** because it is Google's fastest model. A voice
assistant asks lots of short questions, so answering quickly matters more than
thinking deeply. You can change the model in `.env` without touching any code.

If the key is missing or the internet is down, CatCodeDidi says so politely
instead of crashing.

## Browser agent

Speak commands beginning with `browser` or `research` to use the browser agent.
For example:

```text
browser open github and click Sign in
research the latest Python release
```

The browser agent keeps an MCP adapter active so browser commands can reuse the
same browser session. It requires `GEMINI_API_KEY` in `.env`, Node.js/npm
(`npx`), and `crewai-tools[mcp]`. MCP stops through the registered exit handler
and when the voice assistant receives a shutdown command or Ctrl+C.

---

## Wake word (optional)

If you want to say **"Didi"** instead of pressing a key first:

```bash
pip install -r requirements-wake.txt
```

The first time you use it, a speech model (~40 MB) is downloaded. After that it
works **completely offline** — your voice is never uploaded anywhere to check
for the wake word.

It listens for exactly three phrases: **"Cat Code Didi"**, **"Cat Code"** and
**"Didi"**.

> A neat detail worth understanding: the speech library always picks the
> closest phrase from our list, so "what is the weather today" comes back as
> `[unk] didi`. If we only checked whether "didi" appeared *somewhere* in the
> text, she would wake up by accident. That is why `heard_a_wake_word()`
> checks for an **exact** match.

---

## If something goes wrong

| Problem | Fix |
|---|---|
| `pip install pyaudio` fails | Install PortAudio first (step 1 above). |
| `npx` is not found | Install Node.js, reopen the terminal, and verify with `npx --version`. |
| "I cannot use the microphone" | Give your terminal microphone permission in your system settings. |
| "Sorry, I could not understand that" | Background noise, or no internet — speech recognition happens online. |
| The screenshot is blank on macOS | Allow Screen Recording in System Settings > Privacy & Security. |
| "Gemini ki API key nahi mili" | Copy `.env.example` to `.env` and add your key. |
| No sound on Linux | Install `ffmpeg` or GStreamer. |

---

## Which computers this works on

Opening and closing apps works differently on each system, so `commands.py`
checks which one you are using:

| | Windows | macOS | Linux |
|---|---|---|---|
| Open an app | `AppOpener` | `open -a` | runs the command directly |
| Close an app | `AppOpener` | `osascript` | `pkill` |

Tested on macOS with Python 3.13. The Windows and Linux code is written but has
not been run on those machines yet.
