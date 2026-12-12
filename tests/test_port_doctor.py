import subprocess

import pytest

from cli_port_doctor import (
    ListeningPort,
    build_kill_command,
    find_port,
    parse_lsof,
    parse_ss,
    stop_port,
)
from cli_port_doctor.cli import build_parser

LSOF = (
    "COMMAND PID USER FD TYPE DEVICE SIZE/OFF NODE NAME\n"
    "node 1234 mo 20u IPv4 0x1 0t0 TCP *:3000 (LISTEN)\n"
    "python3.12 987 mo 9u IPv6 0x2 0t0 TCP [::1]:8080 (LISTEN)\n"
)
SS = (
    "State Recv-Q Send-Q Local Address:Port Peer Address:Port Process\n"
    'LISTEN 0 4096 0.0.0.0:5173 0.0.0.0:* users:(("node",pid=4242,fd=10))\n'
)


def test_parse_lsof_and_ss():
    assert [(p.port, p.pid) for p in parse_lsof(LSOF)] == [(3000, 1234), (8080, 987)]
    assert [(p.port, p.pid) for p in parse_ss(SS)] == [(5173, 4242)]


def test_find_and_kill_command():
    ports = [ListeningPort(3000, 1234, "node")]
    assert find_port(ports, 3000)[0].pid == 1234
    assert build_kill_command(1234, "TERM") == ["kill", "-TERM", "1234"]
    with pytest.raises(ValueError):
        build_kill_command(1)


def test_stop_port_fake(monkeypatch):
    commands = []

    def fake_runner(cmd, **kw):
        commands.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    def listing(runner=None):
        return [ListeningPort(3000, 1234, "node")]

    result = stop_port(3000, runner=fake_runner, list_fn=listing)
    assert result == [["kill", "-TERM", "1234"]]
    assert commands == result


def test_cli_parser():
    args = build_parser().parse_args(["list", "--port", "8080"])
    assert args.port == 8080
