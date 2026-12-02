"""Thin, dependency-free wrappers around the LLM back-ends used in this project.

Every back-end exposes the same function signature:
    complete(system: str, user: str, model: str, temperature: float, max_tokens: int) -> str
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import urllib.request


def _post_json(url: str, payload: dict, headers: dict, timeout: int = 300) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def anthropic_complete(system, user, model, temperature=0.0, max_tokens=2000):
    """Anthropic Messages API. Needs ANTHROPIC_API_KEY."""
    key = os.environ["ANTHROPIC_API_KEY"]
    base = os.environ.get("ANTHROPIC_API_URL", "https://api.anthropic.com")
    data = _post_json(
        f"{base}/v1/messages",
        {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        },
        {"x-api-key": key, "anthropic-version": "2023-06-01"},
    )
    return "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")


def openai_complete(system, user, model, temperature=0.0, max_tokens=2000):
    """Any OpenAI-compatible chat endpoint (OpenAI, Groq, Together, Ollama, vLLM ...).

    Uses OPENAI_API_KEY and OPENAI_BASE_URL (default https://api.openai.com/v1).
    For a local Ollama: OPENAI_BASE_URL=http://localhost:11434/v1 OPENAI_API_KEY=ollama
    """
    key = os.environ.get("OPENAI_API_KEY", "")
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    data = _post_json(
        f"{base}/chat/completions",
        {
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        },
        {"Authorization": f"Bearer {key}"},
    )
    return data["choices"][0]["message"]["content"]


def claude_cli_complete(system, user, model, temperature=0.0, max_tokens=2000):
    """Calls a logged-in Claude Code CLI (`claude -p`) with tools and settings disabled.

    The CLI does not expose temperature/max_tokens, so those arguments are ignored
    (the run metadata records this).
    """
    exe = shutil.which("claude")
    if not exe:
        raise RuntimeError("`claude` CLI not found on PATH")
    cmd = [
        exe, "-p",
        "--model", model,
        "--system-prompt", system,
        "--tools", "",
        "--strict-mcp-config",
        "--setting-sources", "",
        "--no-session-persistence",
        "--output-format", "json",
    ]
    proc = subprocess.run(cmd, input=user, capture_output=True, text=True, timeout=600,
                          cwd=os.path.expanduser("~"))
    if proc.returncode != 0:
        raise RuntimeError(f"claude CLI failed: {proc.stderr or proc.stdout}")
    out = json.loads(proc.stdout)
    if out.get("is_error"):
        raise RuntimeError(f"claude CLI error: {out.get('result')}")
    return out["result"]


PROVIDERS = {
    "anthropic": anthropic_complete,
    "openai": openai_complete,
    "claude-cli": claude_cli_complete,
}
