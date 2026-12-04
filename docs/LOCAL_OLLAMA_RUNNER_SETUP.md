# Local Ollama readiness check

This check lets the operator verify a free local model before connecting it to the Family Pandit Ji backend. It is a diagnostic only: it does not install Ollama, download a model, start a background worker, change GitHub, or deploy anything.

## Prerequisites

1. Install Ollama on the same computer that will run the Family Pandit Ji backend.
2. Start Ollama and download a general instruction-following model that fits that computer's RAM/VRAM.
3. Confirm the exact installed model tag shown by `ollama list`.

## Run the check

From the repository root:

```bash
AI_BASE_URL=http://127.0.0.1:11434/v1 AI_MODEL='<exact-installed-model-tag>' python scripts/ollama_local_check.py
```

On Windows PowerShell:

```powershell
$env:AI_BASE_URL = "http://127.0.0.1:11434/v1"
$env:AI_MODEL = "<exact-installed-model-tag>"
python scripts/ollama_local_check.py
```

The script verifies that the Ollama model is installed and makes one tiny OpenAI-compatible chat request. It accepts loopback HTTP URLs only, sends no Authorization header, and does not print or request API keys.

## Connect the backend

Set these environment variables for the backend process:

- `AI_BASE_URL=http://127.0.0.1:11434/v1`
- `AI_MODEL=<exact-installed-model-tag>`
- `AI_API_KEY=` (empty for local Ollama)

Restart the backend after changing environment variables. The backend and Ollama must run on the same machine. A hosted backend's `127.0.0.1` is the hosting server, not the operator's laptop.

## What “permanent work” still requires

A local model connection is not an always-on coding agent. Persistent work requires a separately installed and explicitly started runner on an always-on computer, a bounded task queue, logs, resource limits, and a pause/stop control. The safe default is for the runner to create a separate branch and pull request; it must not merge to `main`, deploy, or access unrelated files/secrets automatically. This repository does not start such a runner by itself.
