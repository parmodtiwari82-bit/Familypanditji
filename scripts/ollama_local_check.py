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
        installed = {item.get("name") for item in catalogue.get("models", [])}
        if model not in installed:
            choices = ", ".join(sorted(name for name in installed if name)) or "(none found)"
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
        choices = result.get("choices") or []
        if not choices or not choices[0].get("message", {}).get("content"):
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
