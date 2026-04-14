import speech_recognition as sr
import pyttsx3
import whisper
import webbrowser
import os
import time
import random
import wave
import tempfile
from datetime import datetime

# ─────────────────────────────────────────
# VOICE ENGINE — Microsoft David (Male)
# ─────────────────────────────────────────

engine = pyttsx3.init('sapi5')  # sapi5 = Windows speech engine

# Set Microsoft David — American Male voice
DAVID  = "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_EN-US_DAVID_11.0"
HAZEL  = "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_EN-GB_HAZEL_11.0"
ZIRA   = "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_EN-US_ZIRA_11.0"

engine.setProperty('voice', DAVID)   # Change to HAZEL or ZIRA if you want
engine.setProperty('rate', 160)       # Speed — 150-170 is natural
engine.setProperty('volume', 1.0)     # Full volume


# ─────────────────────────────────────────
# WHISPER — offline speech recognition
# ─────────────────────────────────────────

print("Loading Whisper model... please wait")
whisper_model = whisper.load_model("small")
print("Whisper ready!")


# ─────────────────────────────────────────
# MICROPHONE
# ─────────────────────────────────────────

recognizer = sr.Recognizer()
recognizer.energy_threshold = 500
recognizer.pause_threshold = 1.0
recognizer.dynamic_energy_threshold = False


# ─────────────────────────────────────────
# SPEAK — the correct way on Windows
# do NOT call engine.stop() before say()
# that crashes pyttsx3 on Windows sapi5
# ─────────────────────────────────────────

def speak(text):
    text = str(text)
    print(f"\nJARVIS: {text}")

    engine.say(text)
    engine.runAndWait()  # blocks until speech is fully done


# ─────────────────────────────────────────
# LISTEN
# ─────────────────────────────────────────

def listen(prompt=None):
    if prompt:
        speak(prompt)

    print("\nListening... speak now")
    tmp_path = None

    try:
        with sr.Microphone(sample_rate=16000) as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Go ahead...")

            try:
                audio = recognizer.listen(
                    source,
                    timeout=8,
                    phrase_time_limit=12
                )
                print("Processing your voice...")

            except sr.WaitTimeoutError:
                print("Nothing heard. Please try again.")
                return ""

        # Save audio as proper WAV for Whisper
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name

        with wave.open(tmp_path, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(
                audio.get_raw_data(convert_rate=16000, convert_width=2)
            )

        # Whisper transcription
        result = whisper_model.transcribe(
            tmp_path,
            language="en",
            fp16=False,
            temperature=0,
            beam_size=5
        )

        query = result["text"].strip().lower()

        if os.path.exists(tmp_path):
            os.remove(tmp_path)

        if query and len(query) > 1:
            print(f"You said: {query}")
            return query
        else:
            print("Could not understand. Please try again.")
            return ""

    except Exception as e:
        print(f"Listen error: {e}")
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
        return ""


# ─────────────────────────────────────────
# RESPOND
# ─────────────────────────────────────────

def respond(query):

    # Name
    if 'your name' in query:
        speak("My name is JARVIS. Just A Rather Very Intelligent System. At your service, Sir.")

    # Time
    elif 'time' in query:
        now = datetime.now().strftime("%I:%M %p")
        speak(f"Sir, the current time is {now}.")

    # Date
    elif 'date' in query or 'today' in query:
        today = datetime.now().strftime("%d %B %Y")
        speak(f"Today is {today}, Sir.")

    # Google Search
    elif 'search' in query or 'google' in query:
        term = listen("What would you like me to search for?")
        if term:
            webbrowser.open(f"https://google.com/search?q={term}")
            speak(f"Searching Google for {term}.")

    # YouTube
    elif 'youtube' in query:
        video = listen("What would you like to watch on YouTube?")
        if video:
            webbrowser.open(f"https://youtube.com/results?search_query={video}")
            speak(f"Opening YouTube for {video}.")

    # Maps
    elif 'location' in query or 'map' in query or 'navigate' in query:
        place = listen("Where would you like to go?")
        if place:
            webbrowser.open(f"https://google.com/maps/search/{place}")
            speak(f"Opening maps for {place}.")

    # Wikipedia
    elif 'who is' in query or 'what is' in query or 'wikipedia' in query:
        topic = (query
                 .replace("who is", "")
                 .replace("what is", "")
                 .replace("wikipedia", "")
                 .strip())
        if topic:
            webbrowser.open(f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}")
            speak(f"Opening Wikipedia for {topic}.")

    # Notepad
    elif 'notepad' in query:
        os.system("notepad.exe")
        speak("Opening Notepad, Sir.")

    # Calculator
    elif 'calculator' in query:
        os.system("calc.exe")
        speak("Opening Calculator, Sir.")

    # Chrome
    elif 'chrome' in query or 'browser' in query:
        os.system("start chrome")
        speak("Opening Chrome browser, Sir.")

    # VS Code
    elif 'vs code' in query or 'vscode' in query:
        os.system("code .")
        speak("Opening VS Code, Sir.")

    # Joke
    elif 'joke' in query or 'funny' in query:
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the programmer quit his job? Because he did not get arrays.",
            "A SQL query walks into a bar and asks two tables: Can I join you?",
            "How many programmers does it take to change a light bulb? None, that is a hardware problem.",
            "I would tell you a joke about recursion, but first let me tell you a joke about recursion."
        ]
        speak(random.choice(jokes))

    # Shutdown
    elif 'shutdown' in query or 'shut down' in query:
        speak("Shutting down the system. Goodbye Sir!")
        time.sleep(2)
        os.system("shutdown /s /t 1")

    # Restart
    elif 'restart' in query:
        speak("Restarting the system. Be right back, Sir.")
        time.sleep(2)
        os.system("shutdown /r /t 1")

    # Exit
    elif any(w in query for w in ['exit', 'bye', 'goodbye', 'stop', 'quit']):
        speak("Goodbye Sir. JARVIS going offline. Have a great day!")
        exit()

    # Unknown
    else:
        speak(f"I heard: {query}. I am still learning this command, Sir.")


# ─────────────────────────────────────────
# QUICK VOICE TEST — runs at startup
# so you know immediately if voice works
# ─────────────────────────────────────────

def test_voice():
    print("\nTesting voice... you should hear JARVIS speak now")
    engine.say("JARVIS voice test. If you can hear this, voice is working perfectly.")
    engine.runAndWait()
    print("Voice test done.\n")


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────

if __name__ == "__main__":
    test_voice()
    time.sleep(0.5)
    speak("JARVIS online. How can I help you today, Sir?")

    while True:
        query = listen()
        if query:
            respond(query)
        time.sleep(0.2)