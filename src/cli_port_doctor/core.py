"""List listening ports and safely stop stuck development servers."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass

LSOF_LINE = re.compile(r"^(?P<command>\S+)\s+(?P<pid>\d+)\s+\S+\s+\S+\s+\S+\s+.*:(?P<port>\d+)\s")
SS_LINE = re.compile(r":(?P<port>\d+)\s+.*users:\(\(\"[^\\\"]+\",pid=(?P<pid>\d+)")


@dataclass(frozen=True, slots=True)
class ListeningPort:
    port: int
    pid: int
    command: str
    address: str = ""

    def to_dict(self):
        return {
            "port": self.port,
            "pid": self.pid,
            "command": self.command,
            "address": self.address,
        }


def parse_lsof(output):
    ports = []
    for line in (output or "").splitlines()[1:]:
        match = LSOF_LINE.match(line.strip())
        if match:
            ports.append(
                ListeningPort(
                    int(match.group("port")), int(match.group("pid")), match.group("command")
                )
            )
    return sorted(ports, key=lambda p: (p.port, p.pid))


def parse_ss(output):
    ports = []
    for line in (output or "").splitlines()[1:]:
        match = SS_LINE.search(line)
        if match:
            ports.append(ListeningPort(int(match.group("port")), int(match.group("pid")), ""))
    return sorted(ports, key=lambda p: (p.port, p.pid))


def list_ports(runner=subprocess.run):
    result = runner(
        ["lsof", "-iTCP", "-sTCP:LISTEN", "-Pn"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0 and result.stdout:
        return parse_lsof(result.stdout)
    result = runner(["ss", "-ltnp"], capture_output=True, text=True, check=False)
    if result.returncode == 0:
        return parse_ss(result.stdout)
    return []


def find_port(ports, port):
    return [p for p in ports if p.port == int(port)]


def build_kill_command(pid, signal="TERM"):
    if int(pid) <= 1:
        raise ValueError("refusing to signal pid <= 1")
    if signal not in {"TERM", "INT", "QUIT", "KILL"}:
        raise ValueError("signal must be TERM, INT, QUIT, or KILL")
    return ["kill", f"-{signal}", str(int(pid))]


def stop_port(port, signal="TERM", runner=subprocess.run, list_fn=list_ports):
    matches = find_port(list_fn_authorized(runner, list_fn), port)
    if not matches:
        raise ValueError(f"no process is listening on port {port}")
    commands = []
    for match in matches:
        command = build_kill_command(match.pid, signal)
        result = runner(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise RuntimeError(result.stderr or f"failed to stop pid {match.pid}")
        commands.append(command)
    return commands


def list_fn_authorized(runner, list_fn):
    return list_fn(runner=runner)
