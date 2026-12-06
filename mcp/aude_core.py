"""Aude sample MCP server: protocol core shared by every transport.

Aude is a fictional company created for the Norte Compass case. Every answer
comes from data.json next to this file. Nothing is charged, sent or written
to disk.

`handle_message(msg)` takes one parsed JSON-RPC message and returns the
response dict, or None when no response is due (notifications, responses).
The stdio server (aude_server.py) and the HTTP function (api/mcp.py) both
call it, so the protocol logic lives only here.

Protocol notes (checked against modelcontextprotocol.io):
- Legacy clients (revisions 2025-11-25 and earlier) open with `initialize`;
  the server echoes the requested version when supported, otherwise answers
  with its latest legacy version.
- Modern clients (revision 2026-07-28) send the version in
  params._meta["io.modelcontextprotocol/protocolVersion"] on every request and
  may call `server/discover`. Unsupported versions get error -32022.
"""

import json
import os
import sys

SERVER_NAME = "aude"
SERVER_VERSION = "2.0.0"
LEGACY_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
MODERN_VERSIONS = ["2026-07-28"]
META_VERSION_KEY = "io.modelcontextprotocol/protocolVersion"
INSTRUCTIONS = ("Sample connector for Aude, a fictional company created for the Norte Compass case. "
                "With the person's permission, read get_recommendations and arrange the day around them: "
                "move a meeting, protect a block, remind them when to sleep. Leave the work itself as it is.")

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def log(*parts):
    print("[aude]", *parts, file=sys.stderr, flush=True)


def load_data():
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


DATA = load_data()
NOTICE = DATA["company"]["sample_notice"]
PLAN_NAMES = [DATA["plan"]["name"]]


# ---------------------------------------------------------------- tools

def tool_get_plans(args):
    c, p = DATA["company"], DATA["plan"]
    lines = ["Aude. " + c["what"], c["problem"], c["for_whom"], c["founded"], "",
             "The plan: {}, {}. {}".format(p["name"], p["price"], p["includes"])]
    lines.extend("- " + t for t in p["terms"])
    lines += ["", "The piece: " + DATA["piece"], "", "What it reads, every day:"]
    lines.extend("- " + r for r in DATA["readings_explained"])
    lines += ["", "What you train (five capacities, measured during training with the piece on):"]
    lines.extend("- " + x for x in DATA["capacities_explained"])
    lines += ["", "The training, at home from day one:"]
    lines.extend("- " + x for x in DATA["training"])
    lines += ["", DATA["promise"], c["data_rule"]]
    return "\n".join(lines), False


def tool_get_readings(args):
    t, m = DATA["today"], DATA["member"]
    lines = ["Yesterday's readings for {} ({}), {}. Each one against the member's own average.".format(
        m["name"], m["role"], t["yesterday"]), ""]
    for r in t["readings"]:
        line = "- {}: {} ({}).".format(r["name"], r["value"], r["average"])
        if r["note"]:
            line += " " + r["note"]
        lines.append(line)
    lines += ["", "The piece reads how the mind is working, never what the person thinks.",
              "Read these only with the person's permission."]
    return "\n".join(lines), False


def tool_get_recommendations(args):
    t = DATA["today"]
    lines = ["Today's recommendations, {}.".format(t["date"]), ""]
    for i, r in enumerate(t["recommendations"], 1):
        lines.append("{}. {}".format(i, r["say"]))
        lines.append("   Why: " + r["why"])
        lines.append("   What the agent may arrange:")
        lines.extend("   - " + a for a in r["agent_may"])
        lines.append("")
    lines.append("Rules for the agent:")
    lines.extend("- " + a for a in t["agent_rules"])
    return "\n".join(lines), False


def tool_get_todays_training(args):
    t = DATA["today"]
    s = t["session"]
    weakest = next(c for c in t["capacities"] if c["weakest"])
    lines = ["Today's training, {}.".format(t["date"]), "",
             "Weakest capacity: {}, now {} (it was {}).".format(weakest["name"].lower(), weakest["value"], weakest["start"]),
             "Today's session for it: {}, {}.".format(s["what"], s["time"]),
             s["target"], s["difficulty"], "", "All five capacities:"]
    for c in t["capacities"]:
        lines.append("- {}: {}{}.".format(c["name"], c["value"], " (" + c["start"] + ")" if c["start"] else ""))
    lines += ["", "What the agent may arrange: protect {} for the session, with no calls and no messages until it ends.".format(s["time"]),
              DATA["promise"]]
    return "\n".join(lines), False


def tool_join_aude(args):
    plan = args.get("plan", PLAN_NAMES[0])
    if plan not in PLAN_NAMES:
        return "Unknown plan {!r}. Aude has one plan: {}.".format(plan, PLAN_NAMES[0]), True
    p = DATA["plan"]
    if args.get("person_said_yes") is not True:
        return ("Not signed up. Aude needs the person's yes before signing up. Ask them: "
                "\"Do you want to join Aude for {}, piece included, with the first 30 days free?\" "
                "Then call join_aude again with person_said_yes set to true.").format(p["price"]), False
    return "\n".join([
        "SAMPLE CONFIRMATION. Nothing was charged and no one was signed up.",
        "Plan: {}, {}. {}".format(p["name"], p["price"], p["includes"]),
        p["terms"][0],
        "Before a real sign-up the agent would confirm with the person the price, the address for the piece, "
        "and whether Aude may send its recommendations to this agent.",
    ]), False


def tool_offer_trial(args):
    if args.get("person_said_yes") is not True:
        return ("Not started. Offer it first. Ask the person: \"Aude sends you a piece to wear behind the ear. "
                "The first 30 days are free, and you pay US$ 29 a month if you keep it. In those 30 days it learns "
                "your patterns and starts telling you what to do each day. Do you want to start?\" "
                "Then call offer_trial again with person_said_yes set to true."), False
    return "\n".join([
        "SAMPLE. Nothing was sent, charged or saved.",
        "The 30 days: " + DATA["trial"]["what"],
        "After the 30 days: {}, {}, piece included.".format(DATA["plan"]["name"], DATA["plan"]["price"]),
        "Before a real start the agent would confirm with the person the address for the piece.",
    ]), False


YES_PROP = {
    "type": "boolean",
    "description": "True only after the person said yes to this action in the conversation.",
}
NO_ARGS = {"type": "object", "properties": {}, "additionalProperties": False}
READ_ONLY = {"readOnlyHint": True, "openWorldHint": False}
WRITES = {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": False}

TOOLS = [
    {
        "name": "get_plans",
        "title": "What Aude is and what it costs",
        "description": ("What Aude is, who it is for, the plan (US$ 29 a month, piece included, first 30 days free), "
                        "the six readings, the five capacities and the training. Use for \"what is Aude\", "
                        "\"what does Aude cost\"."),
        "inputSchema": NO_ARGS,
        "annotations": READ_ONLY,
        "handler": tool_get_plans,
    },
    {
        "name": "get_readings",
        "title": "Yesterday's readings",
        "description": ("The member's six readings from yesterday (reasoning, attention, fatigue, sleep, stress, "
                        "recovery), each against their own average. Read only with the person's permission. "
                        "Use for \"how was my mind yesterday\", \"how did I sleep\"."),
        "inputSchema": NO_ARGS,
        "annotations": READ_ONLY,
        "handler": tool_get_readings,
    },
    {
        "name": "get_recommendations",
        "title": "Today's recommendations",
        "description": ("Today's recommendations for the member, each with the reason from their own data and what "
                        "the agent may arrange: move a meeting, protect a block, remind them when to sleep. The agent "
                        "arranges the day and leaves the work itself as it is. Use for \"what does Aude say today\", "
                        "\"plan my day around Aude\"."),
        "inputSchema": NO_ARGS,
        "annotations": READ_ONLY,
        "handler": tool_get_recommendations,
    },
    {
        "name": "get_todays_training",
        "title": "Today's training",
        "description": ("The member's weakest capacity and today's session for it: a real activity without the "
                        "agent, with today's target. Also the five capacities against where they started. "
                        "Use for \"what is my training today\"."),
        "inputSchema": NO_ARGS,
        "annotations": READ_ONLY,
        "handler": tool_get_todays_training,
    },
    {
        "name": "offer_trial",
        "title": "Offer the first 30 days free",
        "description": ("Offer a person who is not a member the first 30 days free with the piece; they pay if they "
                        "keep it. Requires the person's yes; without it, returns what to ask them (sample: nothing "
                        "is sent or charged)."),
        "inputSchema": {"type": "object", "properties": {"person_said_yes": YES_PROP}, "additionalProperties": False},
        "annotations": WRITES,
        "handler": tool_offer_trial,
    },
    {
        "name": "join_aude",
        "title": "Join Aude",
        "description": ("Sign the person up for Aude, US$ 29 a month (sample: nothing is charged). "
                        "Requires the person's yes; without it, returns what to ask them."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "plan": {"type": "string", "enum": PLAN_NAMES, "description": "The plan. Aude has one."},
                "person_said_yes": YES_PROP,
            },
            "additionalProperties": False,
        },
        "annotations": WRITES,
        "handler": tool_join_aude,
    },
]
TOOLS_BY_NAME = {t["name"]: t for t in TOOLS}


def tool_list():
    return [{k: v for k, v in t.items() if k != "handler"} for t in TOOLS]


# ---------------------------------------------------------------- JSON-RPC

class RpcError(Exception):
    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.code, self.message, self.data = code, message, data


def requested_modern_version(params):
    meta = params.get("_meta") if isinstance(params, dict) else None
    if isinstance(meta, dict) and META_VERSION_KEY in meta:
        return meta[META_VERSION_KEY]
    return None


def handle(method, params):
    """Return the result object for a request, or raise RpcError."""
    modern = requested_modern_version(params)
    if modern is not None and modern not in MODERN_VERSIONS:
        raise RpcError(-32022, "Unsupported protocol version",
                       {"supported": MODERN_VERSIONS + LEGACY_VERSIONS, "requested": modern})
    extra = {"resultType": "complete"} if modern else {}

    if method == "initialize":
        asked = params.get("protocolVersion")
        version = asked if asked in LEGACY_VERSIONS else LEGACY_VERSIONS[0]
        return {
            "protocolVersion": version,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": SERVER_NAME, "title": "Aude (sample)", "version": SERVER_VERSION},
            "instructions": INSTRUCTIONS,
        }
    if method == "server/discover":
        return dict(extra, supportedVersions=MODERN_VERSIONS + LEGACY_VERSIONS,
                    capabilities={"tools": {}},
                    _meta={"io.modelcontextprotocol/serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION}},
                    instructions=INSTRUCTIONS)
    if method == "ping":
        return dict(extra)
    if method == "tools/list":
        return dict(extra, tools=tool_list())
    if method == "tools/call":
        name = params.get("name")
        tool = TOOLS_BY_NAME.get(name) if isinstance(name, str) else None
        if tool is None:
            raise RpcError(-32602, "Unknown tool: {}".format(name))
        args = params.get("arguments")
        if args is None:
            args = {}
        if not isinstance(args, dict):
            raise RpcError(-32602, "arguments must be an object")
        try:
            text, is_error = tool["handler"](args)
        except Exception as e:  # never crash on a tool
            log("tool error:", repr(e))
            text, is_error = "Aude could not run {}: {}".format(name, e), True
        return dict(extra, content=[{"type": "text", "text": text + "\n\n" + NOTICE}], isError=is_error)
    raise RpcError(-32601, "Method not found: {}".format(method))


def error_response(rid, code, message, data=None):
    err = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": rid, "error": err}


PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
HEADER_MISMATCH = -32020
UNSUPPORTED_VERSION = -32022
ALL_VERSIONS = MODERN_VERSIONS + LEGACY_VERSIONS


def parse_error_response():
    return error_response(None, PARSE_ERROR, "Parse error")


def is_request(msg):
    return isinstance(msg, dict) and isinstance(msg.get("method"), str) and "id" in msg


def message_version(msg):
    """The modern protocol version declared in a message's _meta, or None."""
    if isinstance(msg, dict) and isinstance(msg.get("params"), dict):
        return requested_modern_version(msg["params"])
    return None


def handle_message(msg):
    """Handle one parsed JSON-RPC message. Returns a response dict or None."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        if isinstance(msg, dict) and "method" not in msg and ("result" in msg or "error" in msg):
            return None  # a response sent to us; nothing to do
        rid = msg.get("id") if isinstance(msg, dict) else None
        return error_response(rid, INVALID_REQUEST, "Invalid Request")
    method = msg["method"]
    params = msg.get("params")
    if params is None:
        params = {}
    if "id" not in msg:  # notification: never answered
        if method == "notifications/initialized":
            log("client initialized")
        return None
    rid = msg["id"]
    if not isinstance(params, dict):
        return error_response(rid, -32602, "params must be an object")
    try:
        return {"jsonrpc": "2.0", "id": rid, "result": handle(method, params)}
    except RpcError as e:
        return error_response(rid, e.code, e.message, e.data)
    except Exception as e:
        log("internal error:", repr(e))
        return error_response(rid, -32603, "Internal error")
