# Fixture README

## Approve workspaces and scopes

| Scope | Lets the app, in that workspace | Who can allow it |
| --- | --- | --- |
| **Read** | Read accounts and prices. | Owners, admins and members |
| **Trade** | Place and close trades. | Owners and admins |
| **Manage** | Set up copiers. | Owners and admins |

## The tools

The server has **4 tools**: 2 trading tools, a copier tool and a workspace tool.

### Platforms

| Tool | Platforms | On the others |
| --- | --- | --- |
| `close_by` | MT5, MT4 | `not_supported_on_ctrader` |

### Read tools

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `list_workspaces` | none | read-only | The connection's workspaces. |
| `get_tick` | read | read-only | `GET .../symbols/{symbol}/tick` |

### Trade tools

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `close_by` | trade | destructive | `POST .../positions/{position}/close-by` |

### Manage tools

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `create_copier` | manage | changes | Makes a copier. |

## Support
