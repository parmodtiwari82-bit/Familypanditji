# Family Pandit Ji — Multi-Agent Development Team

This folder defines four specialist coding-agent roles for use with Cline/VS Code and the local Ollama provider.

## Agents
- `kundali-agent.md`: Jyotish calculations, chart APIs, validation vectors and tests.
- `scripture-agent.md`: scripture corpus, retrieval, citations, answer grounding and multilingual search.
- `panchang-puja-agent.md`: Panchang, festival/puja workflows, samagri, vidhi and katha content.
- `qa-integration-agent.md`: cross-module tests, API contracts, security, regression and integration.

## Operating model
Run each role as a separate Cline task/session. Give each agent a separate Git branch or worktree. The coordinator assigns one bounded task at a time, records the touched paths, and integrates changes through pull requests. Do not let two agents edit the same files concurrently.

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

## Suggested parallel task split
- Kundali: calculation correctness and birth-chart test coverage.
- Scripture: retrieval relevance and source-grounded answer quality.
- Panchang/Puja: identify missing live-data and content gates; implement isolated improvements.
- QA/Integration: test contracts and detect regressions; avoid editing specialist-owned files until coordinated.
