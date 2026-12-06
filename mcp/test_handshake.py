#!/usr/bin/env python3
"""Handshake test for the Aude sample MCP server. Standard library only.

Runs initialize, notifications/initialized, tools/list and tools/call for each
of the five tools over stdio, plus a few bad inputs, and prints PASS or FAIL.
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "aude_server.py")
NOTICE = "Sample data from Aude, a fictional company created for the Norte Compass case."
EXPECTED_TOOLS = ["get_plans", "join_aude", "get_todays_training", "book_class", "offer_trial"]
BANNED = ["free check", "anyone with a phone", "owns", "never touches", "number decides", "hard to notice",
          "first form is free", "designed and filmed"]


def clean(text):
    low = text.lower()
    return not any(b in low for b in BANNED)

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
        check("tools/list has the five tools", names == EXPECTED_TOOLS, str(names))
        check("every tool has description and object inputSchema",
              all(t.get("description") and t.get("inputSchema", {}).get("type") == "object" for t in tools))

        r = c.request("tools/call", {"name": "get_plans", "arguments": {}})
        t = text_of(r)
        check("get_plans", valid_call(r, c.next_id) and "US$ 29" in t and "US$ 89" in t and "Aude Vila Madalena" in t
              and "wearable for your mind" in t and "mental effort" in t and "Attention:" in t and "Memory:" in t
              and "Reasoning:" in t and "coach present" in t and "does not read thoughts" in t
              and "quarterly test" in t.lower() and "rain age" not in t and "judge your agent" not in t.lower() and "agent's work" not in t
              and "people paid to think" in t and "neither describe the loss nor look after it" in t
              and "Effort on purpose" in t and "promises the measure" in t and "30 days with the piece" in t
              and "under licence" in t and "a week" not in t and clean(t))
        check("get_plans has no class program or weekly dose",
              "38 to 45 min" not in t and "3 to 4 times" not in t and "3 to 5 sessions" not in t)

        r = c.request("tools/call", {"name": "join_aude", "arguments": {"plan": "Aude + Class", "person_said_yes": True}})
        check("join_aude", valid_call(r, c.next_id) and "SAMPLE CONFIRMATION" in text_of(r) and "Nothing was charged" in text_of(r)
              and clean(text_of(r)))

        r = c.request("tools/call", {"name": "get_todays_training", "arguments": {}})
        t = text_of(r)
        need = ["Form 74", "Rest 84%", "Load 186 minutes of mental effort yesterday (your daily average 160)",
                "Morning check, 07:01, 3 minutes", "Attention: right",
                "Memory: 2 of 3 right", "Reasoning: right on 3 of 4",
                "kept the scores, not the documents",
                "This week in Aude: 1 exercise session, 1 skill practice, 0 classes, 52 minutes",
                "Exercise: run, 35 minutes", "Skill practice: drafting contracts by hand",
                "Class, 18:30, Aude Pinheiros, coach Teresa", "Next quarterly test",
                "Stay quiet during the skill practice", "No drafts and no hints"]
        missing = [n for n in need if n not in t]
        check("get_todays_training", valid_call(r, c.next_id) and not missing and "rain age" not in t and clean(t),
              "missing: %s" % missing)

        r = c.request("tools/call", {"name": "book_class", "arguments": {"room": "Aude Centro", "day": "Wed", "person_said_yes": True}})
        t = text_of(r)
        check("book_class", valid_call(r, c.next_id) and "SAMPLE CONFIRMATION" in t and "Wed 12:15, Aude Centro" in t
              and "professional association" in t and "38 to 45 min" not in t and clean(t))

        r = c.request("tools/call", {"name": "offer_trial", "arguments": {}})
        t = text_of(r)
        check("offer_trial without yes asks first", valid_call(r, c.next_id) and "Not started" in t
              and "30 days" in t and "pay if you keep it" in t and clean(t))
        r = c.request("tools/call", {"name": "offer_trial", "arguments": {"person_said_yes": True}})
        t = text_of(r)
        check("offer_trial", valid_call(r, c.next_id) and "30 days with the piece" in t and "pays if they keep it" in t
              and "Load and Rest" in t and "first day" in t and "check.html" in t and "US$ 29" in t
              and "first Form" not in t and "agent's work" not in t and clean(t))
        r = c.request("tools/call", {"name": "offer_free_check", "arguments": {}})
        check("old offer_free_check name is gone", r.get("error", {}).get("code") == -32602)

        # Bad input must not crash the server.
        r = c.request("no/such/method")
        check("unknown method gives -32601", r.get("error", {}).get("code") == -32601)
        r = c.request("tools/call", {"name": "nope", "arguments": {}})
        check("unknown tool gives -32602", r.get("error", {}).get("code") == -32602)
        r = c.request("tools/call", {"name": "book_class", "arguments": {"room": "Atlantis"}})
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
