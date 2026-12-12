# MCP tools

## Read

| Tool | Scope | Marked | Takes | Does |
| --- | --- | --- | --- | --- |
| `list_workspaces` | none | read-only | nothing | The connection's workspaces. |
| `get_tick` | read | read-only | `account`, `symbol` | [`GET .../symbols/{symbol}/tick`](/api/symbols) |

## Trade

| Tool | Scope | Marked | Takes | Does |
| --- | --- | --- | --- | --- |
| `close_by` | trade | destructive | `account`, `position`, `idempotency_key`, `position_by` | [`POST .../positions/{position}/close-by`](/api/close-by) |

## Manage

| Tool | Scope | Marked | Takes | Does |
| --- | --- | --- | --- | --- |
| `create_copier` | manage | changes | `workspace` (slug), `name`, `master_account`, `followers` | Makes a copier. |
