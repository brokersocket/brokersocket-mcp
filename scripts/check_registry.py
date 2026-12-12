"""Check server.json against the versions of it already published in the MCP Registry.

A published version can't be changed, so server.json must either be a published version exactly as it
was published, or a new version higher than every published one.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = "https://registry.modelcontextprotocol.io/v0.1/servers"
USER_AGENT = "brokersocket-mcp-registry-check"


def fetch_published(name: str) -> list[dict]:
    """Every published version of the server, following the registry's pages."""
    published = []
    cursor = None
    while True:
        query = {"search": name}
        if cursor:
            query["cursor"] = cursor
        request = urllib.request.Request(
            f"{REGISTRY}?{urllib.parse.urlencode(query)}", headers={"User-Agent": USER_AGENT}
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            page = json.load(response)
        published += [entry["server"] for entry in page.get("servers", [])]
        cursor = page.get("metadata", {}).get("nextCursor")
        if not cursor:
            return [server for server in published if server.get("name") == name]


def version_key(version: str) -> tuple[int, int, int] | None:
    parts = version.split(".")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        return None
    return int(parts[0]), int(parts[1]), int(parts[2])


def problems(server: dict, published: list[dict]) -> list[str]:
    version = server.get("version", "")
    if version_key(version) is None:
        return [f"server.json: version {version!r} isn't MAJOR.MINOR.PATCH"]

    same = [entry for entry in published if entry.get("version") == version]
    if same:
        if same[0] != server:
            return [
                f"server.json: version {version} is already published with different content."
                " A published version can't change: raise the version."
            ]
        return []

    newer = [
        entry["version"]
        for entry in published
        if (key := version_key(entry.get("version", ""))) and key >= version_key(version)
    ]
    if newer:
        return [f"server.json: version {version} is lower than the published {', '.join(sorted(newer))}"]
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--server-json", default=str(ROOT / "server.json"))
    parser.add_argument(
        "--published", help="a saved registry answer to check against, instead of asking the registry"
    )
    args = parser.parse_args(argv)

    server = json.loads(Path(args.server_json).read_text(encoding="utf-8"))
    if args.published:
        answer = json.loads(Path(args.published).read_text(encoding="utf-8"))
        published = [entry["server"] for entry in answer["servers"] if entry["server"].get("name") == server["name"]]
    else:
        published = fetch_published(server["name"])

    found = problems(server, published)
    for problem in found:
        print(problem, file=sys.stderr)
    if not found:
        versions = ", ".join(entry["version"] for entry in published) or "none"
        print(f"server.json version {server['version']} is consistent with the published versions ({versions})")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
