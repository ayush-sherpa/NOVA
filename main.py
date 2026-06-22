import speech_recognition as sr
import webbrowser
import os
import time
import requests
import musicLibrary

assistant_active = False

# Your News API key
newsapi = "d0e5de549b2f47cfa3d66b6035a3263d"


def speak(text):
    try:
        command = (
            'powershell -Command '
            '"Add-Type -AssemblyName System.Speech; '
            '$s=New-Object System.Speech.Synthesis.SpeechSynthesizer; '
            f'$s.Speak(\\"{text}\\")"'
        )
        os.system(command)
        print("[TTS]", text)

    except Exception as e:
        print("TTS Error:", e)


def processcommand(c):
    c = c.lower().strip()

    if len(c) < 2:
        return True

    elif any(word in c.split() for word in ["hello", "hi"]):
        speak("Hello, I am here")

    elif "open youtube" in c:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "open google" in c:
        speak("Opening Google")
        webbrowser.open("https://google.com")

    elif "open gmail" in c:
        speak("Opening Gmail")
        webbrowser.open("https://mail.google.com")

    elif "news" in c:
        speak("Fetching latest news")

        try:
            url = (
                f"https://newsapi.org/v2/top-headlines?"
                f"country=us&apiKey={newsapi}"
            )

            r = requests.get(url)

            if r.status_code == 200:
                data = r.json()

                articles = data.get("articles", [])

                if not articles:
                    speak("No news found")
                    return True

                for article in articles[:5]:
                    title = article.get("title", "")
                    print(title)
                    speak(title)

            else:
                print("News API Error:", r.status_code)
                speak("Unable to fetch news")

        except Exception as e:
            print("News Error:", e)
            speak("There was an error fetching the news")

    elif c.startswith("play"):
        song = " ".join(c.split()[1:]).lower()

        if song in musicLibrary.music:
            speak(f"Playing {song}")
            webbrowser.open(musicLibrary.music[song])
        else:
            speak("Song not found in library")
            print("Requested song:", song)
            print("Available songs:", list(musicLibrary.music.keys()))

    else:
        speak("I did not understand that command")

    return True


def listen(r, source):
    try:
        audio = r.listen(source, timeout=None, phrase_time_limit=7)
        text = r.recognize_google(audio)
        return text.lower()

    except sr.UnknownValueError:
        return ""

    except sr.RequestError:
        speak("Speech service error")
        return ""


if __name__ == "__main__":

    print("Starting Nova...")
    speak("Voice assistant initializing")

    r = sr.Recognizer()
    r.dynamic_energy_threshold = True

    with sr.Microphone() as source:
        print("Calibrating microphone...")
        r.adjust_for_ambient_noise(source, duration=2)

    while True:

        try:
            with sr.Microphone() as source:
                print("\nListening...")
                text = listen(r, source)

            if text == "":
                continue

            print("Heard:", text)

            if (
                "exit" in text
                or "goodbye" in text
                or "bye nova" in text
                or "shutdown assistant" in text
            ):
                speak("Goodbye. It was a pleasure helping you.")
                break

            if "nova" in text:

                if not assistant_active:
                    assistant_active = True
                    speak("Hello sir. How may I assist you today.")
                else:
                    speak("Yes sir, I am listening. Ready for your next command.")

                continue

            if assistant_active:

                if "stop listening" in text:
                    speak("Going back to standby mode")
                    assistant_active = False
                    continue

                processcommand(text)

        except Exception as e:
            print("Error:", e)
            time.sleep(1)

    print("Assistant stopped.")