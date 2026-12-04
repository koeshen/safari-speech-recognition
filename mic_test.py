import subprocess
from urllib.parse import quote_plus

import sounddevice as sd
import speech_recognition as sr

DURATION_SECONDS = 5


def listen_and_search(recognizer, sample_rate):
    print(f"\nRecording for {DURATION_SECONDS} seconds—speak now.")

    recording = sd.rec(
        int(DURATION_SECONDS * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
    )
    sd.wait()

    audio = sr.AudioData(recording.tobytes(), sample_rate, 2)

    try:
        text = recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        print("I couldn't make out the speech. Try again.")
        return True
    except sr.RequestError as error:
        print(f"The online transcription service failed: {error}")
        return False

    search_url = f"https://www.google.com/search?q={quote_plus(text)}"
    print(f"Searching Google in Safari for: {text}")
    subprocess.run(["open", "-a", "Safari", search_url], check=True)
    return True


def main():
    microphone = sd.query_devices(kind="input")
    sample_rate = int(microphone["default_samplerate"])
    recognizer = sr.Recognizer()

    print(f"Using microphone: {microphone['name']}")
    print("Press Ctrl+C to stop listening.")

    try:
        while listen_and_search(recognizer, sample_rate):
            pass
    except KeyboardInterrupt:
        print("\nStopped listening.")


if __name__ == "__main__":
    main()