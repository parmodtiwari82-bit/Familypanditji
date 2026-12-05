# Zero-cost multi-agent setup (Family Pandit Ji)

## Decision: no paid services
The project must not enable paid Copilot Cloud Agent, paid model APIs, GitHub Models (retired), Replit, or any recurring subscription. Do not add billing, API keys, or repository secrets for this setup.

## Recommended zero-model-API-cost path: local Ollama + Copilot CLI
GitHub documents that Copilot CLI can discover locally hosted Ollama models and can delegate independent work to parallel subagents with `/fleet`. The model inference then runs on the user's own computer; this avoids an external model API bill. Hardware, electricity, and internet costs still exist.

1. Use a Windows/macOS/Linux laptop or desktop (not just the GitHub mobile app).
2. Install Ollama from https://ollama.com/download and install a coding-capable model. Example from the Ollama terminal:
   ```sh
   ollama pull qwen3:8b
   ```
   Choose a smaller model if the computer does not have enough memory/storage. Tool-calling and streaming support are important; quality and speed depend on hardware/model.
3. Install GitHub CLI and GitHub Copilot CLI using the official instructions:
   - https://cli.github.com/
   - https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/overview
4. Sign in to GitHub as prompted, then clone the agent-profile branch:
   ```sh
   git clone --branch automation/multi-agent-team-foundation https://github.com/parmodtiwari82-bit/Familypanditji.git
   cd Familypanditji
   ```
5. Start Ollama and then start Copilot CLI in this repository:
   ```sh
   copilot
   ```
6. In Copilot CLI, type `/model`, select the discovered Ollama model under **Local and self-hosted**, and choose **Add and use for this session**. Confirm the selected model is the local Ollama model before sending project code.
7. Use `/fleet` with a bounded task. Example:
   ```text
   /fleet For this task only, split work between the Backend Specialist and QA & Security Specialist. Work on separate files/branches where practical, run focused tests, do not merge or deploy, and report commits, test results, and blockers.
   ```
8. Use `/tasks` to inspect subagent progress. Stop agents if scope expands or the machine is under load.

## Alternative: Copilot Free hosted inference
GitHub currently lists Copilot CLI as included in Copilot Free and documents a limited Free AI usage allowance. The Free plan's fleet concurrency limit is 2. This is quota-limited, not unlimited. Use only within the displayed free allowance; do not enable paid usage or upgrade. If the free allowance is exhausted, stop and wait for reset or switch to local Ollama.

## Boundaries and expectations
- The repository's five `.agent.md` profiles define specialist roles. They are not five permanently running services.
- `/fleet` starts parallel subagents for a bounded task; it does not mean agents keep coding when the CLI/laptop is closed.
- Local Ollama inference requires the user's computer to remain on and Ollama running. There is no free always-on cloud computer included in this plan.
- GitHub Actions remain for deterministic CI, validation, and tests; they do not generate code by themselves.
- Keep tasks short and independent to avoid merge conflicts. Free Copilot fleet concurrency is documented as 2; do not expect five simultaneous workers on the Free plan.
- Never commit `~/.copilot/providers.json`, API keys, tokens, personal data, or birth details. Do not add secrets to GitHub.
- Do not enable usage-based billing, paid model inference, paid runners, cloud agent, automatic merge, or production deployment.
- All agent changes must be reviewed and tested. PRs remain unmerged until the repository owner approves.

## Official references
- Copilot CLI and fleet: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/overview
- Custom agents in CLI: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli
- Ollama/local models: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-llm-models
- Fleet parallelization: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/speed-up-task-completion
- Copilot plan comparison and limits: https://github.com/features/copilot/plans
