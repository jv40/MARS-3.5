import os
import subprocess
import tempfile
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_FILE = PROJECT_DIR / "models" / "ggml-base.en.bin"
WHISPER_CLI = os.environ.get("WHISPER_CLI", "whisper-cli")


def record_and_transcribe(seconds: int = 4) -> str:
    with tempfile.TemporaryDirectory() as directory:
        audio_file = Path(directory) / "question.wav"

        print(f"Listening for {seconds} seconds...")
        recording = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostdin",
                "-loglevel",
                "error",
                "-f",
                "avfoundation",
                "-i",
                ":0",
                "-t",
                str(seconds),
                "-ac",
                "1",
                "-ar",
                "16000",
                "-y",
                str(audio_file),
            ],
            capture_output=True,
            text=True,
        )

        if recording.returncode != 0:
            raise RuntimeError(
                "Microphone recording failed:\n"
                f"{recording.stderr}"
            )

        if not MODEL_FILE.exists():
            raise FileNotFoundError(
                f"Whisper model not found: {MODEL_FILE}"
            )

        result = subprocess.run(
            [
                WHISPER_CLI,
                "-m",
                str(MODEL_FILE),
                "-f",
                str(audio_file),
                "-l",
                "en",
                "-nt",
                "-np",
            ],
            capture_output=True,
            text=True,
            check=True,
        )

        return result.stdout.strip()