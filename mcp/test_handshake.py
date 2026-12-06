#!/usr/bin/env python3
"""Handshake test for the Aude sample MCP server. Standard library only.

Runs initialize, notifications/initialized, tools/list and tools/call for each
of the six tools over stdio, plus a few bad inputs, and prints PASS or FAIL.
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "aude_server.py")
NOTICE = "Sample data from Aude, a fictional company created for the Norte Compass case."
EXPECTED_TOOLS = ["get_plans", "get_readings", "get_recommendations", "get_todays_training", "offer_trial", "join_aude"]
BANNED = ["free check", "anyone with a phone", "never touches", "hard to notice", "morning check", "3-minute",
          "quarterly", "aude room", "book_class", "us$ 89", "employers", "gym for", "asks you questions", "\u2014",
          "reads your thoughts"]
OLD_NAMES = ["Load", "Rest", "Form"]


def clean(text):
    low = text.lower()
    words = set(text.replace(".", " ").replace(",", " ").replace(":", " ").replace("(", " ").split())
    return not any(b in low for b in BANNED) and not any(n in words for n in OLD_NAMES)

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


class Client:
    def __init__(self):
        self.p = subprocess.Popen([sys.executable, SERVER], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, encoding="utf-8")
        self.next_id = 0

    def raw(self, line):
        self.p.stdin.write(line + "\n")
        self.p.stdin.flush()

    def notify(self, method, params=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.raw(json.dumps(msg))

    def request(self, method, params=None):
        self.next_id += 1
        msg = {"jsonrpc": "2.0", "id": self.next_id, "method": method}
        if params is not None:
            msg["params"] = params
        self.raw(json.dumps(msg))
        return self.read()

    def read(self):
        line = self.p.stdout.readline()
        if not line:
            raise RuntimeError("server closed stdout")
        return json.loads(line)

    def close(self):
        self.p.stdin.close()
        try:
            return self.p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.p.kill()
            return None


def text_of(resp):
    return resp["result"]["content"][0]["text"]


def valid_call(resp, rid):
    r = resp.get("result", {})
    c = r.get("content")
    return (resp.get("jsonrpc") == "2.0" and resp.get("id") == rid
            and isinstance(c, list) and c and c[0].get("type") == "text"
            and isinstance(c[0].get("text"), str) and r.get("isError") is False
            and c[0]["text"].rstrip().endswith(NOTICE))


def main():
    c = Client()
    try:
        r = c.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                     "clientInfo": {"name": "test", "version": "1"}})
        res = r.get("result", {})
        check("initialize echoes supported version", res.get("protocolVersion") == "2025-06-18")
        check("initialize capabilities are tools only", res.get("capabilities") == {"tools": {}})
        check("initialize serverInfo name is aude", res.get("serverInfo", {}).get("name") == "aude")

        c.notify("notifications/initialized")
        check("ping", c.request("ping").get("result") == {})

        r = c.request("tools/list")
        tools = r.get("result", {}).get("tools", [])
        names = [t.get("name") for t in tools]
        check("tools/list has the six tools", names == EXPECTED_TOOLS, str(names))
        check("every tool has description and object inputSchema",
              all(t.get("description") and t.get("inputSchema", {}).get("type") == "object" for t in tools))

        r = c.request("tools/call", {"name": "get_plans", "arguments": {}})
        t = text_of(r)
        need = ["US$ 29 a month", "piece is included", "first 30 days are free", "pay if you keep it",
                "people paid to think", "neither describe the loss nor look after it", "never what you think",
                "Reasoning:", "Attention:", "Fatigue:", "Sleep:", "Stress:", "Recovery:",
                "Assessment:", "No games", "no gain in intelligence", "agent you already have"]
        missing = [n for n in need if n not in t]
        check("get_plans", valid_call(r, c.next_id) and not missing and clean(t), "missing: %s" % missing)
        check("get_plans has one plan and no rooms or classes",
              "US$ 89" not in t and "room" not in t.lower() and "class" not in t.lower() and "every three months" not in t)

        r = c.request("tools/call", {"name": "get_readings", "arguments": {}})
        t = text_of(r)
        need = ["Reasoning: 38 minutes", "your average 71", "Attention: longest stretch 12 minutes",
                "Fatigue: fresh from 9:00 to 11:20", "Sleep: 5 h 40 min", "Stress:", "Recovery: 35 minutes",
                "own average", "never what the person thinks", "permission"]
        missing = [n for n in need if n not in t]
        check("get_readings", valid_call(r, c.next_id) and not missing and clean(t), "missing: %s" % missing)

        r = c.request("tools/call", {"name": "get_recommendations", "arguments": {}})
        t = text_of(r)
        need = ["Be asleep by 22:30", "Put the hard thing between 9:00 and 11:00", "30 minutes of reading",
                "Why:", "What the agent may arrange:", "Bedtime reminder", "Move the meeting",
                "Protect 18:30 to 19:00", "Leave the work itself as it is", "permission"]
        missing = [n for n in need if n not in t]
        check("get_recommendations", valid_call(r, c.next_id) and not missing and t.count("Why:") in (2, 3) and clean(t),
              "missing: %s" % missing)

        r = c.request("tools/call", {"name": "get_todays_training", "arguments": {}})
        t = text_of(r)
        need = ["Weakest capacity: longest attention", "Long reading on paper, without the agent",
                "Today's target: 16 minutes", "the target goes up", "All five capacities", "no gain in intelligence"]
        missing = [n for n in need if n not in t]
        check("get_todays_training", valid_call(r, c.next_id) and not missing and "game" not in t.lower() and clean(t),
              "missing: %s" % missing)

        r = c.request("tools/call", {"name": "offer_trial", "arguments": {}})
        t = text_of(r)
        check("offer_trial without yes asks first", valid_call(r, c.next_id) and "Not started" in t
              and "30 days are free" in t and "if you keep it" in t and clean(t))
        r = c.request("tools/call", {"name": "offer_trial", "arguments": {"person_said_yes": True}})
        t = text_of(r)
        check("offer_trial", valid_call(r, c.next_id) and "SAMPLE" in t and "pays if they keep it" in t
              and "US$ 29" in t and "learns" in t and clean(t))

        r = c.request("tools/call", {"name": "join_aude", "arguments": {"person_said_yes": True}})
        check("join_aude", valid_call(r, c.next_id) and "SAMPLE CONFIRMATION" in text_of(r) and "Nothing was charged" in text_of(r)
              and "US$ 29" in text_of(r) and clean(text_of(r)))

        for gone in ["book_class", "offer_free_check"]:
            r = c.request("tools/call", {"name": gone, "arguments": {}})
            check("old tool %s is gone" % gone, r.get("error", {}).get("code") == -32602)

        # Bad input must not crash the server.
        r = c.request("no/such/method")
        check("unknown method gives -32601", r.get("error", {}).get("code") == -32601)
        r = c.request("tools/call", {"name": "nope", "arguments": {}})
        check("unknown tool gives -32602", r.get("error", {}).get("code") == -32602)
        r = c.request("tools/call", {"name": "join_aude", "arguments": {"plan": "Gold"}})
        check("bad argument gives isError true", r.get("result", {}).get("isError") is True)
        c.raw("this is not json")
        check("garbage line gives -32700", c.read().get("error", {}).get("code") == -32700)
        r = c.request("tools/call", {"name": "join_aude", "arguments": {"plan": "Aude"}})
        check("join_aude without yes asks first", "Not signed up" in text_of(r))
        r = c.request("tools/list", {"_meta": {"io.modelcontextprotocol/protocolVersion": "1900-01-01"}})
        check("unsupported modern version gives -32022", r.get("error", {}).get("code") == -32022)
        check("server still answers after bad input", c.request("ping").get("result") == {})
    except Exception as e:
        check("no exception during the run", False, repr(e))
    finally:
        code = c.close()
        check("server exits cleanly when stdin closes", code == 0, "exit code %r" % code)

    ok = sum(1 for _, passed, _ in results if passed)
    for name, passed, detail in results:
        print("%s  %s%s" % ("PASS" if passed else "FAIL", name, "" if passed or not detail else "  (" + detail + ")"))
    print("\n%s: %d of %d checks passed" % ("PASS" if ok == len(results) else "FAIL", ok, len(results)))
    sys.exit(0 if ok == len(results) else 1)


if __name__ == "__main__":
    main()
