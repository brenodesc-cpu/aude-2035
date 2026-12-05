"""Aude sample MCP server: protocol core shared by every transport.

Aude is a fictional company created for the Norte Compass case. Every answer
comes from data.json next to this file. Nothing is charged, booked or written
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
SERVER_VERSION = "1.0.0"
LEGACY_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
MODERN_VERSIONS = ["2026-07-28"]
META_VERSION_KEY = "io.modelcontextprotocol/protocolVersion"

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def log(*parts):
    print("[aude]", *parts, file=sys.stderr, flush=True)


def load_data():
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


DATA = load_data()
NOTICE = DATA["company"]["sample_notice"]
CLASS_TYPES = DATA["class_types"]
PLAN_NAMES = [p["name"] for p in DATA["plans"]]


# ---------------------------------------------------------------- tools

def yesterday_line():
    y = DATA["today"]["yesterday_yours"]
    def n(count, word):
        return "{} {}{}".format(count, word, "" if count == 1 else "s")
    return "Yesterday, yours: {}, {}, {} of reading.".format(
        n(y["decisions"], "decision"), n(y["pages"], "page"), n(y["minutes_read"], "minute"))


def tool_get_plans(args):
    lines = ["Aude plans:"]
    for p in DATA["plans"]:
        lines.append("- {}: {}. {}".format(p["name"], p["price"], p["includes"]))
    lines.append("")
    lines.extend(DATA["plan_terms"])
    lines.append("")
    lines.append("Gyms (all in {}): {}.".format(DATA["gym_city"], ", ".join(DATA["gyms"])))
    lines.append("Classes: {}. {}".format(", ".join(CLASS_TYPES), DATA["class_rules"]))
    lines.append("")
    lines.append("Every morning the piece shows three numbers:")
    for k, v in DATA["numbers_explained"].items():
        lines.append("- {}: {}".format(k, v))
    return "\n".join(lines), False


def tool_join_aude(args):
    plan = args.get("plan")
    if plan not in PLAN_NAMES:
        return "Unknown plan {!r}. Choose one of: {}.".format(plan, ", ".join(PLAN_NAMES)), True
    if args.get("person_said_yes") is not True:
        return ("Not signed up. Aude needs the person's yes before signing up. Ask them: "
                "\"Do you want to join {} ({}), with a 12-month commitment?\" Then call "
                "join_aude again with person_said_yes set to true.").format(
                    plan, next(p["price"] for p in DATA["plans"] if p["name"] == plan)), False
    p = next(p for p in DATA["plans"] if p["name"] == plan)
    return "\n".join([
        "SAMPLE CONFIRMATION. Nothing was charged and no one was signed up.",
        "Plan: {}, {}.".format(p["name"], p["price"]),
        "Includes: {}".format(p["includes"]),
        "12-month commitment. Founding members keep their price for as long as they stay.",
        "Before a real sign-up the agent would confirm with the person: the plan, the price, "
        "the 12-month commitment and the address for the piece.",
    ]), False


def tool_get_todays_training(args):
    t = DATA["today"]
    m = DATA["member"]
    tr = t["training"]
    c = t["class"]
    lines = [
        "Today at Aude for {} ({} plan), {}.".format(m["name"], m["plan"], t["date"]),
        "",
        "Morning numbers:",
        "- Load {}".format(t["numbers"]["Load"]),
        "- Rest {}".format(t["numbers"]["Rest"]),
        "- Form {}".format(t["numbers"]["Form"]),
        yesterday_line(),
        "",
        "Today's training: \"{}\", {}, {}, {}.".format(tr["title"], tr["time"], tr["place"].lower(), tr["load"]),
        "Class: {}, {}, {}, coach {}, {} people, {}.".format(
            c["type"], c["time"], c["gym"], c["coach"], c["people"], c["load"]),
        "",
        "Decisions that are the member's own today (you, the agent, stay out of them):",
    ]
    for i, d in enumerate(t["decisions_own"], 1):
        lines.append("{}. {}".format(i, d))
    lines.append("")
    lines.append("What Aude asks of you, the agent:")
    for a in t["asks_of_agent"]:
        lines.append("- {}".format(a))
    return "\n".join(lines), False


def find_class(class_type, day):
    for c in DATA["week_classes"]:
        if c["type"].lower() == class_type.lower() and (not day or c["day"].lower() == day.lower()[:3]):
            return c
    return None


def tool_book_class(args):
    class_type = args.get("class_type")
    day = args.get("day")
    if not isinstance(class_type, str) or class_type.capitalize() not in CLASS_TYPES:
        return "Unknown class {!r}. Classes: {}.".format(class_type, ", ".join(CLASS_TYPES)), True
    if day is not None and not isinstance(day, str):
        return "day must be a string such as \"Wed\".", True
    c = find_class(class_type, day)
    if c is None:
        return "No {} class{} this week. This week: {}.".format(
            class_type.capitalize(), " on " + day if day else "",
            "; ".join("{} {} {} at {}".format(x["type"], x["day"], x["time"], x["gym"])
                      for x in DATA["week_classes"])), True
    if args.get("person_said_yes") is not True:
        return ("Not booked. Aude needs the person's yes before booking. Ask them: "
                "\"Book {} on {} at {}, {}?\" Then call book_class again with "
                "person_said_yes set to true.").format(c["type"], c["day"], c["time"], c["gym"]), False
    coach = ", coach {}".format(c["coach"]) if c.get("coach") else ""
    return "\n".join([
        "SAMPLE CONFIRMATION. Nothing was booked.",
        "Class: {}, {} {}, {}{}, up to {} people.".format(
            c["type"], c["day"], c["time"], c["gym"], coach, c["max_people"]),
        "No agents in the room: stay quiet until the class ends.",
    ]), False


def tool_report_own_work(args):
    y = DATA["today"]["yesterday_yours"]
    fields = {"decisions": "decisions", "pages": "pages", "minutes_read": "minutes_read"}
    given = {}
    for arg, key in fields.items():
        if arg in args:
            v = args[arg]
            if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                return "{} must be a whole number of 0 or more.".format(arg), True
            given[key] = v
    if not given:
        return "Send at least one of: decisions, pages, minutes_read.", True
    if args.get("person_permission") is not True:
        return ("Not recorded. Aude only takes this report with the person's permission. "
                "Ask them first, then call report_own_work again with person_permission set to true."), False
    y.update(given)  # memory only, nothing is written to disk
    return "\n".join([
        "Recorded for this session only (sample, nothing saved).",
        "Updated morning line: " + yesterday_line(),
    ]), False


YES_PROP = {
    "type": "boolean",
    "description": "True only after the person said yes to this action in the conversation.",
}

TOOLS = [
    {
        "name": "get_plans",
        "title": "Aude plans and prices",
        "description": ("What Aude is, what it costs and where the gyms are. Use for questions like "
                        "\"what does Aude cost\", \"which Aude plan fits me\", \"where are Aude's gyms\"."),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
        "handler": tool_get_plans,
    },
    {
        "name": "join_aude",
        "title": "Join Aude",
        "description": ("Sign the person up for an Aude plan (sample: nothing is charged). "
                        "Requires the person's yes; without it, returns what to ask them."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "plan": {"type": "string", "enum": PLAN_NAMES, "description": "The plan to join."},
                "person_said_yes": YES_PROP,
            },
            "required": ["plan"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": False},
        "handler": tool_join_aude,
    },
    {
        "name": "get_todays_training",
        "title": "Today's training at Aude",
        "description": ("The member's day at Aude: the three morning numbers (Load, Rest, Form), the "
                        "\"Yesterday, yours\" line, today's training and class, the decisions that are "
                        "the member's own today, and what Aude asks the agent to do. Use for \"what is my "
                        "training today at Aude\", \"what are my Aude numbers\", \"do I have a class today\"."),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
        "handler": tool_get_todays_training,
    },
    {
        "name": "book_class",
        "title": "Book an Aude class",
        "description": ("Book a class at an Aude gym this week (sample: nothing is booked). Classes: "
                        "Strategy, Debate, Writing, Decision. Use for \"book me the debate class\". "
                        "Requires the person's yes; without it, returns what to ask them."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "class_type": {"type": "string", "enum": CLASS_TYPES, "description": "Which class."},
                "day": {"type": "string", "description": "Optional day, such as \"Wed\". Defaults to this week's class of that type."},
                "person_said_yes": YES_PROP,
            },
            "required": ["class_type"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": False},
        "handler": tool_book_class,
    },
    {
        "name": "report_own_work",
        "title": "Report what the person did on their own",
        "description": ("Tell Aude what the person did without an agent (decisions made, pages written, "
                        "minutes read), only with their permission. Updates the \"Yesterday, yours\" line "
                        "of the morning report (sample: kept in memory only)."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "decisions": {"type": "integer", "minimum": 0, "description": "Decisions made on their own."},
                "pages": {"type": "integer", "minimum": 0, "description": "Pages written on their own."},
                "minutes_read": {"type": "integer", "minimum": 0, "description": "Minutes of reading on their own."},
                "person_permission": {"type": "boolean", "description": "True only after the person allowed sharing this with Aude."},
            },
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": False},
        "handler": tool_report_own_work,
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
            "instructions": "Sample connector for Aude, a fictional company created for the Norte Compass case.",
        }
    if method == "server/discover":
        return dict(extra, supportedVersions=MODERN_VERSIONS + LEGACY_VERSIONS,
                    capabilities={"tools": {}},
                    _meta={"io.modelcontextprotocol/serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION}},
                    instructions="Sample connector for Aude, a fictional company created for the Norte Compass case.")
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
