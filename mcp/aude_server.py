#!/usr/bin/env python3
"""Aude sample MCP server over stdio (Python standard library only).

One JSON-RPC 2.0 message per line on stdin and stdout, logs on stderr only.
All protocol logic lives in aude_core.py.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import aude_core  # noqa: E402


def send(msg):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def process_line(line):
    try:
        msg = json.loads(line)
    except ValueError:
        send(aude_core.parse_error_response())
        return
    response = aude_core.handle_message(msg)
    if response is not None:
        send(response)


def main():
    for stream in (sys.stdin, sys.stdout):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    aude_core.log("Aude sample server ready on stdio")
    for raw in sys.stdin:
        line = raw.strip()
        if line:
            process_line(line)
    aude_core.log("stdin closed, exiting")


if __name__ == "__main__":
    main()
