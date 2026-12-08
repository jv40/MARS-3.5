import os
import subprocess
import tempfile
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent

MODEL_FILE = (
    PROJECT_DIR
    / "models"
    / "piper"
    / "en_US-hfc_male-medium.onnx"
)

PIPER_EXECUTABLE = os.environ.get("PIPER_EXECUTABLE", "piper")


def speak(text: str) -> None:
    text = text.strip()

    if not text:
        return

    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            f"Piper voice model not found: {MODEL_FILE}"
        )

    with tempfile.TemporaryDirectory() as directory:
        audio_file = Path(directory) / "response.wav"

        synthesize = subprocess.run(
            [
                PIPER_EXECUTABLE,
                "--model",
                str(MODEL_FILE),
                "--output_file",
                str(audio_file),
            ],
            input=text,
            text=True,
            capture_output=True,
        )

        if synthesize.returncode != 0:
            raise RuntimeError(
                synthesize.stderr or "Piper speech synthesis failed."
            )

        if not audio_file.exists():
            raise RuntimeError("Piper did not create an audio file.")

        subprocess.run(
            ["afplay", str(audio_file)],
            check=True,
        )