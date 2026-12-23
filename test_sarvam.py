"""VoiceBench AI: send a short WAV recording to Sarvam for transcription."""
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI


def main():
    root = Path(__file__).resolve().parent
    load_dotenv(root / ".env")
    key = os.getenv("SARVAM_API_KEY", "").strip()
    if not key:
        raise SystemExit("Add SARVAM_API_KEY to the .env file beside this script.")

    sample = root / "sample.wav"
    if not sample.is_file():
        raise SystemExit("Place a 5-10 second recording named sample.wav beside this script.")

    client = SarvamAI(api_subscription_key=key)
    print("VoiceBench AI - First API Test")
    with sample.open("rb") as audio:
        header = audio.read(12)
        if header[:4] != b"RIFF" or header[8:] != b"WAVE":
            raise SystemExit("Export your recording as WAV. Renaming an MP3 won't convert it.")
        audio.seek(0)
        print("Processing audio...")
        start = time.perf_counter()
        response = client.speech_to_text.transcribe(
            file=audio,
            model="saaras:v4",
            mode="transcribe",
            language_code="unknown",
        )
        latency = time.perf_counter() - start

    print("\nAPI call successful!")
    print("Transcript:", response.transcript)
    print("Language:", response.language_code)
    print(f"Latency: {latency:.2f} seconds")


if __name__ == "__main__":
    main()
