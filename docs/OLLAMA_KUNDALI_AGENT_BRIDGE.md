# Ollama Kundali Engine Agent Bridge

Scope is intentionally restricted to one project task: complete and validate the Family Pandit Ji Kundali Engine by 11 December 2026. The bridge must not dispatch scripture, frontend, voice, marketplace, or unrelated app work.

## Specialist task routing

The `tools/ollama_agent_bridge.py` script dispatches independent, role-specific review tasks to the configured local Ollama model:

- `jyotish`: calculation conventions and mathematical correctness
- `ephemeris`: planetary astronomy, coordinate frames, time scales, ephemeris and ayanamsa
- `lagna`: ascendant, sidereal time, houses and Bhava Chalit
- `varga`: D1-D60 coverage, classical mapping variants and boundaries
- `dasha`: Vimshottari hierarchy, balance and date boundaries
- `panchang`: five Panchang limbs and angular boundaries
- `qa`: independent release-readiness audit

These are separate role prompts served by the same Ollama model, not seven separate model processes. The bridge collects their outputs in a JSON report. It does not modify source files; implementation decisions and changes remain under the maintainer's review.

## Run on the Windows development laptop

Prerequisites: Ollama running and `qwen2.5:7b` available; Python 3.10+.

From the repository root in PowerShell:

```powershell
$env:OLLAMA_AGENT_MODEL = "qwen2.5:7b"
python tools/ollama_agent_bridge.py --kundali-audit --output kundali-agent-review-2026-12-08.json
```

The default Ollama endpoint is `http://127.0.0.1:11434`. To use another reachable local endpoint, set `OLLAMA_BASE_URL`.

A successful run prints each agent's result and writes the complete report to the chosen JSON output path. A failed request is reported per agent and causes a non-zero exit code. Do not report agents as active or their findings as received until this command has actually run on the laptop and the output report is available.

## Release discipline

1. All agent assignments remain limited to Kundali Engine through 11 December 2026.
2. Agents provide independent reviews and recommendations; they do not prove astronomical accuracy.
3. Reference-chart comparison, automated tests and production container checks remain mandatory.
4. Do not merge the working PR without explicit maintainer approval.
