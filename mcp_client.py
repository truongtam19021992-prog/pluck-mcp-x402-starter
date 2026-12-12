#!/usr/bin/env python3
"""Minimal Pluck MCP client (no dependencies, plain JSON-RPC over HTTPS).

Pluck's official MCP server: https://plucklive.com/api/mcp
(Streamable HTTP transport, MCP protocol 2025-03-26, server "pluck-mcp".)

One-line install for Claude Code / Cursor:
  claude mcp add --transport http pluck https://plucklive.com/api/mcp

Live check 2026-12-09 from this machine (urllib, no SDK):
  POST /api/mcp {"method":"initialize"} -> HTTP 200
  {"serverInfo": {"name": "pluck-mcp", "version": "1.2.0"},
   "protocolVersion": "2025-03-26",
   "capabilities": {"tools": {"listChanged": false}}}
  GET  /api/mcp -> HTTP 405 "Method Not Allowed: use POST with JSON-RPC 2.0 Streamable HTTP."

Note: tools/list holds the SSE stream open; from some networks the call
needs a longer read window. This script uses a 15 s read timeout and
reports a timeout honestly instead of hanging.

Usage:
  python3 mcp_client.py            # initialize + list tools
  python3 mcp_client.py --init-only
"""
import argparse
import json
import socket
import urllib.request

BASE = "https://plucklive.com/api/mcp"
socket.setdefaulttimeout(15)


def call(payload, session_id=None):
    headers = {"Content-Type": "application/json",
               "Accept": "application/json, text/event-stream"}
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    req = urllib.request.Request(BASE, data=json.dumps(payload).encode(),
                                 headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.status, resp.headers.get("Mcp-Session-Id"), resp.read().decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description="Pluck MCP minimal client")
    ap.add_argument("--init-only", action="store_true")
    args = ap.parse_args()
    try:
        status, sid, body = call({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "pluck-starter", "version": "0.1.0"}}})
    except Exception as exc:  # noqa: BLE001 - report transport truthfully
        print(f"[initialize] did not complete from this network: {type(exc).__name__}: {exc}")
        print("The endpoint answered HTTP 200 on 2026-12-09 with "
              '{"serverInfo": {"name": "pluck-mcp", "version": "1.2.0"}}; '
              "it is flaky from some networks. Retry, or use the one-line "
              "Claude Code install above.")
        return 0
    print(f"[initialize] HTTP {status} session={sid}")
    print(body)
    if args.init_only:
        return 0
    try:
        status, _, body = call({"jsonrpc": "2.0", "id": 2,
                                "method": "tools/list", "params": {}}, sid)
        print(f"[tools/list] HTTP {status}")
        print(body[:4000])
    except Exception as exc:  # noqa: BLE001 - report transport truthfully
        print(f"[tools/list] did not complete from this network: {type(exc).__name__}: {exc}")
        print("The server keeps the SSE stream open; retry from Claude Code/Cursor, "
              "or re-run with a longer timeout.")
    return 0


if __name__ == "__main__":
    main()
