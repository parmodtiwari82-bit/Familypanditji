# Family Pandit Ji — Multi-Agent Operating Model

## Purpose
Use specialist coding-agent roles to shorten delivery time without sacrificing correctness, source integrity, privacy, or release safety.

## Specialist lanes
1. **Backend Specialist** — APIs, Kundli, Panchang, astronomy adapters, data contracts.
2. **Scripture and Q&A Specialist** — first-party corpus, ingestion, retrieval, provenance, citations, multilingual answers.
3. **App and Voice Specialist** — frontend/mobile UX, voice, katha, aarti, sadhana, alarm.
4. **QA and Security Specialist** — independent tests, regression, privacy, security, release evidence.
5. **Integration Lead** — task decomposition, branch coordination, integration, PR readiness.

Role instructions live in `.github/agents/*.agent.md`. These are reusable agent profiles/instructions; their presence alone does **not** start autonomous workers or prove that GitHub Copilot coding agent is enabled for this account/repository.

## Execution model
- One bounded task per agent run; independent lanes may run in parallel only when file ownership does not overlap.
- Each task starts from a recorded base commit and uses its own branch or isolated worktree.
- Agent output must include a concise plan, changed files, commit SHA, test commands/results, risks, and blockers.
- Integration Lead reviews the diff; QA/Security performs an independent review.
- Pull requests remain open for human review. No automatic merge or production deployment.

## Mandatory safety and quality gates
- No infinite self-triggering workflow. Runs must have a finite task, timeout, retry cap, and stop condition.
- No paid API/provider, billing, new external account, or recurring service without explicit user approval.
- No secrets or private birth/user data in logs, prompts, commits, fixtures, or public issues.
- Scripture claims must preserve source/edition/location/provenance. File integrity is not textual authenticity; a citation match is not semantic proof.
- Rights status must be checked before adding full scripture editions, translations, lyrics, or audio.
- Approximate astrology calculations must be labelled approximate until validated against trusted reference cases.
- Device-specific alarm/background audio behavior requires real Android device testing; CI/API tests are not proof of native playback.

## Zero-cost activation path
See [FREE_MULTI_AGENT_SETUP.md](FREE_MULTI_AGENT_SETUP.md) for the step-by-step route.

- Preferred: run GitHub Copilot CLI on the user's own laptop/desktop and select a locally hosted Ollama model. This avoids paid model API inference; the user's hardware and electricity are still required.
- Alternative: Copilot Free CLI has limited AI usage and a documented fleet concurrency limit of 2. Stop when the free allowance is exhausted; never enable usage-based billing.
- GitHub Copilot Cloud Agent is not part of the Free plan. Do not enable it or any paid plan for this project.
- GitHub Actions are used for deterministic CI only. They cannot create code autonomously without a model runtime.

## Current status
- Specialist role files and operating rules: defined in this repository.
- Free execution instructions: documented in `docs/FREE_MULTI_AGENT_SETUP.md`.
- Autonomous parallel workers: **not yet started or verified**; local setup must be completed on the user's computer.
- Existing GitHub Actions: validation/CI only; they do not independently author code.
