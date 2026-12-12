"""Check the README's tools, scopes and platforms against Brokersocket's published documentation.

The README lists every tool of the server with the scope it needs and how it's marked, the scopes'
table, and the tools that don't work on every platform. The documentation site publishes the same
from the server's own source, so this compares them:

- the tool tables with the MCP tools page (every tool, its scope and its mark),
- the scopes' table with the MCP server page,
- the trading tools' platforms with each REST operation's `x-platforms` in the OpenAPI document.

Each source is a URL or a file path, so the check can run against saved copies.
"""

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = "https://docs.brokersocket.com"
USER_AGENT = "brokersocket-mcp-readme-check"

SCOPES = {"none", "read", "trade", "manage"}
MARKS = {"read-only", "changes", "destructive"}
# The scopes a tool may need, by the README heading it's listed under.
SECTION_SCOPES = {"Read tools": {"read", "none"}, "Trade tools": {"trade"}, "Manage tools": {"manage"}}
# The platform names the README uses, by their id in the OpenAPI document's `x-platforms`.
PLATFORMS = {"mt5": "MT5", "mt4": "MT4", "ctrader": "cTrader"}
ACCOUNT_PATH = "/v1/accounts/{account}"

TOOL_ROW = re.compile(r"^\| `([a-z0-9_]+)` \| ([a-z-]+) \| ([a-z-]+) \| (.*) \|$", re.MULTILINE)
REST_CALL = re.compile(r"^`(GET|POST|PUT|PATCH|DELETE) (/v1/accounts/\{account\}|\.\.\.)([^`]*)`")
PLATFORM_ROW = re.compile(r"^\| `([a-z0-9_]+)` \| ([^|]+) \| [^|]* \|$", re.MULTILINE)
SCOPE_TABLE_HEADER = "| Scope | Lets the app, in that workspace | Who can allow it |"


def read_source(source: str) -> str:
    if source.startswith("https://"):
        request = urllib.request.Request(source, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    return Path(source).read_text(encoding="utf-8")


def section(markdown: str, heading: str) -> str:
    """The text under a heading (`## The tools`), up to the next heading of the same or a higher level."""
    level = heading.split(" ", 1)[0]
    start = markdown.find(f"\n{heading}\n")
    if start < 0:
        return ""
    body = markdown[start + len(heading) + 2 :]
    end = re.search(rf"^#{{1,{len(level)}}} ", body, re.MULTILINE)
    return body[: end.start()] if end else body


def tool_rows(markdown: str, where: str) -> tuple[dict[str, tuple[str, str, str]], list[str]]:
    """Every tool table row, by tool name: (scope, mark, what it does)."""
    tools: dict[str, tuple[str, str, str]] = {}
    problems = []
    for name, scope, mark, does in TOOL_ROW.findall(markdown):
        if name in tools:
            problems.append(f"{where}: {name} is listed twice")
        tools[name] = (scope, mark, does)
    return tools, problems


def scope_table(markdown: str) -> list[str]:
    """The rows of the scopes' table, each with its whitespace collapsed."""
    start = markdown.find(SCOPE_TABLE_HEADER)
    if start < 0:
        return []
    rows = []
    for line in markdown[start:].splitlines()[2:]:
        if not line.startswith("|"):
            break
        rows.append(" ".join(line.split()))
    return rows


def account_operations(openapi: dict) -> dict[tuple[str, str], list[str]]:
    """The REST API's account operations, by (method, path): their `x-platforms`."""
    operations = {}
    for path, methods in openapi.get("paths", {}).items():
        if not path.startswith(ACCOUNT_PATH):
            continue
        for method, operation in methods.items():
            if isinstance(operation, dict) and "operationId" in operation:
                operations[(method.upper(), path)] = operation.get("x-platforms") or []
    return operations


def check_readme_tools(readme: str) -> tuple[dict[str, tuple[str, str, str]], list[str]]:
    """The README's own consistency: known scopes and marks, each tool under its scope's heading, and
    the stated counts."""
    tools_text = section(readme, "## The tools")
    tools, problems = tool_rows(tools_text, "README.md")
    if not tools:
        return tools, ["README.md: no tool tables under '## The tools'"]

    for name, (scope, mark, _) in tools.items():
        if scope not in SCOPES:
            problems.append(f"README.md: {name} has unknown scope {scope!r}")
        if mark not in MARKS:
            problems.append(f"README.md: {name} has unknown mark {mark!r}")

    for heading, scopes in SECTION_SCOPES.items():
        listed, _ = tool_rows(section(tools_text, f"### {heading}"), "README.md")
        if not listed:
            problems.append(f"README.md: no tools under '### {heading}'")
        for name, (scope, _, _) in listed.items():
            if scope not in scopes:
                problems.append(f"README.md: {name} needs {scope} but is listed under '{heading}'")

    stated = re.search(r"\*\*(\d+) tools\*\*", tools_text)
    if not stated:
        problems.append("README.md: '## The tools' doesn't state how many tools there are (**N tools**)")
    elif int(stated.group(1)) != len(tools):
        problems.append(f"README.md: says {stated.group(1)} tools but lists {len(tools)}")

    trading = [name for name, (_, _, does) in tools.items() if REST_CALL.match(does)]
    stated_trading = re.search(r"(\d+) trading tools", tools_text)
    if stated_trading and int(stated_trading.group(1)) != len(trading):
        problems.append(f"README.md: says {stated_trading.group(1)} trading tools but lists {len(trading)}")
    return tools, problems


def check_against_docs(tools: dict[str, tuple[str, str, str]], tools_doc: str) -> list[str]:
    documented, problems = tool_rows(tools_doc, "MCP tools page")
    if not documented:
        return ["MCP tools page: no tool tables found"]

    for name in sorted(documented.keys() - tools.keys()):
        problems.append(f"README.md: {name} is on the MCP tools page but not in the README")
    for name in sorted(tools.keys() - documented.keys()):
        problems.append(f"README.md: {name} is in the README but not on the MCP tools page")
    for name in sorted(tools.keys() & documented.keys()):
        scope, mark, _ = tools[name]
        doc_scope, doc_mark, _ = documented[name]
        if scope != doc_scope:
            problems.append(f"README.md: {name} needs {scope}, the MCP tools page says {doc_scope}")
        if mark != doc_mark:
            problems.append(f"README.md: {name} is marked {mark}, the MCP tools page says {doc_mark}")
    return problems


def check_scopes(readme: str, server_doc: str) -> list[str]:
    ours, theirs = scope_table(readme), scope_table(server_doc)
    if not theirs:
        return ["MCP server page: no scopes' table found"]
    if not ours:
        return ["README.md: no scopes' table found"]
    problems = []
    for row in ours:
        if row not in theirs:
            problems.append(f"README.md: scope row differs from the MCP server page: {row}")
    for row in theirs:
        if row not in ours:
            problems.append(f"README.md: scope row missing, the MCP server page has: {row}")
    return problems


def check_platforms(readme: str, tools: dict[str, tuple[str, str, str]], openapi: dict) -> list[str]:
    """Each trading tool names its REST call; the platforms that call lists must match the README's."""
    operations = account_operations(openapi)
    if not operations:
        return ["OpenAPI: no account operations found"]
    problems = []

    unknown = {platform for listed in operations.values() for platform in listed} - PLATFORMS.keys()
    if unknown:
        problems.append(f"OpenAPI: lists platforms the README doesn't cover: {', '.join(sorted(unknown))}")

    listed = {
        name: {platform.strip() for platform in platforms.split(",")}
        for name, platforms in PLATFORM_ROW.findall(section(readme, "### Platforms"))
    }

    called = {}
    for name, (_, _, does) in tools.items():
        call = REST_CALL.match(does)
        if not call:
            continue
        method, prefix, rest = call.groups()
        path = ACCOUNT_PATH + rest if prefix == "..." else prefix + rest
        if (method, path) not in operations:
            problems.append(f"README.md: {name} calls {method} {path}, which the OpenAPI document doesn't have")
            continue
        if (method, path) in called:
            problems.append(f"README.md: {name} and {called[method, path]} both call {method} {path}")
        called[method, path] = name

        platforms = {PLATFORMS.get(platform, platform) for platform in operations[method, path]}
        if platforms == set(PLATFORMS.values()):
            if name in listed:
                problems.append(f"README.md: {name} is listed under Platforms, but works on every platform")
        elif listed.get(name) != platforms:
            problems.append(
                f"README.md: {name} works on {', '.join(sorted(platforms))} only;"
                f" list it under Platforms with those"
            )

    for (method, path) in sorted(operations.keys() - called.keys()):
        problems.append(f"README.md: no trading tool calls {method} {path}")
    for name in sorted(listed.keys() - set(called.values())):
        problems.append(f"README.md: {name} is listed under Platforms but isn't a trading tool")
    return problems


def problems(readme: str, tools_doc: str, server_doc: str, openapi: dict) -> list[str]:
    tools, found = check_readme_tools(readme)
    if tools:
        found += check_against_docs(tools, tools_doc)
        found += check_platforms(readme, tools, openapi)
    found += check_scopes(readme, server_doc)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--readme", default=str(ROOT / "README.md"))
    parser.add_argument("--tools-doc", default=f"{DOCS}/md/mcp-tools.md")
    parser.add_argument("--server-doc", default=f"{DOCS}/md/mcp.md")
    parser.add_argument("--openapi", default=f"{DOCS}/openapi.json")
    args = parser.parse_args(argv)

    found = problems(
        read_source(args.readme),
        read_source(args.tools_doc),
        read_source(args.server_doc),
        json.loads(read_source(args.openapi)),
    )
    for problem in found:
        print(problem, file=sys.stderr)
    if not found:
        tools, _ = check_readme_tools(read_source(args.readme))
        print(f"{len(tools)} tools, their scopes and platforms match the published documentation")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
