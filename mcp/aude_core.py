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
ROOM_NAMES = [r["name"] for r in DATA["rooms"]]
PLAN_NAMES = [p["name"] for p in DATA["plans"]]


# ---------------------------------------------------------------- tools

def week_line():
    w = DATA["today"]["week_so_far"]
    def n(count, one, many):
        return "{} {}".format(count, one if count == 1 else many)
    return "This week in Aude: {}, {}, {}, {} minutes of training.".format(
        n(w["exercise"], "exercise session", "exercise sessions"),
        n(w["practice"], "skill practice", "skill practices"),
        n(w["classes"], "class", "classes"), w["minutes"])


def tool_get_plans(args):
    c = DATA["company"]
    lines = ["Aude: " + c["headline"] + " " + c["what"], c["for_whom"], c["work_and_care"], c["founded"], "", "Plans:"]
    for p in DATA["plans"]:
        lines.append("- {}: {}. {}".format(p["name"], p["price"], p["includes"]))
    lines.append("")
    lines.extend(DATA["plan_terms"])
    lines.append("")
    lines.append("The three numbers:")
    for k, v in DATA["numbers_explained"].items():
        lines.append("- {}: {}".format(k, v))
    lines.append("The morning check, three parts:")
    for p in DATA["check_parts"]:
        lines.append("- " + p)
    lines.append(DATA["check_privacy"])
    lines.append("The piece: " + DATA["piece"])
    lines.append("Quarterly test: " + DATA["quarterly_test"])
    lines.append("")
    lines.append("The training week:")
    for t in DATA["training_week"]:
        lines.append("- " + t)
    lines.append("The class: " + DATA["class_rules"])
    for b in DATA["class_blocks"]:
        lines.append("- " + b)
    lines.append("")
    lines.append("Aude rooms: " + DATA["network"])
    for r in DATA["rooms"]:
        lines.append("- {}: {}.".format(r["name"], r["kind"]))
    lines.append("")
    lines.append("Free check: {} {}".format(DATA["free_check"]["what"], DATA["free_check"]["sample"]))
    return "\n".join(lines), False


def tool_join_aude(args):
    plan = args.get("plan")
    if plan not in PLAN_NAMES:
        return "Unknown plan {!r}. Choose one of: {}.".format(plan, ", ".join(PLAN_NAMES)), True
    p = next(p for p in DATA["plans"] if p["name"] == plan)
    if args.get("person_said_yes") is not True:
        return ("Not signed up. Aude needs the person's yes before signing up. Ask them: "
                "\"Do you want to join {} ({})?\" Then call join_aude again with "
                "person_said_yes set to true.").format(plan, p["price"]), False
    return "\n".join([
        "SAMPLE CONFIRMATION. Nothing was charged and no one was signed up.",
        "Plan: {}, {}.".format(p["name"], p["price"]),
        "Includes: {}".format(p["includes"]),
        "Before a real sign-up the agent would confirm with the person: the plan, the price, "
        "the address for the piece, and the permission for Aude to read their work of the day before for the morning check.",
    ]), False


def tool_get_todays_training(args):
    t = DATA["today"]
    m = DATA["member"]
    mc = t["morning_check"]
    c = t["class"]
    lines = [
        "Today at Aude for {} ({} plan), {}.".format(m["name"], m["plan"], t["date"]),
        "",
        "Today's numbers:",
        "- Form {}".format(t["numbers"]["Form"]),
        "- Rest {}".format(t["numbers"]["Rest"]),
        "- Load {}".format(t["numbers"]["Load"]),
        "",
        "Morning check, {}, {}, {}:".format(mc["time"], mc["length"], mc["score"]),
    ]
    lines.extend("- " + p for p in mc["parts"])
    lines.append("Aude kept the scores, not the documents.")
    lines.append("")
    lines.append(week_line())
    lines.append("Today's training:")
    for tr in t["training"]:
        lines.append("- {}, {}. {}. {}.".format(tr["what"], tr["time"], tr["place"], tr["load"]))
    lines.append("- Class, {}, {}, coach {}, {} people, 45 minutes. {}.".format(
        c["time"], c["room"], c["coach"], c["people"], c["load"]))
    lines.append("")
    lines.append("Next quarterly test: {}.".format(t["next_quarterly_test"]))
    lines.append("")
    lines.append("What Aude asks of you, the agent:")
    for a in t["asks_of_agent"]:
        lines.append("- {}".format(a))
    return "\n".join(lines), False


def find_room(room):
    for r in ROOM_NAMES:
        if r.lower() == room.lower() or r.lower() == "aude " + room.lower():
            return r
    return None


def tool_book_class(args):
    room = args.get("room")
    day = args.get("day")
    if room is not None and (not isinstance(room, str) or find_room(room) is None):
        return "Unknown room {!r}. Aude rooms: {}.".format(room, ", ".join(ROOM_NAMES)), True
    if day is not None and not isinstance(day, str):
        return "day must be a string such as \"Wed\".", True
    room = find_room(room) if room else None
    match = [c for c in DATA["week_classes"]
             if (room is None or c["room"] == room) and (not day or c["day"].lower() == day.lower()[:3])]
    if not match:
        return "No class{}{} this week. This week: {}.".format(
            " at " + room if room else "", " on " + day if day else "",
            "; ".join("{} {} at {}".format(x["day"], x["time"], x["room"]) for x in DATA["week_classes"])), True
    c = match[0]
    if args.get("person_said_yes") is not True:
        return ("Not booked. Aude needs the person's yes before booking. Ask them: "
                "\"Book the class on {} at {}, {}?\" Then call book_class again with "
                "person_said_yes set to true.").format(c["day"], c["time"], c["room"]), False
    coach = ", coach {}".format(c["coach"]) if c.get("coach") else ""
    kind = next(r["kind"] for r in DATA["rooms"] if r["name"] == c["room"])
    return "\n".join([
        "SAMPLE CONFIRMATION. Nothing was booked.",
        "Class: {} {}, {} ({}){}, 45 minutes, up to {} people.".format(
            c["day"], c["time"], c["room"], kind, coach, c["max_people"]),
        "The four blocks:",
    ] + ["- " + b for b in DATA["class_blocks"]] + [
        "The host never sees the member's numbers.",
        "No agents in the room: stay quiet until the class ends.",
    ]), False


def tool_offer_free_check(args):
    fc = DATA["free_check"]
    if args.get("person_said_yes") is not True:
        return ("Not started. Offer it first. Ask the person: \"Aude has a free 3-minute check of how sharp "
                "your mind is, built on your own work from yesterday. You find the one fact Aude changed in a "
                "text from your day, explain from memory a decision you made yesterday, and solve one small "
                "problem before you see any answer. Aude needs your permission to read yesterday's work, keeps "
                "the score and does not keep the documents. It gives your first Form. Do you want to take it "
                "now?\" Then call "
                "offer_free_check again with person_said_yes set to true."), False
    lines = [
        "SAMPLE. No check was run, no work was read and nothing was saved.",
        "The free check: " + fc["what"],
        "Three parts, 3 minutes in all, each marked right or wrong:",
    ]
    lines.extend("- " + p for p in DATA["check_parts"])
    lines.append(DATA["check_privacy"])
    lines.append("Stay quiet while the person takes it: no hints and no answers.")
    lines.append(fc["sample"])
    return "\n".join(lines), False


YES_PROP = {
    "type": "boolean",
    "description": "True only after the person said yes to this action in the conversation.",
}

TOOLS = [
    {
        "name": "get_plans",
        "title": "Aude plans and prices",
        "description": ("What Aude is (the wearable for your mind), what it costs, the three numbers, the piece, "
                        "the training week and where the Aude rooms are. Use for questions like \"what does Aude "
                        "cost\", \"which Aude plan fits me\", \"where are Aude's rooms\"."),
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
        "description": ("The member's day at Aude: today's three numbers (Form, how sharp the mind is; Rest, last "
                        "night's sleep; Load, yesterday's minutes of mental effort against their own average), the three "
                        "parts of this morning's check marked right or wrong, the week's training so far, today's "
                        "training (exercise, skill practice, the class), the next quarterly test, and what Aude asks "
                        "the agent to do outside work. Read the numbers only with the person's permission. Use for \"what is my "
                        "training today at Aude\", \"what are my Aude numbers\", \"do I have a class today\"."),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
        "handler": tool_get_todays_training,
    },
    {
        "name": "book_class",
        "title": "Book an Aude class",
        "description": ("Book the weekly 45-minute class in an Aude room this week (sample: nothing is booked). "
                        "Aude rooms are in São Paulo: one owned by Aude, the rest licensed inside gyms, a "
                        "university and a professional association. Use for \"book my Aude class\", \"book a class "
                        "at Aude Centro on Wednesday\". Requires the person's yes; without it, returns what to ask them."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "room": {"type": "string", "enum": ROOM_NAMES, "description": "Optional Aude room. Defaults to the first class this week."},
                "day": {"type": "string", "description": "Optional day, such as \"Wed\"."},
                "person_said_yes": YES_PROP,
            },
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": False},
        "handler": tool_book_class,
    },
    {
        "name": "offer_free_check",
        "title": "Offer the free Aude check",
        "description": ("Offer the person Aude's free 3-minute check of how sharp their mind is, built on their own "
                        "work of the day before and read with their permission: attention (find the one fact Aude "
                        "changed in a text from their day), memory (explain from memory a decision they made "
                        "yesterday), reasoning (solve one small problem before seeing any answer). Aude keeps the "
                        "score, not the documents. It gives their first Form, without "
                        "the piece. Requires the person's yes; without it, returns what to ask them (sample: no check is run)."),
        "inputSchema": {
            "type": "object",
            "properties": {"person_said_yes": YES_PROP},
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
        "handler": tool_offer_free_check,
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
