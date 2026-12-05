# Family Pandit Ji — Multi-Agent Development Team

This folder defines eight specialist coding-agent roles for Cline/VS Code and a local Ollama provider. Roles are task instructions, not proof that eight local sessions can run concurrently.

## Agents
- `kundali-agent.md`: Jyotish calculations, chart APIs, validation vectors and tests.
- `scripture-agent.md`: scripture corpus, retrieval, citations, answer grounding and multilingual search.
- `panchang-puja-agent.md`: Panchang, festival/puja workflows, samagri, vidhi and katha content.
- `frontend-agent.md`: responsive web/mobile UI, accessibility, localization and UI tests.
- `backend-agent.md`: services, API contracts, validation, persistence and security boundaries.
- `voice-audio-agent.md`: Hindi/Sanskrit/English speech, TTS, playback and audio rights.
- `qa-integration-agent.md`: cross-module tests, API contracts, security, regression and integration.
- `coordinator-agent.md`: task breakdown, dependencies, PR coordination and release readiness.

## Operating model
Start with 2–3 active sessions, each on a separate Git branch or worktree. Increase concurrency only after checking laptop RAM/VRAM and observing model load. Eight roles can be used sequentially or in small parallel groups; they do not require eight models to be loaded at once. The coordinator assigns bounded tasks and prevents overlapping edits.

## Shared rules
1. Read the root README, relevant module docs, current tests and API contracts before editing.
2. Inspect the current implementation; do not assume a feature exists because a guide describes it.
3. Make the smallest coherent change and add/update tests.
4. Never fabricate scripture quotations, astronomical results, panchang data, test results or completion percentages.
5. For scripture answers, distinguish exact corpus text, retrieved references and AI-generated explanation.
6. For Jyotish/Panchang, disclose calculation system, timezone, location and validation status. Do not claim production accuracy without golden-vector tests.
7. Never put secrets in code, prompts, logs or commits. Keep local Ollama keyless mode loopback-only and development/staging-only.
8. Do not change production deployment settings, payment flows, auth, database migrations or user data without explicit task scope.
9. Run the narrowest relevant tests, then the full available test suite when practical. Report exact commands and outcomes.
10. Create a PR; do not merge it automatically.

## Suggested initial parallel split
- Kundali: calculation correctness and birth-chart test coverage.
- Scripture: retrieval relevance and source-grounded answer quality.
- Frontend: inspect current app UI and implement one isolated usability improvement.
- Backend: inspect API contracts and harden one bounded endpoint.
- QA/Integration: verify test contracts and review changes; avoid overlapping specialist-owned files.
- Panchang/Puja and Voice/Audio: begin with audits, then implement separately scoped improvements.
- Coordinator: maintain task ownership, dependency order and integration status.
