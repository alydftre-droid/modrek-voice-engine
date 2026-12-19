# Modrek Voice Engine

GPU inference worker for **VoiceTut-TTS** (Egyptian Arabic), intended for Runpod Serverless.

## Current status

This repository is a pre-deployment worker. Do not connect it to Modrek production or deploy a paid endpoint until the Docker image has been built and the smoke test below has passed on a GPU worker.

## Model

- Hugging Face: https://huggingface.co/mohammedaly22/VoiceTut-TTS
- Upstream source and API documentation: https://github.com/MohammedAly22/VoiceTuT-TTS
- License: Apache-2.0 (see upstream model/repository license).

The worker loads the model lazily on the first job and reuses it for later jobs handled by the same process.

## Build

The Docker image uses the PyTorch CUDA 12.1 runtime base. The upstream installation order is:
1. PyTorch compatible with CUDA 12.1 (provided by the base image).
2. OmniVoice backbone from GitHub.
3. VoiceTut-TTS from PyPI.

Build locally or in CI before configuring a paid Runpod endpoint:

```bash
docker build -t modrek-voice-engine:predeploy .
```

A successful image build does not prove that a GPU inference run works; perform the smoke test on the selected GPU before production use.

## Runpod input

Submit a job with this JSON input:

```json
{
  "text": "ازيك عامل ايه النهارده؟",
  "speaker": "Mohammed",
  "num_step": 32,
  "speed": 1.0
}
```

Supported built-in speakers:
Ahmed, Ali, Hassan, Karim, Mahmoud, Mohammed, Mostafa, Ramy, Shaker, Tareq, Yehia, Youssef, Hadeer, Hanan, Mariam, Rana, Sarah, Yasmin, Yara.

Limits:
- Maximum text length: 5,000 characters by default.
- `num_step`: 8–64 (default 32).
- `speed`: 0.7–1.3 (default 1.0).
- Maximum returned audio: 30 MiB by default.

The successful response contains `audio_base64` and `mime_type=audio/wav`. The current worker does **not** upload audio to Bunny; that integration must be implemented and tested separately before connecting Modrek.

## Environment variables

See `.env.example`. Never commit credentials or tokens.

## Cost and production safety

- Keep minimum workers at zero and maximum workers at one during validation.
- Do not enable active workers or FlashBoot during initial tests.
- Do not put Runpod, Hugging Face, or Bunny secrets in client-side code.
- Do not connect Supabase, Bunny, or Modrek production until GPU inference, response handling, authentication, rate limits, and storage integration have been tested.
- Check Runpod's live GPU availability and price before creating or funding an endpoint.

## Security

- Do not commit API keys, tokens, passwords, or `.env` files.
- Keep production credentials in server-side secret configuration only.
- The endpoint must be protected by Runpod endpoint authentication and application-level authorization before public use.

## Upstream references

- Model: https://huggingface.co/mohammedaly22/VoiceTut-TTS
- Source: https://github.com/MohammedAly22/VoiceTuT-TTS
- OmniVoice backbone: https://github.com/k2-fsa/OmniVoice
