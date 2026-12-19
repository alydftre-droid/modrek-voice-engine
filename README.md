# Modrek Voice Engine

GPU inference worker for VoiceTut-TTS (Egyptian Arabic), intended for Runpod Serverless.

This repository will host the server-side worker and deployment configuration. The model remains `mohammedaly22/VoiceTut-TTS`.

## Safety
- Do not commit API keys, tokens, passwords, or `.env` files.
- Keep minimum Runpod workers at zero while validating costs.
- Do not connect production Modrek, Supabase, or Bunny until the worker has been tested.

## Upstream
- Model: https://huggingface.co/mohammedaly22/VoiceTut-TTS
- Source: https://github.com/MohammedAly22/VoiceTuT-TTS
