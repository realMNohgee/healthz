#!/usr/bin/env python3
"""
healthz — HTTP health check endpoint tester.

Probe an HTTP endpoint and report whether it's healthy. Supports status-code
expectations, body-content matching, retries with backoff, and JSON/text output.
Zero dependencies, pure Python stdlib.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
import urllib.parse


USER_AGENT = "healthz/1.0 (https://github.com/realMNohgee/healthz)"
DEFAULT_TIMEOUT = 10
DEFAULT_RETRY = 3
DEFAULT_INTERVAL = 1


def _make_request(url: str, method: str, timeout: int) -> tuple[int, str, dict]:
    """Make an HTTP request. Returns (status_code, body, headers)."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, body, dict(resp.headers)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace") if e.fp else ""
        return e.code, body, dict(e.headers)
    except (urllib.error.URLError, OSError, ConnectionError) as e:
        return 0, str(e) if str(e) else type(e).__name__, {}


def _check_status(status: int, expect: str) -> bool:
    """Check if status matches expectation (e.g. '200', '2xx', '301-302')."""
    pattern = expect.strip()
    if re.match(r"^\d{3}$", pattern):
        return status == int(pattern)
    if re.match(r"^\dxx$", pattern, re.IGNORECASE):
        first = int(pattern[0])
        return (status // 100) == first
    if re.match(r"^\d{3}-\d{3}$", pattern):
        lo, hi = int(pattern[:3]), int(pattern[4:])
        return lo <= status <= hi
    return False


def cmd_check(args: argparse.Namespace) -> int:
    url = args.url
    method = getattr(args, "method", "GET")
    timeout = getattr(args, "timeout", DEFAULT_TIMEOUT)
    expect_status = getattr(args, "expect", "200")
    expect_body = getattr(args, "expect_body", None)
    retries = getattr(args, "retry", DEFAULT_RETRY)
    interval = getattr(args, "interval", DEFAULT_INTERVAL)
    fmt = args.format

    last_status = 0
    last_body = ""
    last_headers = {}
    total_time = 0.0
    attempts = 0
    all_attempts = []

    for attempt in range(1, retries + 1):
        t0 = time.monotonic()
        status, body, headers = _make_request(url, method, timeout)
        elapsed = time.monotonic() - t0
        total_time += elapsed
        attempts = attempt
        last_status = status
        last_body = body
        last_headers = headers

        status_ok = _check_status(status, expect_status)
        body_ok = True
        if expect_body is not None:
            body_ok = expect_body in body

        healthy = status_ok and body_ok

        attempt_info = {
            "attempt": attempt,
            "status": status,
            "elapsed_ms": round(elapsed * 1000, 2),
            "status_ok": status_ok,
            "body_ok": body_ok,
            "healthy": healthy,
        }
        all_attempts.append(attempt_info)

        if healthy:
            break

        if attempt < retries:
            time.sleep(interval)

    healthy = all_attempts[-1]["healthy"]

    if fmt == "json":
        result = {
            "url": url,
            "method": method,
            "healthy": healthy,
            "attempts": attempts,
            "total_time_ms": round(total_time * 1000, 2),
            "expect_status": expect_status,
            "last_status": last_status,
            "last_body_length": len(last_body),
            "attempts_detail": all_attempts,
        }
        print(json.dumps(result, indent=2))
    else:
        icon = "✓" if healthy else "✗"
        print(f"{icon} {method} {url}")
        print(f"  Status:     {last_status} (expected {expect_status})")
        print(f"  Attempts:   {attempts}/{retries}")
        print(f"  Total time: {round(total_time * 1000)}ms")
        if expect_body is not None:
            found = expect_body in last_body
            print(f"  Body match: {'found' if found else 'NOT FOUND'}")

    return 0 if healthy else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="healthz",
        description="HTTP health check endpoint tester. Zero dependencies.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n  healthz check https://example.com/health\n  healthz check https://api.example.com/health --expect 2xx\n  healthz check https://example.com --expect-body \"OK\" --retry 5 --format json",
    )

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["json", "text"], default="text",
                        help="Output format (default: text)")

    sub = p.add_subparsers(dest="cmd", required=True)

    s_check = sub.add_parser("check", parents=[common], help="Check an HTTP endpoint")
    s_check.add_argument("url", help="URL to check")
    s_check.add_argument("--method", "-X", default="GET", choices=["GET", "HEAD"],
                         help="HTTP method (default: GET)")
    s_check.add_argument("--timeout", "-t", type=int, default=DEFAULT_TIMEOUT, metavar="S",
                         help=f"Request timeout in seconds (default: {DEFAULT_TIMEOUT})")
    s_check.add_argument("--expect", "-e", default="200", metavar="STATUS",
                         help="Expected status (e.g. 200, 2xx, 200-399, default: 200)")
    s_check.add_argument("--expect-body", "-b", metavar="TEXT",
                         help="Text that must appear in response body")
    s_check.add_argument("--retry", "-r", type=int, default=DEFAULT_RETRY, metavar="N",
                         help=f"Max retry attempts (default: {DEFAULT_RETRY})")
    s_check.add_argument("--interval", "-i", type=float, default=DEFAULT_INTERVAL, metavar="S",
                         help=f"Seconds between retries (default: {DEFAULT_INTERVAL})")
    s_check.set_defaults(func=cmd_check)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
