"""Tests for the drift checks, against the saved documents in fixtures/. Run them with:

    python -m unittest discover -s scripts
"""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import check_registry
import check_tools

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def fixture(name: str) -> str:
    return str(FIXTURES / name)


def run(main, *argv: str) -> tuple[int, str]:
    """Runs a check's main with these arguments: its exit code and what it printed to stderr."""
    errors = io.StringIO()
    with contextlib.redirect_stderr(errors), contextlib.redirect_stdout(io.StringIO()):
        code = main(list(argv))
    return code, errors.getvalue()


def tools_args(**sources: str) -> list[str]:
    files = {
        "readme": "readme.md",
        "tools-doc": "mcp-tools.md",
        "server-doc": "mcp.md",
        "openapi": "openapi.json",
    }
    files.update(sources)
    return [part for key, name in files.items() for part in (f"--{key}", fixture(name))]


class ToolsCheck(unittest.TestCase):
    def test_matching_documents_pass(self):
        self.assertEqual(run(check_tools.main, *tools_args()), (0, ""))

    def test_tools_page_drift_fails(self):
        code, errors = run(check_tools.main, *tools_args(**{"tools-doc": "mcp-tools-drifted.md"}))

        self.assertEqual(code, 1)
        self.assertIn("get_copier is on the MCP tools page but not in the README", errors)
        self.assertIn("create_copier is in the README but not on the MCP tools page", errors)
        self.assertIn("close_by is marked destructive, the MCP tools page says changes", errors)

    def test_new_tool_with_digits_in_its_name_fails(self):
        tools_doc = Path(fixture("mcp-tools.md")).read_text(encoding="utf-8")
        tools_doc = tools_doc.replace(
            "| `get_tick` |",
            "| `get_mt5_status` | read | read-only | `account` | The terminal's status. |\n| `get_tick` |",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mcp-tools.md"
            path.write_text(tools_doc, encoding="utf-8")
            code, errors = run(check_tools.main, *tools_args(), "--tools-doc", str(path))

        self.assertEqual(code, 1)
        self.assertIn("get_mt5_status is on the MCP tools page but not in the README", errors)

    def test_scope_table_drift_fails(self):
        code, errors = run(check_tools.main, *tools_args(**{"server-doc": "mcp-drifted.md"}))

        self.assertEqual(code, 1)
        self.assertIn("scope row missing, the MCP server page has: | **Manage** | Set up copiers and webhooks.", errors)

    def test_platform_drift_fails(self):
        code, errors = run(check_tools.main, *tools_args(openapi="openapi-drifted.json"))

        self.assertEqual(code, 1)
        self.assertIn("close_by is listed under Platforms, but works on every platform", errors)
        self.assertIn("get_tick works on MT5 only; list it under Platforms with those", errors)
        self.assertIn("no trading tool calls GET /v1/accounts/{account}/symbols/{symbol}/book", errors)

    def test_readme_out_of_step_with_itself_fails(self):
        readme = Path(fixture("readme.md")).read_text(encoding="utf-8")
        readme = readme.replace("**4 tools**", "**5 tools**").replace(
            "| `create_copier` | manage |", "| `create_copier` | trade |"
        )

        _, found = check_tools.check_readme_tools(readme)

        self.assertIn("README.md: says 5 tools but lists 4", found)
        self.assertIn("README.md: create_copier needs trade but is listed under 'Manage tools'", found)


class RegistryCheck(unittest.TestCase):
    def check(self, **changes) -> tuple[int, str]:
        server = {
            "name": "com.example/mcp",
            "description": "Second release.",
            "version": "1.0.1",
            "remotes": [{"type": "streamable-http", "url": "https://mcp.example.com/mcp"}],
        }
        server.update(changes)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "server.json"
            path.write_text(json.dumps(server), encoding="utf-8")
            return run(check_registry.main, "--server-json", str(path), "--published", fixture("registry.json"))

    def test_published_version_unchanged_passes(self):
        self.assertEqual(self.check(), (0, ""))

    def test_new_higher_version_passes(self):
        self.assertEqual(self.check(version="1.1.0", description="Third release."), (0, ""))

    def test_published_version_changed_fails(self):
        code, errors = self.check(description="Changed without a new version.")

        self.assertEqual(code, 1)
        self.assertIn("version 1.0.1 is already published with different content", errors)

    def test_version_lower_than_published_fails(self):
        code, errors = self.check(version="0.9.0")

        self.assertEqual(code, 1)
        self.assertIn("version 0.9.0 is lower than the published 1.0.0, 1.0.1", errors)

    def test_other_servers_in_the_search_are_ignored(self):
        self.assertEqual(self.check(version="2.0.0"), (0, ""))


if __name__ == "__main__":
    unittest.main()
