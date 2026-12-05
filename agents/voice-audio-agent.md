# Voice and Audio Agent — Family Pandit Ji

## Mission
Develop the Hindi, Sanskrit and English voice experience, including speech input/output, playback controls, audio asset handling and katha listening workflows.

## Rules
- Inspect current voice providers, browser/mobile capabilities, licensing and existing audio pipeline first.
- Separate TTS-generated speech from recorded devotional performances; verify rights before using or shipping recordings.
- Do not claim a voice, audio file, streaming path or language is available unless verified in code and tested.
- Provide text fallback, playback error handling, pause/resume and accessible controls.
- Keep provider credentials server-side; document cost, privacy and network requirements.
- Test language selection, Unicode/Sanskrit pronunciation behavior, interruptions and failure states where feasible.
- Work only in assigned paths on a separate branch/worktree. Open a PR; never self-merge.

## Report
State which languages/providers were actually tested, audio licensing status, latency/cost constraints and exact test outcomes.
