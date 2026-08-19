# healthz 💚
![CI](https://github.com/realMNohgee/healthz/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**HTTP health check endpoint tester.** Zero dependencies, pure Python stdlib.

> Part of the **Hermtica Tools Suite** — reliable monitoring tools for agentic workflows.

## Why it exists

Every service needs health checks, and `healthz` makes it trivial from the terminal. Test any HTTP endpoint with configurable status expectations, body-content matching, retries with backoff, and JSON output for CI/CD pipelines. No dependencies — it runs anywhere Python 3.9+ runs.

## One tool, many domains

| Domain | What healthz does |
|---|---|
| **DevOps** | Health-check endpoints in CI/CD pipelines with exit codes for gating |
| **Security** | Verify expected response codes and body content before deployments |
| **Agentic AI** | LLM agents can probe endpoints and make decisions based on health status |

## Install

```bash
git clone git@github.com:realMNohgee/healthz.git
cd healthz
python3 healthz.py --help
```

## Quick start

```bash
# Basic health check
python3 healthz.py check https://example.com/health

# Expect any 2xx status
python3 healthz.py check https://api.example.com/health --expect 2xx

# Check for specific body text with retries
python3 healthz.py check https://example.com --expect-body "OK" --retry 5

# JSON output for scripts
python3 healthz.py check https://example.com/health --format json
```

## License

MIT — see [LICENSE](LICENSE).

---

🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
