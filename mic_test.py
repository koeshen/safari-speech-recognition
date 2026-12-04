"""Listen for speech, transcribe it online, and search in Safari."""

import subprocess
from urllib.parse import quote_plus

import numpy as np
import sounddevice as sd
import speech_recognition as sr

# Bound recordings and detect a phrase by the quiet that follows it.
MAX_RECORDING_SECONDS = 20
START_TIMEOUT_SECONDS = 5
SILENCE_SECONDS = 1
CHUNK_SECONDS = 0.1
# RMS cutoff for 16-bit audio; adjust for microphone level and background noise.
SPEECH_THRESHOLD = 600


def record_until_pause(sample_rate):
    """Record audio until speech is followed by silence or the time limit expires.

    Return the recorded samples, or None if speech was not detected or audio
    input overflowed.
    """
    chunk_frames = int(sample_rate * CHUNK_SECONDS)
    max_chunks = int(MAX_RECORDING_SECONDS / CHUNK_SECONDS)
    start_timeout_chunks = int(START_TIMEOUT_SECONDS / CHUNK_SECONDS)
    silence_chunks_needed = int(SILENCE_SECONDS / CHUNK_SECONDS)

    frames = []
    speech_detected = False
    silent_chunks = 0

    print("\nListening—speak now.")

    with sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
    ) as stream:
        for chunk_number in range(max_chunks):
            chunk, overflowed = stream.read(chunk_frames)

            if overflowed:
                print("Audio input overflowed. Try again.")
                return None

            frames.append(chunk.copy())
            # RMS summarizes the amplitude of samples in this short audio chunk.
            volume = np.sqrt(np.mean(chunk.astype(np.float32) ** 2))

            if volume >= SPEECH_THRESHOLD:
                speech_detected = True
                silent_chunks = 0
            elif speech_detected:
                silent_chunks += 1
                if silent_chunks >= silence_chunks_needed:
                    print("Pause detected; processing.")
                    break
            elif chunk_number + 1 >= start_timeout_chunks:
                print("No speech detected. Trying again.")
                return None

    if not speech_detected:
        return None

    if silent_chunks < silence_chunks_needed:
        print("Maximum recording time reached; processing.")

    return np.concatenate(frames)


def listen_and_search(recognizer, sample_rate):
    """Run one record-transcribe-search cycle.

    Return False if the online transcription service fails, signaling the
    caller to stop the listening loop.
    """
    recording = record_until_pause(sample_rate)
    if recording is None:
        return True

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
    """Select the default microphone and listen until interrupted or an error."""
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