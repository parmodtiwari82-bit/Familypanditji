# Local Coding Agent Setup (Cline + Ollama)

This repository can be edited with the Cline VS Code extension while using a local Ollama model. This setup is optional and does not require Codex.

## 1. Confirm Cline is installed
In VS Code, open Extensions (Ctrl+Shift+X) and search for Cline. The extension identifier is saoudrizwan.claude-dev. If installed, open its sidebar icon. If not, install the official Cline extension from the VS Code Marketplace.
The repository recommends the extension through .vscode/extensions.json; it does not silently install extensions.

## 2. Confirm Ollama
In PowerShell run:

    ollama list
    ollama ps
    Invoke-RestMethod http://127.0.0.1:11434/api/tags

The previously reported workstation model is qwen2.5:7b. Confirm that exact tag appears in ollama list before selecting it.
If Ollama is not running, run ollama serve and keep that terminal open.

## 3. Configure Cline to use Ollama
In Cline provider/model settings, select Ollama as the API provider. Set the base URL to:

    http://127.0.0.1:11434

Choose the exact installed model tag, for example:

    qwen2.5:7b

Save settings and use Cline's connection/model test if available. UI labels may vary by extension version. Do not paste cloud API keys into this local-only setup.

## 4. Open the project and start safely
Open the repository root folder in VS Code. Cline should load repository guidance from .clinerules/.
Start with this read-only request:

    Inspect the Family Pandit Ji repository. Do not edit files yet. Summarize the architecture, current failing tests, and the smallest safe next task. Do not access secrets or deploy anything.

Then allow a small, reviewable task. Review the diff and run tests before accepting changes.

## Important limits
- These files configure repository guidance and recommend Cline; they cannot verify whether Cline is installed on a particular Windows machine.
- The repository cannot remotely configure Cline's private VS Code user settings. The Ollama provider, URL, and model must be selected in local Cline settings.
- Ollama runs on the workstation and consumes its CPU/RAM/GPU. A 7B model may be slower or less capable than hosted coding models.
- Do not grant broad auto-approval for destructive commands, secret access, deployments, or Git pushes. Review each proposed action.