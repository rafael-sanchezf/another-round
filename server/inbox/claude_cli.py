"""Claude Code headless (`claude -p`) standing in for the Anthropic client.

The map layout scores a song with `score_song(song, versions, client)` in server/layout/score.py,
which calls `client.beta.messages.create(...)`. `ClaudeCLI` answers that one call by running
`claude -p` on this Mac, so a song is scored on Rafa's own Claude subscription with the layout's
own prompt and schema, and no API key.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

CLAUDE = os.environ.get("INBOX_CLAUDE") or str(Path.home() / ".local" / "bin" / "claude")

# Set by a parent Claude Code session (the desktop app, a terminal session). Inherited, they make the
# child skip Rafa's login (CLAUDE_CODE_SIMPLE reads only an API key) or talk to the parent's proxy.
PARENT_SESSION_VARS = ("CLAUDECODE", "CLAUDE_CODE_SIMPLE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SESSION_ID",
                       "CLAUDE_CODE_CHILD_SESSION", "CLAUDE_CODE_HOST_SESSION_ID", "CLAUDE_CODE_MESSAGING_SOCKET",
                       "CLAUDE_CODE_MESSAGING_TOKEN", "CLAUDE_CODE_EXECPATH")
PARENT_ONLY_IF_NESTED = ("ANTHROPIC_BASE_URL", "USE_STAGING_OAUTH", "USE_LOCAL_OAUTH")


class NotLoggedIn(RuntimeError):
    """`claude -p` has no login on this Mac. Fix: run `claude auth login` once in a terminal."""


class CallFailed(RuntimeError):
    pass


def clean_env(env: dict | None = None) -> dict:
    env = dict(os.environ if env is None else env)
    nested = "CLAUDECODE" in env
    for k in PARENT_SESSION_VARS:
        env.pop(k, None)
    if nested:
        for k in PARENT_ONLY_IF_NESTED:
            env.pop(k, None)
    return env


def _json_in(text: str):
    """The JSON object in a text answer, with or without a ``` fence around it."""
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        raise CallFailed(f"no JSON in the answer: {text[:200]!r}")
    return json.loads(m.group(0))


class ClaudeCLI:
    def __init__(self, model: str = "sonnet", claude: str = CLAUDE, timeout: float = 180):
        self.model = model
        self.claude = claude
        self.timeout = timeout
        self.calls: list[dict] = []  # one per call: seconds, model, notional cost, tokens, ok
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    @property
    def label(self) -> str:
        return f"claude -p --model {self.model}"

    def _create(self, *, system: str, messages: list[dict], output_config: dict | None = None, **_ignored):
        """The one call score_song() makes. Model, effort and betas are the API's; the CLI uses its own."""
        schema = ((output_config or {}).get("format") or {}).get("schema")
        content = messages[-1]["content"]
        prompt = content if isinstance(content, str) else "".join(b.get("text", "") for b in content)
        answer = self.ask(system, prompt, schema)
        return SimpleNamespace(stop_reason="end_turn", stop_details=None,
                               content=[SimpleNamespace(type="text", text=json.dumps(answer, ensure_ascii=False))])

    def ask(self, system: str, prompt: str, schema: dict | None = None) -> dict:
        cmd = [self.claude, "-p", "--model", self.model, "--output-format", "json", "--system-prompt", system,
               "--tools", "", "--strict-mcp-config", "--no-session-persistence"]
        if schema:
            cmd += ["--json-schema", json.dumps(schema)]
        t0 = time.monotonic()
        rec = {"model": self.model, "ok": False}
        self.calls.append(rec)
        try:
            # A neutral folder: the repo's CLAUDE.md is not loaded into the scorer.
            p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=self.timeout,
                               cwd=tempfile.gettempdir(), env=clean_env())
        except FileNotFoundError as e:
            raise NotLoggedIn(f"Claude Code is not at {self.claude}") from e
        except subprocess.TimeoutExpired as e:
            raise CallFailed(f"claude -p took over {self.timeout:.0f} s") from e
        finally:
            rec["seconds"] = round(time.monotonic() - t0, 2)
        try:
            d = json.loads(p.stdout)
        except json.JSONDecodeError:
            raise CallFailed(f"claude -p exit {p.returncode}: {(p.stderr or p.stdout)[-300:].strip()}") from None
        rec["cost_usd_notional"] = d.get("total_cost_usd")
        usage = d.get("usage") or {}
        rec["tokens"] = {k: usage.get(k) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens",
                                                   "cache_creation_input_tokens") if usage.get(k) is not None}
        if d.get("modelUsage"):
            rec["model"] = next(iter(d["modelUsage"]))
        if d.get("is_error"):
            msg = str(d.get("result") or d.get("subtype") or "error")
            if re.search(r"authenticat|log ?in|oauth|api key", msg, re.I):
                raise NotLoggedIn(f"claude -p: {msg}. Run `claude auth login` once in a terminal.")
            raise CallFailed(f"claude -p: {msg}")
        answer = d.get("structured_output")
        if not isinstance(answer, dict):
            answer = _json_in(d.get("result") or "")
        rec["ok"] = True
        return answer
