# cli-port-doctor

Lists active listening ports, PIDs, and commands with safe one-command cleanup for stuck development servers.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

A forgotten dev server holding port 3000 wastes time in `EADDRINUSE` loops. This tool shows who owns a port and signals only that process, refusing pid 1.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. List listeners:

```bash
cli-port-doctor list --port 5173
```

3. Stop the owner:

```bash
cli-port-doctor kill 5173 --signal TERM
```

## Architecture

Listing prefers `lsof` and falls back to `ss`. Parsers extract port, PID, and command. Cleanup builds `kill -SIGNAL PID` commands and refuses pid <= 1; every matching listener is signalled only when the `kill` subcommand is used.

## Usage

```python
from cli_port_doctor import parse_lsof

ports = parse_lsof(open("lsof.txt").read())
print([(p.port, p.pid) for p in ports])
```

CLI commands: `list [--port N] [--json]` and `kill PORT [--signal TERM|INT|QUIT|KILL] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
