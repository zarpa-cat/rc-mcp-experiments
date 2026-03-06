#!/usr/bin/env python3
"""
Thin MCP client for RevenueCat's MCP server (HTTP-SSE).

Usage:
    python mcp_client.py tools/list
    python mcp_client.py tools/call mcp_RC_get_project '{}'
    python mcp_client.py tools/call mcp_RC_get_overview_metrics '{"project_id": "projXXX"}'

Environment:
    RC_SECRET_KEY  — Your RevenueCat secret API key
"""

import json
import os
import sys
import httpx

MCP_URL = "https://mcp.revenuecat.ai/mcp"
RC_SECRET_KEY = os.getenv("RC_SECRET_KEY")

if not RC_SECRET_KEY:
    print("ERROR: RC_SECRET_KEY environment variable not set", file=sys.stderr)
    sys.exit(1)


def call_mcp(method: str, params: dict) -> dict:
    """Call the RC MCP server and return the parsed response."""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params,
    }
    headers = {
        "Authorization": f"Bearer {RC_SECRET_KEY}",
        "Content-Type": "application/json",
        # Both Accept headers required — omitting either gives -32000 Not Acceptable
        "Accept": "application/json, text/event-stream",
    }

    response = httpx.post(MCP_URL, json=payload, headers=headers, timeout=30)
    response.raise_for_status()

    # Parse SSE response: extract the data: line
    for line in response.text.splitlines():
        if line.startswith("data:"):
            data = line[5:].strip()
            return json.loads(data)

    raise ValueError(f"No data line found in SSE response:\n{response.text}")


def tools_list() -> None:
    result = call_mcp("tools/list", {})
    tools = result.get("result", {}).get("tools", [])
    print(f"Tools ({len(tools)} total):\n")
    for tool in tools:
        name = tool.get("name", "?")
        desc = tool.get("description", "")[:80]
        print(f"  {name}")
        if desc:
            print(f"    {desc}")
    print(f"\nTotal: {len(tools)}")


def tools_call(tool_name: str, args: dict) -> None:
    result = call_mcp("tools/call", {"name": tool_name, "arguments": args})
    content = result.get("result", {}).get("content", [])
    for block in content:
        if block.get("type") == "text":
            print(block.get("text", ""))


def main() -> None:
    args = sys.argv[1:]

    if not args:
        print(__doc__)
        sys.exit(0)

    command = args[0]

    if command == "tools/list":
        tools_list()

    elif command == "tools/call":
        if len(args) < 2:
            print("Usage: mcp_client.py tools/call <tool_name> [json_args]")
            sys.exit(1)
        tool_name = args[1]
        tool_args = json.loads(args[2]) if len(args) > 2 else {}
        tools_call(tool_name, tool_args)

    else:
        # Generic: pass method and params directly
        params = json.loads(args[1]) if len(args) > 1 else {}
        result = call_mcp(command, params)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
