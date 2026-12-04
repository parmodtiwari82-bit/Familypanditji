#!/usr/bin/env python3
"""Smoke-test a locally running Ollama model using its OpenAI-compatible API.

Configure AI_BASE_URL and AI_MODEL exactly as for the Family Pandit Ji backend.
This tool intentionally accepts loopback hosts only and never prints credentials.
"""
from __future__ import annotations

import json
import os
import sys
from urllib.error import URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen


def _local_origin(base_url: str) -> str:
    parsed = urlsplit(base_url)
    if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("AI_BASE_URL must use http://localhost, 127.0.0.1, or [::1].")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("AI_BASE_URL must not contain credentials, query parameters, or fragments.")
    if parsed.path.rstrip("/") not in {"", "/v1"}:
        raise ValueError("AI_BASE_URL path must be empty or /v1.")
    return urlunsplit((parsed.scheme, parsed.netloc, "", "", ""))


def check_ollama(base_url: str, model: str, timeout: float = 8.0) -> tuple[bool, str]:
    if not model.strip():
        return False, "AI_MODEL is empty. Set it to the exact installed Ollama model tag."
    try:
        origin = _local_origin(base_url)
        with urlopen(origin + "/api/tags", timeout=timeout) as response:
            catalogue = json.load(response)
        if not isinstance(catalogue, dict) or not isinstance(catalogue.get("models"), list):
            return False, "Ollama returned an invalid model catalogue; expected a models list."
        installed = {
            item["name"] for item in catalogue["models"]
            if isinstance(item, dict) and isinstance(item.get("name"), str)
        }
        if model not in installed:
            choices = ", ".join(sorted(installed)) or "(none found)"
            return False, f"Model '{model}' is not installed. Available models: {choices}"
        payload = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": "Reply with the single word OK."}],
            "max_tokens": 8,
            "stream": False,
        }).encode("utf-8")
        request = Request(
            origin + "/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=timeout) as response:
            result = json.load(response)
        if not isinstance(result, dict):
            return False, "Ollama returned an invalid chat-completion response."
        choices = result.get("choices")
        if not isinstance(choices, list) or not choices:
            return False, "Ollama responded, but no chat completion was returned."
        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        answer = message.get("content") if isinstance(message, dict) else None
        if not isinstance(answer, str) or not answer.strip():
            return False, "Ollama responded, but no chat completion was returned."
        return True, f"Local Ollama is ready; model '{model}' answered successfully."
    except (ValueError, URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        return False, f"Local Ollama check failed: {error.__class__.__name__}: {error}"


def main() -> int:
    base_url = os.getenv("AI_BASE_URL", "http://127.0.0.1:11434/v1")
    model = os.getenv("AI_MODEL", "")
    ok, message = check_ollama(base_url, model)
    print(message)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
