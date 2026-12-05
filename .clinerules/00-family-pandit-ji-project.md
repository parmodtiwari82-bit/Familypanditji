# Family Pandit Ji — Cline Project Rules

## Mission
Build and maintain Family Pandit Ji as a reliable Sanatan digital ecosystem. Work incrementally, preserve existing architecture, and verify every change.

## Working rules
- Read relevant code, tests, README, and project documentation before editing.
- Make the smallest complete change. Avoid broad rewrites and unrelated formatting.
- Never claim a feature is complete unless implementation and relevant tests demonstrate it.
- Preserve Hindi, Sanskrit, and English support. Keep religious content respectful and source-attributed.
- Scripture answers must cite exact indexed sources and verse/section where available. Never fabricate quotations or references.
- Kundli and Panchang calculations must be deterministic, timezone/location-aware, and covered by independent golden tests.
- Keep routine scripture retrieval self-hostable; do not silently add paid APIs, external search dependencies, or human-review requirements.
- Ollama is an optional local inference provider. Check endpoint reachability and exact installed model tag before relying on it.
- Never expose API keys, tokens, passwords, private data, or .env contents in logs, commits, screenshots, or responses.
- Do not commit secrets, local databases, model weights, build outputs, or personal data.
- Do not change production data, deploy, publish releases, or merge pull requests without explicit user approval.

## Validation
- Add or update focused tests for every behavior change.
- Run focused tests first, then broader tests when practical.
- Report exact commands and pass/fail outcomes. If local tests cannot run, say why and use CI where available.
- Review git diff for accidental changes before committing.
- Keep commits focused and descriptive.

## Collaboration
- Explain risky assumptions before irreversible changes.
- Prefer a branch and pull request over direct commits to main.
- Do not overwrite another agent's uncommitted work. Check git status first.