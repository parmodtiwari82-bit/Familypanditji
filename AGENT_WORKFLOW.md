# Multi-Agent Workflow (Cline + Ollama)

## Purpose
Use eight specialist role prompts to organize parallel development. The role prompts live in `agents/`. Eight roles do not mean eight local models must run simultaneously.

## Local prerequisites
- Ollama installed and running on the Windows laptop.
- A coding model actually downloaded (check with `ollama list`; do not assume a model tag).
- VS Code with Cline installed and configured to use Ollama at `http://127.0.0.1:11434`.
- Open the repository folder in VS Code and confirm the active Git branch before editing.

## Starting an agent
1. Create a dedicated branch/worktree for that agent.
2. Start a separate Cline task/session.
3. Paste the relevant `agents/<role>.md` instructions and one bounded task.
4. Require the agent to inspect first, implement, run tests and summarize.
5. Review its diff; then open a PR. Integrate only after review and CI.

## Eight work lanes
| Agent | Lane | Ownership |
|---|---|---|
| Kundali | Jyotish calculation | Kundli APIs, astronomy calculations, golden vectors |
| Scripture | Pandit Ji answers | corpus, retrieval, citations, grounding |
| Panchang/Puja | Ritual calendar | Panchang, festivals, puja, samagri, katha |
| Frontend | User experience | screens, navigation, localization, accessibility |
| Backend | Services and APIs | endpoints, schemas, persistence, validation |
| Voice/Audio | Speech experience | Hindi/Sanskrit/English voice, TTS, playback, audio assets |
| QA/Integration | Verification | CI, contracts, security, regression tests |
| Coordinator | Planning and release | task board, dependencies, PR review, release readiness |

## Parallelism rules
- Start with 2–3 active sessions. Raise concurrency only after checking RAM/VRAM and confirming the model can stay loaded without excessive swapping or queueing.
- Separate branches/worktrees are mandatory for concurrent code changes.
- Avoid overlapping file ownership. QA reviews specialist changes rather than editing their files by default.
- One coordinator maintains a task board and resolves conflicts.
- Never run migrations or production deployment from an agent task.
- No agent may merge its own PR.

## Current verification boundary
The repository supports a local Ollama provider in development/staging. This repository configuration does not prove Ollama is running on the user's PC, that a model is installed, or that any Cline sessions are currently active. Verify those locally in VS Code before calling agents connected.
