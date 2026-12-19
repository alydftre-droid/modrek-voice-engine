import base64
import math
import os
import tempfile
import threading
import traceback
from pathlib import Path

import runpod
from voicetut_tts import VoiceTutTTS

MODEL_ID = os.getenv("VOICETUT_MODEL_ID", "mohammedaly22/VoiceTut-TTS")
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "5000"))
MAX_AUDIO_BYTES = int(os.getenv("MAX_AUDIO_BYTES", str(30 * 1024 * 1024)))
DEFAULT_SPEAKER = os.getenv("DEFAULT_SPEAKER", "Mohammed")
DEFAULT_NUM_STEP = int(os.getenv("DEFAULT_NUM_STEP", "32"))
DEFAULT_SPEED = float(os.getenv("DEFAULT_SPEED", "1.0"))

ALLOWED_SPEAKERS = {
    "Ahmed", "Ali", "Hassan", "Karim", "Mahmoud", "Mohammed", "Mostafa",
    "Ramy", "Shaker", "Tareq", "Yehia", "Youssef", "Hadeer", "Hanan",
    "Mariam", "Rana", "Sarah", "Yasmin", "Yara",
}

_model = None
_model_lock = threading.Lock()
_inference_lock = threading.Lock()


def get_model():
    """Load the model once per worker process."""
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                print(f"Loading VoiceTut-TTS model: {MODEL_ID}", flush=True)
                _model = VoiceTutTTS.from_pretrained(MODEL_ID)
                print(
                    f"VoiceTut-TTS loaded; sample_rate={_model.sampling_rate}",
                    flush=True,
                )
    return _model


def handler(job):
    data = job.get("input") or {}
    if not isinstance(data, dict):
        return {"error": "invalid_input"}

    text = data.get("text")
    if not isinstance(text, str) or not text.strip():
        return {"error": "text_required"}

    text = text.strip()
    if len(text) > MAX_TEXT_CHARS:
        return {"error": "text_too_long", "max_chars": MAX_TEXT_CHARS}

    speaker = data.get("speaker", DEFAULT_SPEAKER)
    if not isinstance(speaker, str):
        return {"error": "invalid_speaker"}
    speaker = speaker.strip()
    if speaker not in ALLOWED_SPEAKERS:
        return {"error": "unsupported_speaker", "allowed_speakers": sorted(ALLOWED_SPEAKERS)}

    try:
        steps = int(data.get("num_step", DEFAULT_NUM_STEP))
        speed = float(data.get("speed", DEFAULT_SPEED))
    except (TypeError, ValueError, OverflowError):
        return {"error": "invalid_generation_parameters"}

    if not 8 <= steps <= 64:
        return {"error": "num_step_out_of_range", "min": 8, "max": 64}
    if not math.isfinite(speed) or not 0.7 <= speed <= 1.3:
        return {"error": "speed_out_of_range", "min": 0.7, "max": 1.3}

    try:
        model = get_model()
        # Serialize inference within a worker to avoid overlapping GPU allocations.
        with _inference_lock:
            with tempfile.TemporaryDirectory(prefix="modrek-voice-") as tmp:
                output_path = Path(tmp) / "speech.wav"
                model.synthesize(
                    text,
                    speaker=speaker,
                    num_step=steps,
                    speed=speed,
                    output=str(output_path),
                )

                if not output_path.is_file():
                    raise RuntimeError("The TTS model did not create an audio file.")

                audio_bytes = output_path.read_bytes()
                if not audio_bytes:
                    raise RuntimeError("The TTS model created an empty audio file.")
                if len(audio_bytes) > MAX_AUDIO_BYTES:
                    return {"error": "audio_too_large", "max_bytes": MAX_AUDIO_BYTES}

        return {
            "audio_base64": base64.b64encode(audio_bytes).decode("ascii"),
            "mime_type": "audio/wav",
            "sample_rate": int(model.sampling_rate),
            "model": MODEL_ID,
            "speaker": speaker,
        }
    except Exception:
        print("VoiceTut-TTS inference failed; see worker logs.", flush=True)
        traceback.print_exc()
        return {"error": "speech_generation_failed"}


runpod.serverless.start({"handler": handler})
