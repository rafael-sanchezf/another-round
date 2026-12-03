#!/usr/bin/env python3
"""A stand-in for `claude -p`, for tests only: no model is called.

Answers in `claude -p --output-format json` shape. The score comes from FAKE_CLAUDE_ANSWERS (a JSON
file of title or file name -> answer, or a list of answers for v1 and v2) when it has one for the
schema's genre list, else a fixed low-confidence answer in the first
genre of the schema. FAKE_CLAUDE_LOG (a file) gets one line per call; FAKE_CLAUDE_FAIL=auth answers
like a Claude Code with no login.
"""

import json
import os
import sys
from pathlib import Path

args = sys.argv[1:]
prompt = sys.stdin.read()


def arg(name: str) -> str | None:
    return args[args.index(name) + 1] if name in args else None


if os.environ.get("FAKE_CLAUDE_LOG"):
    with open(os.environ["FAKE_CLAUDE_LOG"], "a", encoding="utf-8") as f:
        f.write(json.dumps({"argv": args, "prompt": prompt, "cwd": os.getcwd(),
                            "env_simple": os.environ.get("CLAUDE_CODE_SIMPLE")}) + "\n")
if os.environ.get("FAKE_CLAUDE_FAIL") == "auth":
    print(json.dumps({"type": "result", "subtype": "success", "is_error": True, "total_cost_usd": 0, "usage": {},
                      "result": "Failed to authenticate: OAuth session expired and could not be refreshed"}))
    sys.exit(1)

schema = json.loads(arg("--json-schema") or "{}")
props = schema.get("properties", {})
genres = list(props.get("genre", {}).get("properties", {}))
answers = json.loads(Path(os.environ["FAKE_CLAUDE_ANSWERS"]).read_text()) if os.environ.get("FAKE_CLAUDE_ANSWERS") else {}
item = json.loads(prompt)
found = answers.get(item.get("title") or item.get("file") or "", [])
# An answer is used only for the genre list it was written for (v1 or v2).
answer = next((a for a in (found if isinstance(found, list) else [found]) if set(a.get("genre", {})) <= set(genres)), None)
if answer is None:
    answer = {"genre": {g: 1.0 if i == 0 else 0.0 for i, g in enumerate(genres)}, "year": None, "energy": 0.5,
              "mood": 0.5, "scene": None, "confidence": "low", "why": "fake scorer", "artists_guess": []}
if props:  # exactly the fields the schema asks for
    answer = {k: answer.get(k, 0.5) for k in props}
    answer["genre"] = {g: answer["genre"].get(g, 0.0) for g in genres}
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": json.dumps(answer),
                  "structured_output": answer, "total_cost_usd": 0.0,
                  "usage": {"input_tokens": 1, "output_tokens": 1}, "modelUsage": {"fake-claude": {}}}))
