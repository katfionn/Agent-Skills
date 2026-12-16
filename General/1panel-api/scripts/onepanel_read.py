#!/usr/bin/env python3
"""1Panel v2 Multi-Server READ-ONLY (L0) Entrypoint.

Safe to add to any Agent runtime's auto-approve / allowlist (Claude Code, Codex, Cursor,
Antigravity, Qoder, Trae, Manus, OpenHands, etc.).
Permits ONLY L0 operations (read-only APIs + explicitly allowlisted ONEPANEL_L0_SCRIPTS
and ONEPANEL_L0_COMMANDS). Any L1 or L2 request is hard-blocked with exit code 3.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import onepanel_client as client


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="onepanel_read.py",
        description="1Panel v2 Multi-Server L0-only read/inspect CLI (auto-approvable).",
    )
    client.add_common_flags(parser)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("servers", help="List all configured 1Panel servers, policies, and sources.")
    sub.add_parser("config-check", help="Inspect active server config, policy, and L0 allowlists.")

    p_pol = sub.add_parser("policy-check", help="Evaluate the permission tier (L0/L1/L2) for a request.")
    client.add_policy_check_arguments(p_pol)

    sub.add_parser("tags", help="List all 52 API tags and operation counts.")

    p_search = sub.add_parser("search", help="Search all 614 endpoints by keyword/tag/method/tier.")
    p_search.add_argument("query", nargs="?", default="", help="Space-separated keywords to match.")
    p_search.add_argument("--tag", help="Filter by tag substring.")
    p_search.add_argument("--method", help="Filter by HTTP method.")
    p_search.add_argument("--tier", choices=["L0", "L1", "L2"], help="Filter by default permission tier.")
    p_search.add_argument("--limit", type=int, default=30, help="Max results to display (0 = unlimited).")

    p_desc = sub.add_parser("describe", help="Show full parameters, resolved schemas, and default tier.")
    p_desc.add_argument("method", help="HTTP method.")
    p_desc.add_argument("path", help="Endpoint path.")

    p_call = sub.add_parser("call", help="Execute an L0 API request (hard-blocks L1 and L2).")
    client.add_call_arguments(p_call, include_approval_flags=False)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    handlers = {
        "servers": client.cmd_servers,
        "config-check": client.cmd_config_check,
        "policy-check": client.cmd_policy_check,
        "tags": client.cmd_tags,
        "search": client.cmd_search,
        "describe": client.cmd_describe,
        "call": lambda a: client.execute_call(a, entrypoint="read"),
    }
    try:
        return handlers[args.command](args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
