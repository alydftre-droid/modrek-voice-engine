import base64
import os
import tempfile
import traceback

import runpod
from voicetut_tts import VoiceTutTTS

MODEL_ID = os.getenv("VOICETUT_MODEL_ID", "mohammedaly22/VoiceTut-TTS")
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "5000"))
DEFAULT_SPEAKER = os.getenv("DEFAULT_SPEAKER", "Mohammed")

_model = None


def get_model():
    global _model
    if _model is None:
        print(f"Loading {MODEL_ID}", flush=True)
        _model = VoiceTutTTS.from_pretrained(MODEL_ID)
        print("Model loaded", flush=True)
    return _model


def handler(job):
    data = job.get("input") or {}
    text = data.get("text")
    if not isinstance(text, str) or not text.strip():
        return {"error": "text_required"}
    text = text.strip()
    if len(text) > MAX_TEXT_CHARS:
        return {"error": "text_too_long", "max_chars": MAX_TEXT_CHARS}

    speaker = data.get("speaker", DEFAULT_SPEAKER)
    if not isinstance(speaker, str) or not speaker.strip():
        return {"error": "invalid_speaker"}

    try:
        steps = int(data.get("num_step", 32))
        speed = float(data.get("speed", 1.0))
        if not 8 <= steps <= 64:
            return {"error": "num_step_out_of_range"}
        if not 0.7 <= speed <= 1.3:
            return {"error": "speed_out_of_range"}

        model = get_model()
        with tempfile.TemporaryDirectory() as tmp:
            output_path = os.path.join(tmp, "speech.wav")
            model.synthesize(
                text,
                speaker=speaker,
                num_step=steps,
                speed=speed,
                output=output_path,
            )
            with open(output_path, "rb") as audio:
                encoded = base64.b64encode(audio.read()).decode("ascii")

        return {
            "audio_base64": encoded,
            "mime_type": "audio/wav",
            "sample_rate": 24000,
            "model": MODEL_ID,
            "speaker": speaker,
        }
    except Exception as exc:
        print(f"Inference error: {exc}", flush=True)
        traceback.print_exc()
        return {"error": "speech_generation_failed", "detail": str(exc)[:300]}


runpod.serverless.start({"handler": handler})
