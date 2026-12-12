# MCP tools

## Read

| Tool | Scope | Marked | Takes | Does |
| --- | --- | --- | --- | --- |
| `list_workspaces` | none | read-only | nothing | The connection's workspaces. |
| `get_tick` | read | read-only | `account`, `symbol` | [`GET .../symbols/{symbol}/tick`](/api/symbols) |
| `get_copier` | read | read-only | `copier` | One copier. |

## Trade

| Tool | Scope | Marked | Takes | Does |
| --- | --- | --- | --- | --- |
| `close_by` | trade | changes | `account`, `position`, `idempotency_key`, `position_by` | [`POST .../positions/{position}/close-by`](/api/close-by) |
