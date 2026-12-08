# Brokersocket MCP server

Connect AI apps to MetaTrader 4 and MetaTrader 5 accounts hosted by Brokersocket. Read and trade your
accounts, and set up TradingView alert hooks on MT5 accounts, from Claude, ChatGPT, Claude Code, Cursor or
any other app that speaks the Model Context Protocol (MCP).

```text
https://mcp.brokersocket.com/mcp
```

The server is hosted by Brokersocket: there is nothing to install or run. It's a remote server (Streamable
HTTP), so it works from apps on the web as well as desktop and command line apps, and your computer can be
off. The server answers on that URL and on `https://mcp.brokersocket.com/` alike. This repository holds its
entry for the [MCP Registry](https://registry.modelcontextprotocol.io) ([`server.json`](server.json)) and the
setup steps below.

Full documentation: [MCP server](https://docs.brokersocket.com/mcp),
[MCP tools](https://docs.brokersocket.com/mcp-tools) and
[MCP retries and errors](https://docs.brokersocket.com/mcp-errors).

## How it works

- **Sign in with OAuth, no API key.** You add the URL to your app, sign in to Brokersocket in your browser,
  and tick what the app may do in each workspace. Nothing to paste.
- **One tool, one call.** The trading tools are the [REST API](https://docs.brokersocket.com/api/place-an-order),
  one tool per call; the account and hook tools do what the dashboard does. A trading tool sends exactly one
  REST request with your arguments as they are: nothing is adjusted, split, retried or confirmed on the way,
  and Brokersocket sets no risk limits of its own.
- **The answer is the REST answer**: its status, its `Retry-After` and its body. The account and hook tools
  answer with the dashboard's status and body in the same shape. A `2xx` never means filled: the body's
  `state` says what happened.
- **Trades are safe to retry with the same `idempotency_key`**, by the same rules as the REST API's
  `Idempotency-Key`. Choose a new key for each trade you mean to make. Sent again with the same key, a
  trade returns the first request instead of trading twice. A `202` (`pending` or `unknown`) is never
  sent again: follow it with `get_request`. A new key means a new trade. `close_all_positions` answers
  each close it sent (`closed`) and the positions nothing was sent for (`failed`): read both, and `flat`.
  Which answers take the same key, which need a new one and which mean stop:
  [MCP retries and errors](https://docs.brokersocket.com/mcp-errors#retrying-a-trade).

> [!WARNING]
> Brokersocket doesn't ask you to confirm a trade. Tools that change things are marked so, and your app
> decides whether to ask you first. Accounts may be live: check your app's permission settings before
> you let it trade.

## Connect an app

You need a Brokersocket account with a confirmed email address, in at least one workspace. Then add the
server in your app. The dashboard's sign-in page opens in your browser; if you're new, sign up from
there, and you can approve once your email address is confirmed.

### Claude

On the web or in Claude Desktop:

1. Open **Customize**, then **Connectors**. Click **+ Add**, then **Add custom connector**.
2. Name it **Brokersocket**, paste `https://mcp.brokersocket.com/mcp` and click **Continue**.
3. Under **Authentication**, choose **Sign in now**. Under **OAuth client**, choose **Register
   automatically**: Claude's default, its published identity, isn't accepted yet. Leave request headers
   empty and click **Add**.
4. Sign in to Brokersocket and [approve](#approve-workspaces-and-scopes). In a chat, turn Brokersocket on
   under **+**, **Connectors**.

On Team and Enterprise plans, an owner adds the connector in organization settings, and you click
**Connect**. Claude's own guide:
[custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

### ChatGPT

On the web:

1. Open **Plugins**. Click **+**, then **Add custom MCP server**.
2. Name it **Brokersocket**. Under **Connection**, paste `https://mcp.brokersocket.com/mcp`.
3. Set authentication to **OAuth**, read the warning, click **I understand and want to continue** and
   **Create as a plugin**, then install it.
4. Sign in to Brokersocket and [approve](#approve-workspaces-and-scopes). In a new chat, type **@** and
   pick Brokersocket.

Your plan and workspace settings decide whether you can add one. On Business, an owner or admin creates
it. OpenAI's guide: [add a custom MCP server](https://developers.openai.com/api/docs/guides/custom-mcp-server).

### Claude Code

Add the server, for all your projects:

```sh
claude mcp add --transport http --scope user brokersocket https://mcp.brokersocket.com/mcp
```

Then run `/mcp` in Claude Code, pick **brokersocket** and sign in to Brokersocket in your browser. Leave out
`--scope user` to add it to the current project only.

To share it with a project's team, use `--scope project`, which writes this to `.mcp.json` in the
project's root. Each person signs in with their own Brokersocket account.

```json
{
  "mcpServers": {
    "brokersocket": {
      "type": "http",
      "url": "https://mcp.brokersocket.com/mcp"
    }
  }
}
```

Claude Code's guide: [connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp).

### Cursor

Add the server to `~/.cursor/mcp.json` (every project) or `.cursor/mcp.json` in a project:

```json
{
  "mcpServers": {
    "brokersocket": {
      "url": "https://mcp.brokersocket.com/mcp"
    }
  }
}
```

If the file already has an `mcpServers` object, add the `brokersocket` entry to it. Cursor signs in with
OAuth by itself: sign in to Brokersocket in your browser and approve. Servers can be turned on and off
under **Customize** in Cursor's sidebar. Cursor's guide: [Model Context Protocol](https://cursor.com/docs/context/mcp).

### Any other app

1. Find where your app adds a **remote MCP server** or **custom connector**, usually in its settings
   under Connectors, Integrations or MCP.
2. Paste `https://mcp.brokersocket.com/mcp`. If it asks for a transport, pick **Streamable HTTP** (or
   HTTP). If it asks about sign-in, pick **OAuth** with automatic (dynamic) registration. Add no API key
   or headers.
3. Connect, sign in to Brokersocket and approve. Then ask it to call `list_accounts`.

## Approve workspaces and scopes

The approval page shows the app's name, marked **Unverified app** (any app can register itself), and the
host its answers go to. Check that host before you allow anything.

Below it is a grid: one row per workspace you're in, one column per scope the app asked for. Tick the
workspaces it may use and what it may do in each:

| Scope | Lets the app, in that workspace | Who can allow it |
| --- | --- | --- |
| **Read** | Read accounts, positions, orders, history, prices, bars, hooks and alerts. Build alert messages and give you dashboard links. | Owners, admins and members |
| **Trade** | Place, change and close trades on every account in the workspace, which may be live, including closing all positions at once. Engage and lift the kill switch. Resend a TradingView alert. | Owners and admins |
| **Manage** | Start, stop and restart accounts. Set up TradingView hooks, which trade when alerts arrive, and their symbol mappings. | Owners and admins |

- Ticking trade or manage ticks read in that row; unticking read clears the row.
- In a workspace where you're a member, trade and manage are greyed out.
- One connection covers up to 20 workspaces. Workspaces you make later aren't added: connect again to
  add one.
- Connecting again replaces the app's current connection: anything you untick loses access.

Then choose **Allow**. A call the connection can't make is refused with the workspace and scope it needs:
connect again from the app and tick that box.

Every tool, the scope it needs and what it calls: [MCP tools](https://docs.brokersocket.com/mcp-tools).

## The tools

Every tool answers the same shape, as structured content and as the same JSON in text:
`{ "status": 202, "retry_after": null, "body": { "request": "req_...", "state": "pending" } }`.
`status` is the REST (or dashboard) status, `retry_after` is the REST answer's `Retry-After` in seconds or
`null`, and `body` is the answer body as it is. A `4xx` or `5xx` status is a tool error. Each tool is
marked **read-only** (changes nothing), **changes** (changes setup without trading) or **destructive**
(can close, cancel, stop or send live trades).

### Read

Needs `read` in the workspace of the account or hook, unless it says otherwise.

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `list_workspaces` | none | read-only | The connection's workspaces: slug, name, your role and the scopes it has there now. |
| `list_accounts` | read | read-only | MT5 and MT4 accounts across the workspaces the connection can read, or one: id, workspace, login, server, `platform` (`mt5` or `mt4`), status and host region and location. |
| `get_account_status` | read | read-only | One account's record, and what its engine reports now (`live`: `null` when the host can't be reached). |
| `get_account` | read | read-only | `GET /v1/accounts/{account}`: `platform` (`mt5` or `mt4`), balance, equity, margin. |
| `list_positions` | read | read-only | `GET .../positions` |
| `list_pending_orders` | read | read-only | `GET .../orders` |
| `list_history_deals` | read | read-only | `GET .../history/deals`, from and to in broker server seconds. |
| `list_history_orders` | read | read-only | `GET .../history/orders`, from and to in broker server seconds. |
| `list_symbols` | read | read-only | `GET .../symbols` |
| `get_symbol` | read | read-only | `GET .../symbols/{symbol}` |
| `get_tick` | read | read-only | `GET .../symbols/{symbol}/tick` |
| `get_bars` | read | read-only | `GET .../symbols/{symbol}/bars`: bars by `timeframe` (such as `H1`), with optional `count`, `from` and `to`. |
| `get_request` | read | read-only | `GET .../requests/{request}`: a trade request and how it ended. |
| `get_kill_switch` | read | read-only | `GET .../kill-switch` |
| `list_hooks` | read | read-only | TradingView hooks across the workspaces the connection can read, or one: status, applied, revision and targets. The URL is masked. |
| `get_hook` | read | read-only | One hook, URL masked. |
| `list_hook_alerts` | read | read-only | A hook's alert log, newest first, a page at a time: pass the answer's `next` as `before` for the next page. |
| `get_hook_alert` | read | read-only | One alert, its outcome on each target account and each engine's trace. |
| `list_symbol_maps` | read | read-only | The account's TradingView symbol mappings. |
| `list_broker_symbols` | read | read-only | The broker's symbols on the account; with `names` (comma-separated), their specifications and default pip sizes. |
| `list_owned` | read | read-only | What the account's hooks own on it: positions, orders, lanes and managed stops. |
| `connect_account_link` | read | read-only | A dashboard link that opens the connect dialog for the workspace, prefilled. Accounts are connected there: the MetaTrader password never goes through the app. |
| `build_alert_message` | none | read-only | The JSON message for a TradingView alert, as the dashboard's builder writes it, with problems and warnings. |

### Trade

Needs `trade` in the account's workspace, or for `resend_alert` the hook's. A trade tool takes the REST
call's path values and body fields as arguments, named as on its REST page, plus `account`. `place_order`,
`modify_order`, `cancel_order`, `set_position_levels`, `close_position`, `close_by`, `close_all_positions`
and `resend_alert` also take a required `idempotency_key`: your own key for the request.

The trading tools work on MT5 and MT4 accounts, except `check_order`. On MT4, a trade's result also carries
`mt4_error`, `mt4_error_text` and `remainder_ticket` (the new ticket a partial close leaves), and
`type_filling` is ignored. Stop-limit orders are MT5 only.

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `check_order` | trade | read-only | MT5 only for now: MT4 accounts answer `422 not_supported_on_mt4`. `POST .../orders/check`: MT5's dry run. Sends nothing to the trade server, so it's safe to repeat. |
| `place_order` | trade | destructive | `POST .../orders` |
| `modify_order` | trade | destructive | `PATCH .../orders/{order}` |
| `cancel_order` | trade | destructive | `DELETE .../orders/{order}` |
| `set_position_levels` | trade | destructive | `PATCH .../positions/{position}`: stop loss and take profit. |
| `close_position` | trade | destructive | `POST .../positions/{position}/close` |
| `close_by` | trade | destructive | `POST .../positions/{position}/close-by` |
| `close_all_positions` | trade | destructive | `POST .../positions/close-all`: closes every matching position. Answers `closed`, `failed`, `remaining`, `flat` and `message`. |
| `engage_kill_switch` | trade | destructive | `POST .../kill-switch`, safe to repeat. A `503 account_not_connected` still means engaged. |
| `lift_kill_switch` | trade | destructive | `DELETE .../kill-switch`, safe to repeat. |
| `resend_alert` | trade | destructive | Sends an earlier alert again, as a new one, to these target accounts: live trades. Needs an `idempotency_key`. |

### Manage

Needs `manage` in the account's or hook's workspace (`create_hook`: the workspace it names).

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `start_account` | manage | changes | Starts the account's terminal. |
| `stop_account` | manage | destructive | Stops the terminal: Brokersocket sends nothing to the account until it is started. Positions, pending orders and their stops stay at the broker as they are; to close them, use the kill switch first. |
| `restart_account` | manage | changes | Restarts the terminal. |
| `create_hook` | manage | changes | MT5 only for now. Makes a TradingView hook in the workspace. Every target must be an MT5 account of that workspace: hooks don't trade MT4 yet. Answers the hook and, once applied, its `url`. |
| `update_hook` | manage | changes | The hook's own settings: name, age limit, TradingView addresses only, quota and email digests. |
| `pause_hook` | manage | changes | Alerts are recorded, not acted on. `status` is `pausing` until the hook and every engine have it, then `paused`. |
| `resume_hook` | manage | changes | New alerts trade again. |
| `delete_hook` | manage | destructive | Deletes the hook. Owned positions and managed stops stay until they close (`list_owned`). |
| `rotate_hook_url` | manage | destructive | A new secret: the old URL stops once the hook has it. Answers the new `url` once applied. |
| `get_new_hook_url` | manage | read-only | The hook's URL, only if this connection made its current secret in the last 15 minutes. `superseded`: don't rotate again. `expired`: the user reveals it in the dashboard. |
| `add_hook_target` | manage | changes | MT5 only for now. Adds a target account (an MT5 account of the hook's workspace), with its sizing and settings. |
| `update_hook_target` | manage | changes | Changes a target's short name, enabled flag or settings. |
| `remove_hook_target` | manage | destructive | Removes a target account from the hook. |
| `test_hook` | manage | read-only | A dry run of a message on the hook's targets, checked and sized by each engine as for real; it never trades. The message is sent as written: give real values, not `{{placeholders}}`. |
| `set_symbol_map` | manage | changes | Maps a TradingView symbol or ticker to a broker symbol on the account. |
| `delete_symbol_map` | manage | changes | Removes a mapping. |
| `release_owned` | manage | destructive | Releases a hook lane's ownership on the account: its positions are no longer the hook's. |

Hook URLs are secrets: whoever holds one can send trades. A lost `create_hook` or `rotate_hook_url` answer
is recovered with `list_hooks` and `get_new_hook_url`, never by creating or rotating again.

`start_account`, `stop_account` and `restart_account` are asked once. After a `503` the outcome is unknown,
so read `get_account_status` rather than asking again; `409` means the account is busy: wait.

## Disconnect an app

Your connections are in the dashboard, under your name at the bottom of the sidebar, in **Connected
apps**, for the workspace you're in. You can stop trade or manage in a workspace, remove a workspace from
the connection, or **Revoke** the app everywhere.

Every call reads the connection live, so revoking takes effect on the app's next call, trading tools and
the kill switch included. Ending a connection doesn't touch what it set up: hooks it made keep trading
when alerts arrive, and trades it placed stay open. To stop trading on an account at once, engage the
[kill switch](https://docs.brokersocket.com/api/kill-switch) from the dashboard or the API, and revoke the
connection too.

## What isn't available over MCP

| | Instead |
| --- | --- |
| Connecting an account, or changing its MetaTrader password | `connect_account_link` gives you a link to the dashboard's connect dialog, filled in. The password never goes through the app. |
| Removing an account | The dashboard |
| Revealing a hook's URL again | The dashboard (it asks for your password), or `rotate_hook_url` for a new one |
| Settling a request whose outcome is unknown | The dashboard |
| API keys, members, invitations, workspace settings, billing, Connected apps | The dashboard: an app can't widen its own access |

## For app builders

Everything a standard MCP client needs is discovered from a first, unauthenticated call.

- **Protocol**: MCP `2026-07-28`, and for apps that open with `initialize`, `2025-11-25`, `2025-06-18` and
  `2025-03-26`. Every request is a `POST` with its own access token, to `/mcp` or the bare origin; there's
  no session, single messages only (no batches), and answers are JSON. `GET` and `DELETE` answer `405`. A
  request with an `Origin` header is refused, so the server can't be called from a web page.
- **Discovery**: a call without a token answers `401` with a `WWW-Authenticate` header naming
  `https://mcp.brokersocket.com/.well-known/oauth-protected-resource/mcp` (the bare origin's answers name
  `https://mcp.brokersocket.com/.well-known/oauth-protected-resource`) and the scopes
  `read trade manage offline_access`. The authorization server is `https://app.brokersocket.com`, with
  `/oauth/authorize`, `/oauth/token`, `/oauth/register` and `/oauth/revoke`.
- **Registration**: dynamic client registration. Client ID metadata documents aren't accepted yet.
- **Authorization**: authorization code with PKCE (`S256`), naming
  `resource=https://mcp.brokersocket.com/mcp` (the bare origin is accepted too). The person picks the
  scopes per workspace.
- **Tokens**: access tokens live 1 hour, are opaque, and are checked against the connection on every call,
  so a revoked app or a changed role applies at once. Refresh tokens live 30 days and rotate on every use,
  with no grace period: a refresh token used twice ends the connection. Bearer tokens only; DPoP isn't
  offered.
- **Refusals**: a missing scope where a call acts answers `403` with an `insufficient_scope` challenge
  naming the workspace and scope. A role that doesn't allow it answers `403` with `forbidden_role` in the
  body.

The full list, including how to handle a failed token request:
[for app builders](https://docs.brokersocket.com/mcp#for-app-builders).

## The registry entry

[`server.json`](server.json) is the server's entry in the official MCP Registry, under the name
`com.brokersocket/mcp`. CI checks it against the schema it names and with the registry's own validator.
[PUBLISHING.md](PUBLISHING.md) has the steps to publish a new version of the entry.

## Support

Questions about your account, or the server itself: [support@brokersocket.com](mailto:support@brokersocket.com).
Problems with these setup steps or the registry entry: open an issue in this repository.

## Licence

[MIT](LICENSE)

MetaTrader is a trademark of MetaQuotes Ltd. Brokersocket is not affiliated with MetaQuotes.
