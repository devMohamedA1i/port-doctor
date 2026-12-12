"""CLI for cli-port-doctor."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import find_port, list_ports, stop_port


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-port-doctor",
        description="List listening ports and clean up stuck dev servers.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    lst = sub.add_parser("list", help="list listening ports")
    lst.add_argument("--port", type=int)
    lst.add_argument("--json", action="store_true")
    kill = sub.add_parser("kill", help="signal processes listening on a port")
    kill.add_argument("port", type=int)
    kill.add_argument("--signal", choices=["TERM", "INT", "QUIT", "KILL"], default="TERM")
    kill.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "list":
            ports = list_ports()
            if args.port:
                ports = find_port(ports, args.port)
            if args.json:
                print(json.dumps([p.to_dict() for p in ports], indent=2))
            else:
                for item in ports:
                    print(f"{item.port} pid={item.pid} {item.command}")
            return 0
        commands = stop_port(args.port, signal=args.signal)
        if args.json:
            print(json.dumps({"commands": commands}, indent=2))
        else:
            print(f"signalled port {args.port}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
