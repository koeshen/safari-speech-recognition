# Speech Search for Safari

A small macOS learning project that records speech, transcribes it with an
online service, and opens the recognized words as a Google search in Safari.

## How it works

1. `sounddevice` reads microphone audio in short chunks.
2. NumPy calculates each chunk's RMS volume. A chunk above the speech threshold
   marks the start of speech; one second below the threshold ends the phrase.
3. `SpeechRecognition` sends the captured audio to Google's online recognizer.
4. The transcript is URL-encoded and passed to macOS `open`, which launches
   Safari with the Google search.

The recording is held in memory and is not saved as an audio file. Audio is sent
to Google for transcription, so do not use this prototype for sensitive speech.

## Requirements

- macOS with Python 3.12 or newer
- A microphone, with microphone access enabled for Terminal or VS Code
- Safari

## Setup

From the project directory, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```bash
python -m pip install SpeechRecognition sounddevice numpy
```

On Apple Silicon, if transcription fails with `Bad CPU type in executable`,
install Apple's Rosetta compatibility layer for the FLAC converter bundled with
SpeechRecognition:

```bash
softwareupdate --install-rosetta
```

## Run

With the virtual environment active:

```bash
python mic_test.py
```

Speak a search phrase and pause. The program stops recording after one second
of quiet, transcribes the audio, and opens the search in Safari. Press
**Ctrl+C** to stop listening.

## Tuning

The recording and silence settings are constants near the top of `mic_test.py`:

- `MAX_RECORDING_SECONDS`: maximum length of one phrase recording.
- `START_TIMEOUT_SECONDS`: how long to wait for speech before trying again.
- `SILENCE_SECONDS`: quiet period that ends a phrase.
- `CHUNK_SECONDS`: size of each audio block used for volume checks.
- `SPEECH_THRESHOLD`: RMS volume required to treat a block as speech.

The RMS detector is intentionally simple. Lower `SPEECH_THRESHOLD` if quiet
speech is missed; raise it if background noise is mistaken for speech. The
best value depends on the microphone and environment.
