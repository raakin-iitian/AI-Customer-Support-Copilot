#!/usr/bin/env python3
"""Monitor one explicitly supplied host and selected TCP ports."""

import argparse
import csv
import platform
import shutil
import socket
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


def resolve_host(host: str) -> str | None:
    """Resolve a hostname to an IPv4 address."""
    try:
        return socket.gethostbyname(host)
    except socket.gaierror:
        return None


def ping_host(host: str, count: int = 3, timeout_seconds: int = 2) -> tuple[bool, float | None]:
    """Run the platform ping command without invoking a shell."""
    ping_command = shutil.which("ping")
    if ping_command is None:
        return False, None

    if platform.system().lower() == "windows":
        command = [ping_command, "-n", str(count), "-w", str(timeout_seconds * 1000), host]
    else:
        command = [ping_command, "-c", str(count), "-W", str(timeout_seconds), host]

    started = time.perf_counter()
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=count * timeout_seconds + 3,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError):
        return False, None

    elapsed_ms = (time.perf_counter() - started) * 1000
    return result.returncode == 0, round(elapsed_ms, 2) if result.returncode == 0 else None


def check_tcp_port(host: str, port: int, timeout_seconds: float = 2.0) -> tuple[bool, float | None]:
    """Try a TCP connection to one explicitly selected port."""
    started = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout_seconds):
            latency_ms = (time.perf_counter() - started) * 1000
            return True, round(latency_ms, 2)
    except (OSError, TimeoutError):
        return False, None


def append_csv(row: dict, filename: str = "network_log.csv") -> None:
    """Append one monitoring result to a CSV file."""
    path = Path(filename)
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(row.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def monitor(host: str, ports: list[int], count: int) -> None:
    ip_address = resolve_host(host)
    print("\n=== Python Network Monitor ===")
    print(f"Target: {host}")
    print(f"Resolved IPv4: {ip_address or 'DNS resolution failed'}")

    ping_ok, ping_latency = ping_host(host, count=count)
    print(f"Ping: {'REACHABLE' if ping_ok else 'NO REPLY'}")
    if ping_latency is not None:
        print(f"Ping command elapsed time: {ping_latency} ms")

    row = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hostname": host,
        "ipv4": ip_address or "",
        "ping_reachable": ping_ok,
        "ping_elapsed_ms": ping_latency if ping_latency is not None else "",
    }

    print("\nTCP port checks:")
    for port in ports:
        is_open, latency = check_tcp_port(host, port)
        status = "OPEN / ACCEPTING CONNECTIONS" if is_open else "CLOSED / FILTERED / UNREACHABLE"
        print(f"  Port {port}: {status}" + (f" ({latency} ms)" if latency is not None else ""))
        row[f"tcp_{port}_reachable"] = is_open
        row[f"tcp_{port}_latency_ms"] = latency if latency is not None else ""

    append_csv(row)
    print("\nSaved results to network_log.csv")
    print("Note: A failed ping or TCP check does not always mean the whole host is offline.")


def parse_args():
    parser = argparse.ArgumentParser(description="Check reachability and selected TCP ports for one host.")
    parser.add_argument("host", help="A hostname or IP address you are authorized to monitor")
    parser.add_argument("--ports", nargs="+", type=int, default=[80, 443], help="TCP ports to check (default: 80 443)")
    parser.add_argument("--count", type=int, default=3, help="Number of ping attempts (default: 3)")
    args = parser.parse_args()

    if not 1 <= args.count <= 10:
        parser.error("--count must be between 1 and 10")
    if any(not 1 <= port <= 65535 for port in args.ports):
        parser.error("Each port must be between 1 and 65535")
    return args


if __name__ == "__main__":
    arguments = parse_args()
    monitor(arguments.host, arguments.ports, arguments.count)
