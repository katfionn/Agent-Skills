#!/usr/bin/env python3
"""1Panel v2 Multi-Server WRITE / MUTATION (L1 & L2) Entrypoint.

Configure this script in your Agent runtime to ALWAYS prompt for user authorization.
Enforces each server's `policy` (strict | read-only | unrestricted; default: strict):
  - `read-only`    : Blocks all L1 and L2 mutations.
  - `strict`       : Requires `--approve` for L1 and `--approve-l2` for L2.
  - `unrestricted` : Executes L1 and L2 without extra approval flags.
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
        prog="onepanel_write.py",
        description="1Panel v2 Multi-Server L1/L2 mutation CLI (requires user authorization).",
    )
    client.add_common_flags(parser)
    sub = parser.add_subparsers(dest="command", required=True)

    p_pol = sub.add_parser("policy-check", help="Evaluate the permission tier (L0/L1/L2) for a request.")
    client.add_policy_check_arguments(p_pol)

    p_call = sub.add_parser("call", help="Execute a state-changing (L1/L2) 1Panel v2 API request.")
    client.add_call_arguments(p_call, include_approval_flags=True)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    handlers = {
        "policy-check": client.cmd_policy_check,
        "call": lambda a: client.execute_call(a, entrypoint="write"),
    }
    try:
        return handlers[args.command](args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
