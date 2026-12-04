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

## Activation requirements
To run these roles as autonomous coding workers, the repository owner must have an eligible coding-agent product enabled (for example, GitHub Copilot coding agent where available) and grant only the minimum repository permissions. If an external model runner is chosen instead, it requires a model credential stored as a repository/environment secret and may incur API charges. Do not add a credential or enable billing automatically.

## Current status
- Specialist role files and operating rules: defined in this repository.
- Autonomous parallel workers: **not activated/verified**.
- Existing GitHub Actions: validation/CI only; they do not independently author code.
- Required next verification: check whether Copilot coding agent/custom agent profiles are available for this repository and confirm the owner's preferred no-cost execution path.
