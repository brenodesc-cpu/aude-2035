"""Aude sample MCP server over Streamable HTTP, as a Vercel Python function.

Stateless: every POST carries one JSON-RPC message and gets one JSON answer.
No sessions, no SSE streams, no auth (sample data only). All protocol logic
lives in mcp/aude_core.py, shared with the stdio server.

Transport rules followed (modelcontextprotocol.io, Streamable HTTP):
- POST with a request: 200 application/json with the JSON-RPC response.
- POST with a notification or a response: 202 with no body.
- A batch (JSON array) is rejected with 400: from 2025-06-18 on, the body
  must be a single message.
- GET and DELETE: 405 (no standalone SSE stream, no sessions).
- MCP-Protocol-Version header: an unsupported value gets 400 with
  UnsupportedProtocolVersionError. A missing header is treated as 2025-03-26.
- Modern requests (protocol version in params._meta) must carry matching
  MCP-Protocol-Version, Mcp-Method and, for tools/call, Mcp-Name headers;
  a missing or mismatched header gets 400 with HeaderMismatch (-32020).
- Origin: a present but invalid Origin gets 403 (DNS rebinding guard). When
  the server is reached on a local address, only local origins are accepted.
- Mcp-Session-Id and Last-Event-ID are ignored; no session id is minted.
"""

import base64
import json
import os
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, "mcp"))

import aude_core  # noqa: E402

MAX_BODY = 1024 * 1024
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
    "Access-Control-Allow-Headers": ("Content-Type, Accept, Authorization, MCP-Protocol-Version, "
                                     "Mcp-Method, Mcp-Name, Mcp-Session-Id, Last-Event-ID"),
    "Access-Control-Max-Age": "86400",
}


def _host_only(value):
    """Host name without port, lower case. Handles [::1]:3000."""
    value = (value or "").strip().lower()
    if value.startswith("["):
        return value[1:value.find("]")] if "]" in value else value
    return value.rsplit(":", 1)[0] if value.count(":") == 1 else value


def origin_allowed(origin, host_header):
    if origin is None:
        return True  # non-browser clients send no Origin
    try:
        parts = urlsplit(origin)
    except ValueError:
        return False
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    if _host_only(host_header) in LOCAL_HOSTS or _host_only(host_header) == "::1":
        return parts.hostname in LOCAL_HOSTS or parts.hostname == "::1"
    return True  # public sample endpoint: any well-formed web origin may call it


def decode_header_value(value):
    if value.startswith("=?base64?") and value.endswith("?="):
        try:
            return base64.b64decode(value[len("=?base64?"):-2], validate=True).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            return None
    return value


def header_problem(msg, headers):
    """Return (code, message, data) when the headers break the transport rules, else None."""
    header_version = headers.get("MCP-Protocol-Version")
    if header_version is not None and header_version not in aude_core.ALL_VERSIONS:
        return (aude_core.UNSUPPORTED_VERSION, "Unsupported protocol version",
                {"supported": aude_core.ALL_VERSIONS, "requested": header_version})
    body_version = aude_core.message_version(msg)
    if body_version is None or not aude_core.is_request(msg):
        return None  # legacy request (or notification): body carries no version to compare
    if header_version is None:
        return (aude_core.HEADER_MISMATCH, "Header mismatch: MCP-Protocol-Version header is missing", None)
    if header_version != body_version:
        return (aude_core.HEADER_MISMATCH,
                "Header mismatch: MCP-Protocol-Version header value '{}' does not match body value '{}'".format(
                    header_version, body_version), None)
    method_header = headers.get("Mcp-Method")
    if method_header is None:
        return (aude_core.HEADER_MISMATCH, "Header mismatch: Mcp-Method header is missing", None)
    if method_header != msg["method"]:
        return (aude_core.HEADER_MISMATCH,
                "Header mismatch: Mcp-Method header value '{}' does not match body value '{}'".format(
                    method_header, msg["method"]), None)
    if msg["method"] == "tools/call":
        name_header = headers.get("Mcp-Name")
        if name_header is None:
            return (aude_core.HEADER_MISMATCH, "Header mismatch: Mcp-Name header is missing", None)
        body_name = msg["params"].get("name")
        if decode_header_value(name_header) != body_name:
            return (aude_core.HEADER_MISMATCH,
                    "Header mismatch: Mcp-Name header does not match body value '{}'".format(body_name), None)
    return None


def status_for(response, modern):
    error = response.get("error") if isinstance(response, dict) else None
    if not error:
        return 200
    code = error.get("code")
    if code in (aude_core.PARSE_ERROR, aude_core.INVALID_REQUEST,
                aude_core.HEADER_MISMATCH, aude_core.UNSUPPORTED_VERSION):
        return 400
    if code == aude_core.METHOD_NOT_FOUND and modern:
        return 404
    return 200


class handler(BaseHTTPRequestHandler):
    server_version = "aude-mcp-sample"

    def log_message(self, fmt, *args):
        sys.stderr.write("[aude-http] " + (fmt % args) + "\n")

    def _send(self, status, payload=None, extra=None):
        body = b""
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        for k, v in CORS_HEADERS.items():
            self.send_header(k, v)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        if payload is not None:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _origin_ok(self):
        if origin_allowed(self.headers.get("Origin"), self.headers.get("Host")):
            return True
        self._send(403, aude_core.error_response(None, aude_core.INVALID_REQUEST, "Forbidden origin"))
        return False

    def do_OPTIONS(self):
        self._send(204)

    def _not_allowed(self):
        if self._origin_ok():
            self._send(405, aude_core.error_response(None, aude_core.INVALID_REQUEST,
                                                     "Method not allowed. Send JSON-RPC with POST."),
                       {"Allow": "POST, OPTIONS"})

    do_GET = _not_allowed
    do_DELETE = _not_allowed
    do_PUT = _not_allowed
    do_PATCH = _not_allowed

    def do_POST(self):
        if not self._origin_ok():
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if length < 0 or length > MAX_BODY:
            self._send(400, aude_core.error_response(None, aude_core.INVALID_REQUEST, "Invalid Content-Length"))
            return
        raw = self.rfile.read(length) if length else b""
        try:
            msg = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self._send(400, aude_core.parse_error_response())
            return
        if isinstance(msg, list):
            self._send(400, aude_core.error_response(
                None, aude_core.INVALID_REQUEST, "Batches are not supported: send one JSON-RPC message per POST"))
            return
        problem = header_problem(msg, self.headers)
        if problem is not None:
            code, message, data = problem
            rid = msg.get("id") if isinstance(msg, dict) else None
            self._send(400, aude_core.error_response(rid, code, message, data))
            return
        response = aude_core.handle_message(msg)
        if response is None:
            self._send(202)
            return
        self._send(status_for(response, aude_core.message_version(msg) is not None), response)
