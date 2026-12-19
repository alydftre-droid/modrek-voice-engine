FROM pytorch/pytorch:2.4.1-cuda12.1-cudnn9-runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    VOICETUT_MODEL_ID=mohammedaly22/VoiceTut-TTS \
    MAX_TEXT_CHARS=5000

WORKDIR /app
COPY requirements.txt /app/requirements.txt

RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && \
    rm -rf /var/lib/apt/lists/* && \
    python -m pip install --upgrade pip && \
    python -m pip install --no-cache-dir git+https://github.com/k2-fsa/OmniVoice.git && \
    python -m pip install --no-cache-dir -r /app/requirements.txt

COPY handler.py /app/handler.py
CMD ["python", "-u", "handler.py"]
