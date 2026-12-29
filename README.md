# Brokersocket MCP server

[Website](https://brokersocket.com) · [Explore MCP](https://brokersocket.com/metatrader-mcp-server) · [Documentation](https://docs.brokersocket.com/mcp) · [Free sandbox](https://app.brokersocket.com/register)

Connect AI apps to MetaTrader 5, MetaTrader 4 and cTrader accounts hosted by Brokersocket. Read and trade
your accounts, review your Trade journal, and set up TradingView hooks, webhooks, Trade copiers, Rules and
Hosted EAs, from Claude, ChatGPT, Claude Code, Cursor or any other app that speaks the Model Context
Protocol (MCP).

```text
https://mcp.brokersocket.com/mcp
```

The server is hosted by Brokersocket: there is nothing to install or run. It's a remote server (Streamable
HTTP), so it works from apps on the web as well as desktop and command line apps, and your computer can be
off. The server answers on that URL and on `https://mcp.brokersocket.com` alike. This repository holds its
entry for the [MCP Registry](https://registry.modelcontextprotocol.io) ([`server.json`](server.json)) and the
setup steps below.

Full documentation: [MCP server](https://docs.brokersocket.com/mcp),
[MCP tools](https://docs.brokersocket.com/mcp-tools) and
[MCP retries and errors](https://docs.brokersocket.com/mcp-errors).

## How it works

- **Sign in with OAuth, no API key.** You add the URL to your app, sign in to Brokersocket in your browser,
  and select what the app may do in each workspace. Nothing to paste.
- **One tool, one call.** Trading tools call the [REST API](https://docs.brokersocket.com/api/place-an-order),
  copier tools the [copier API](https://docs.brokersocket.com/trade-copier#api), rule tools the
  [Rules API](https://docs.brokersocket.com/rules#definition-format-for-the-api), journal tools the
  [Journal API](https://docs.brokersocket.com/api/journal-trades), Hosted EA tools the
  [Hosted EAs API](https://docs.brokersocket.com/hosted-eas#build-deploy-and-debug-over-the-api), and
  account, hook and webhook tools do what the dashboard does. A trading tool sends exactly one REST request
  with your arguments as they are: nothing is adjusted, split, retried or confirmed on the way, and
  Brokersocket sets no risk limits of its own.
- **The answer is the REST answer**: its status, its `Retry-After` and its body. Every other tool answers with
  its own API's (or the dashboard's) status and body in the same shape. A `2xx` never means filled: the body's
  `state` says what happened.
- **Trades are safe to retry with the same `idempotency_key`**, by the same rules as the REST API's
  `Idempotency-Key`. Choose a new key for each trade you mean to make. Sent again with the same key, a
  trade returns the first request instead of trading twice. A `202` (`pending` or `unknown`) is never
  sent again: follow it with `get_request`. A new key means a new trade. `close_all_positions` answers
  each close it sent (`closed`) and the positions nothing was sent for (`failed`): read both, and `flat`.
  Its rules are [below](#closing-everything). Which answers take the same key, which need a new one and
  which mean stop: [MCP retries and errors](https://docs.brokersocket.com/mcp-errors#retrying-a-trade).

> [!WARNING]
> Brokersocket doesn't ask you to confirm a trade. Tools that change things are marked so, and your app
> decides whether to ask you first. Accounts may be live: check your app's permission settings before
> you let it trade. The dashboard asks you to confirm it's you before you make a copier, add a Follower or
> lift a copier's kill switch; the tools don't.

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

Below it, each workspace you're in has its own list of the permissions the app asked for (Read, Trade
and Manage), each with what it allows. Choose what the app may do in each workspace:

| Scope | Lets the app, in that workspace | Who can allow it |
| --- | --- | --- |
| **Read** | Read accounts, positions, orders, history, prices, hooks and alerts, webhooks and their deliveries, Trade copiers with their symbols, Copy traces and Scorecards, Rules and their Execution log, Trade journal (trades, statistics, playbooks, tags and daily notes), and Hosted EAs status and charts (inputs and `WebRequest` URLs require Manage). Build alert messages and give you dashboard links. | Owners, admins and members |
| **Trade** | Place, change and close trades on every account in the workspace, which may be live. Engage and lift the kill switch, a Trade copier's kill switch (which closes its copied positions), or a rule's lock. Resend a TradingView alert. | Owners and admins |
| **Manage** | Start, stop and restart accounts. Set up TradingView hooks, which trade when alerts arrive, and their symbol mappings. Set up Trade copiers, their Followers and their symbol mappings. Set up Rules and webhooks, and test, replay and retry webhook deliveries. Update Trade journal reviews, daily notes and routine checks. Compile, upload, attach, replace, roll back and control Hosted EAs, read their logs and manage files in `MQL5/Files` or `MQL4/Files`. | Owners and admins |

- Selecting Trade or Manage also selects Read in that workspace; unchecking Read clears that workspace.
- In a workspace where you're a member, Trade and Manage are grayed out.
- Nothing is selected to start with, unless the app already has a connection: then its current choices
  are shown, and connecting replaces it. Anything you uncheck loses access.
- One connection covers up to 20 workspaces. Workspaces you make later aren't added: connect again to
  add one.

Then choose **Allow**. The app sees every tool your best role across its workspaces allows, whatever you
chose: someone who is only ever a member sees the read tools. A call the connection can't make is refused
with the workspace and scope it needs: connect again from the app and select that scope.

## The tools

The server has **114 tools**: 21 trading tools (the REST API, one to one), 92 account, hook, webhook,
copier, rule, Trade journal and Hosted EA tools, and the alert message builder. Every tool, what it takes
and what it calls: [MCP tools](https://docs.brokersocket.com/mcp-tools).

Every tool answers the same shape, as structured content and as the same JSON in text:
`{ "status": 202, "retry_after": null, "body": { "request": "req_...", "state": "pending" } }`.
`status` is the REST (or dashboard, copier, Rules, Journal or Hosted EAs API) status, `retry_after` is the
REST answer's `Retry-After` in seconds or `null` (always `null` outside the trading tools), and `body` is
the answer body as it is. A `4xx` or `5xx` status is a tool error.

Each tool is marked **read-only** (changes nothing), **changes** (changes setup without trading) or
**destructive** (can close, cancel, stop or send live trades). Scope `none` means the tool works with any
connection.

Accounts (`acc_...`), hooks (`hk_...`), webhooks (`wh_...`), copiers (`cp_...`), rules (`rl_...`) and
Journal trades (`jt_...`) have ids unique across workspaces, so a call on one takes no workspace and acts
in the one it belongs to. `create_hook`, `create_webhook`, `create_copier`, `preview_copier` and
`connect_account_link` name a workspace by its slug, as `list_workspaces` shows it; `create_rule`,
`preview_rule`, `apply_rule_preset` and `clone_rules` take accounts and act in their workspace. The scope
is needed there. `list_accounts`, `list_hooks`, `list_webhooks`, `list_copiers`, `list_rules`,
`list_rule_executions` and `get_rule_status` cover every workspace where the connection has read, or the
one `workspace` slug you pass. The workspace-level Journal tools (`list_journal_trades`,
`get_journal_stats`, `list_journal_playbooks`, `get_journal_day` and `update_journal_day`),
`create_ea_compile_url` and `list_hosted_eas` act on one workspace at a time: they use `workspace` (slug),
the `account` if given, or the connection's only workspace when it covers one. Account-level Hosted EA
tools take `account` (`acc_...`), and EA and chart ids are UUIDs from `get_hosted_ea`.

### Platforms

Every trading tool works with MT5, MT4 and cTrader accounts, except these, which answer `422` on the others
before anything is sent:

| Tool | Platforms | On the others |
| --- | --- | --- |
| `check_order` | MT5 | `not_supported_on_mt4`, `not_supported_on_ctrader`: MT4 and cTrader have no order check. |
| `close_by` | MT5, MT4 | `not_supported_on_ctrader`: close each position instead. |

Some fields differ by platform, as over REST: stop-limit orders and `type_time` `day` are MT5 only, MT4
ignores `type_filling`, and cTrader fills market orders `ioc` only. An MT4 trade's result also carries
`mt4_error`, `mt4_error_text` and `remainder_ticket` (the new ticket a partial close leaves), and a cTrader
one `ctrader_error` and `ctrader_error_text`. Details: [MT4 accounts](https://docs.brokersocket.com/mt4) and
[cTrader accounts](https://docs.brokersocket.com/ctrader). TradingView hooks, Trade copiers, Rules and
Trade journal work with all three, in any mix. Hosted EAs run on MT5 and MT4 accounts, not cTrader.

### Read tools

Need `read` in the workspace of the account, hook, webhook, copier, rule, Journal or Hosted EA, unless the
scope says otherwise.

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `list_workspaces` | none | read-only | The connection's workspaces: slug, name, your role and the scopes it has there now. |
| `list_accounts` | read | read-only | MT5, MT4 and cTrader accounts: id, workspace slug, login, server, platform, status and host location (cTrader accounts also say `live` or `demo`). |
| `get_account_status` | read | read-only | The account's record, and what its engine reports now (`live`: `null` when the host can't be reached). |
| `get_account` | read | read-only | `GET /v1/accounts/{account}`: balance, equity, margin. |
| `list_positions` | read | read-only | `GET .../positions` |
| `list_pending_orders` | read | read-only | `GET .../orders` |
| `list_history_deals` | read | read-only | `GET .../history/deals`, `from` and `to` in broker server seconds. |
| `list_history_orders` | read | read-only | `GET .../history/orders`, `from` and `to` in broker server seconds. |
| `list_symbols` | read | read-only | `GET .../symbols` |
| `get_symbol` | read | read-only | `GET .../symbols/{symbol}` |
| `get_tick` | read | read-only | `GET .../symbols/{symbol}/tick` |
| `get_bars` | read | read-only | `GET .../symbols/{symbol}/bars`: price bars by `timeframe`, oldest first. `503 history_syncing`: call again after `retry_after`. |
| `get_request` | read | read-only | `GET .../requests/{request}`: a trade request and how it ended. |
| `get_kill_switch` | read | read-only | `GET .../kill-switch` |
| `list_hooks` | read | read-only | TradingView hooks, with status, applied, revision and targets. The URL is masked. |
| `get_hook` | read | read-only | One hook, URL masked. |
| `list_hook_alerts` | read | read-only | The hook's alert log, newest first, up to 100 a page. Pass the answer's `next` as `before` for the next page. |
| `get_hook_alert` | read | read-only | One alert, its outcome on each target account and each engine's trace. |
| `list_symbol_maps` | read | read-only | The account's TradingView symbol mappings. |
| `list_broker_symbols` | read | read-only | The broker's symbols on the account; with `names` (comma-separated), their specifications and default pip sizes. |
| `list_owned` | read | read-only | What the account's hooks own on it: positions, orders, lanes and managed stops. |
| `list_webhooks` | read | read-only | Webhooks: name, URL, event patterns, accounts, status and health. Answers `secret_hint`, never the secret. |
| `get_webhook` | read | read-only | One webhook, with the events it covers, its rotation, health and delivery counts. |
| `list_webhook_deliveries` | read | read-only | The webhook's deliveries, newest first, up to 100 a page. Pass the answer's `next` as `before` for the next page. |
| `get_webhook_delivery` | read | read-only | One delivery: the payload sent, the headers, and each attempt's answer. |
| `list_copiers` | read | read-only | Trade copiers: Master, Followers, status, kill switch, symbol counts and the last 24 hours' copies. |
| `get_copier` | read | read-only | One copier, with each Follower's id, settings, status and symbol counts, and whether every host has its latest change (`applied`). |
| `preview_copier` | read | read-only | What a 1.00 lot trade on the `master` account would be on the `follower` account, symbol by symbol, with this sizing. Stores nothing. |
| `get_copier_status` | read | read-only | What the copier's hosts report now: positions, balances, each Follower's status and the symbols it holds back. |
| `get_copier_follower_symbols` | read | read-only | The Follower's symbol mappings, which are confirmed, and both sides' specifications. |
| `list_copier_traces` | read | read-only | The Copy trace, newest first, up to 100 a page. Pass the answer's `next` as `cursor` for the next page. |
| `get_copier_trace` | read | read-only | One trace, with its latency steps. |
| `get_copier_scorecard` | read | read-only | Delay, fill rate and slippage over 1 to 90 days (7 by default), for every Follower or one. |
| `connect_account_link` | read | read-only | A dashboard link that opens the connect dialog for the workspace, filled in. The account is connected there: the password never goes through the app. |
| `list_rules` | read | read-only | Rules, optionally filtered by account, scope or status. |
| `get_rule` | read | read-only | One rule, with its definition, summary, lock, attention state and whether its host has the latest revision (`applied`). |
| `preview_rule` | read | read-only | Checks a rule definition and answers its plain-language summary, warnings and validation errors. Stores nothing. |
| `list_rule_presets` | read | read-only | The rule preset packs, their inputs and the rules each pack creates. |
| `list_rule_executions` | read | read-only | The 90-day Execution log, newest first, up to 100 a page. Pass the answer's `next` as `cursor` for the next page. |
| `get_rule_status` | read | read-only | What each account's host reports now: connection state, kill switch locks, live meters, attention and managed position counts. |
| `list_journal_trades` | read | read-only | One workspace's Journal trades, newest first (up to 100 a page, 25 by default), with totals across all matching trades. Copies are listed individually with `copy.role` and `copy.group`. |
| `get_journal_trade` | read | read-only | One Journal trade (`jt_...`) in full: fills, rule events, MAE and MFE, playbook checklist, notes (`thesis`, `management`, `takeaway`) and its copies. |
| `get_journal_stats` | read | read-only | Journal statistics over matching closed trades: totals, breakdowns by source, session, symbol, mistake tag and hold time, plus Sharpe, Sortino and recovery ratios. |
| `list_journal_playbooks` | read | read-only | The workspace's playbooks (archived last) with their rules, checklists (`pc_...`) and totals, plus its tags (`tg_...`). |
| `get_journal_day` | read | read-only | One local date (`YYYY-MM-DD`): trades closed that day with totals, rule events, daily routine checks (`dr_...`) and premarket and debrief notes. |
| `list_hosted_eas` | read | read-only | Hosted accounts, and the MT5 and MT4 accounts that can have Hosted EAs. `can_attach_now: true` takes its first EA now, at $0; with `false`, enable Hosted EAs or upgrade the account in the dashboard first. |
| `get_hosted_ea` | read | read-only | Full EA state for the account: status, trial, startup, `auto_trading`, files (with build history, URLs, charts and chart reports) and indicators. Inputs, `WebRequest` URLs, failure reasons and last events need `manage`. |
| `build_alert_message` | none | read-only | The JSON message for a TradingView alert, as the dashboard's builder writes it, with problems and warnings. |

### Trade tools

Need `trade` in the account's workspace (for `resend_alert` the hook's, for the copier tools the copier's,
and for `lift_rule_lock` the rule's). A trading tool takes the REST call's path values and body fields as
arguments, named as on its REST page, plus `account`. `place_order`, `modify_order`, `cancel_order`,
`set_position_levels`, `close_position`, `close_by`, `close_all_positions` and `resend_alert` also take a
required `idempotency_key`: your own key for the request.

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `check_order` | trade | read-only | `POST .../orders/check`: MT5's dry run. Sends nothing to the trade server, so it's safe to repeat. Without `type_filling`, it checks the mode `place_order` would send. |
| `place_order` | trade | destructive | `POST .../orders`. On MT5, `type_filling` can be left out: see [filling on MT5](#filling-on-mt5). |
| `modify_order` | trade | destructive | `PATCH .../orders/{order}` |
| `cancel_order` | trade | destructive | `DELETE .../orders/{order}` |
| `set_position_levels` | trade | destructive | `PATCH .../positions/{position}`: stop loss and take profit. |
| `close_position` | trade | destructive | `POST .../positions/{position}/close`, all of the position or part of it. On MT5, `type_filling` can be left out: see [filling on MT5](#filling-on-mt5). May answer what it [realized](#what-a-close-realized). |
| `close_by` | trade | destructive | `POST .../positions/{position}/close-by`. May answer what it [realized](#what-a-close-realized). |
| `close_all_positions` | trade | destructive | `POST .../positions/close-all`: closes every matching position, and leaves pending orders alone unless `cancel_pending` is true. Answers `closed`, `failed`, `remaining`, `flat` and `message`. See [closing everything](#closing-everything). |
| `engage_kill_switch` | trade | destructive | `POST .../kill-switch`, safe to repeat. A `503 account_not_connected` still means engaged. `503 hosted_ea_not_stopped` also means engaged and blocking new orders: the account's Hosted EAs couldn't be stopped, so they may still trade and nothing was canceled or closed. Read `get_kill_switch`, the positions and the pending orders, then engage again shortly. |
| `lift_kill_switch` | trade | destructive | `DELETE .../kill-switch`, safe to repeat. |
| `engage_copier_kill_switch` | trade | destructive | Closes every copied position on every Follower of the copier, and stops new copies until it's lifted. The Master isn't touched. Safe to repeat. |
| `lift_copier_kill_switch` | trade | destructive | The Master's next trades copy again. Nothing is reopened. |
| `resend_alert` | trade | destructive | Sends an earlier alert again, as a new one, to these target accounts (1 to 20): live trades. |
| `lift_rule_lock` | trade | destructive | Lifts this rule's lock on the account (`confirm: true`), suspending the rule until its next reset (or restarting Max drawdown from current equity). Other locks on the account stay active. |

#### Closing everything

`close_all_positions` reads the account's positions fresh, sends one close for each that matches, and reads
again. It doesn't engage the kill switch or block new trades. Read its answer in two halves: `closed` lists
each close sent, which may still be rejected or have no answer yet, and `failed` lists the positions nothing
was sent for, with why.

- **`cancel_pending: true` flattens the account.** It's false if left out. It takes no `symbol`, `side` or
  `magic`: with one, the call answers `422 invalid_request` before anything is read or sent. It cancels
  every pending order, closes every position open after that (an order may fill while it's being
  canceled) and reads the account once more. The answer adds `cancellations` (removals sent, rejected ones
  included), `cancel_failed` (orders nothing was sent for) and `orders_remaining`, and `remaining` counts
  every open position, not only the ones the call read.
- **`flat` is true only when nothing is left.** The last read must find none of the call's positions (with
  `cancel_pending`, no position and no pending order at all), and no trade that could add exposure may be
  without a known outcome, `unknown` ones included. So `remaining` and `orders_remaining` can be 0 while
  `flat` is false: `message` then names those requests. If one of them fills, call again with a new key to close
  what it opened.
- **The same `idempotency_key` retries only what was never sent.** With the same arguments (other
  arguments answer `422 idempotency_key_reused`), it reports the first call's requests and sends only for
  the positions and orders in `failed` and `cancel_failed`. It never sends a rejected close or cancellation
  again, and never touches a position or order opened since. A new key reads the account again,
  including any new positions that match. Only `cancel_pending: true` also targets pending orders.

#### What a close realized

A request that may have closed volume carries `realised`: the totals of the broker's deals that closed
it. `close_position` and `close_by` answer it, and so does `get_request`. In `close_all_positions` and
`engage_kill_switch`, read it per close at `closed[].request.realised`. On a netting account, a market
`place_order` naming no position carries it too, even before its result is known, and so does a pending
order once it fills, since either may reduce, close or reverse the symbol's position.

It's absent when the request is known to have closed nothing: rejected (such as a `422 trade_rejected`),
not sent or not executed, a pending order that hasn't filled, or an order that only opened or added. A
pending order's own answer comes before it fills, so look it up with `get_request` later. An older
request, recorded before `realised` existed, may omit it or stay `pending` or `unknown` indefinitely: read
its deals with `list_history_deals` instead. When it's there, `realised.status` says how far it's known:

- `known`: every closing deal is known. `profit`, `commission`, `swap` and `fee` are their totals, in the
  account's `currency`, and `deals` lists their tickets.
- `pending`: the request has no answer yet, or the broker hasn't reported all its deals yet.
- `unknown`: its deals can't be told apart until the terminal's answer or the account's records name its
  order.

`pending` and `unknown` give no amounts, never 0 in their place, and `deals` lists the ones known so far.
Call `get_request` again later.

#### Filling on MT5

On MT5, `place_order`, `check_order` and `close_position` can leave out `type_filling`, and the symbol's
details decide it. A market order sends `fok` if the symbol allows it, else `ioc` if it allows that, else
`fok` under instant or request execution and `return` under exchange execution. A pending order sends
`return`. A close, full or partial, follows the market order rule for the position's symbol. The answer's
`sent.type_filling` is the mode sent (for `check_order`, the mode checked). A `type_filling` you give is
sent as it is, and nothing is read for it.

A symbol the account doesn't have answers `404 no_such_symbol`. When an existing symbol's details can't
be read, or the symbol of a market order or close uses market execution and allows neither `fok` nor
`ioc`, the call answers `422 filling_unavailable` and nothing is sent: name `type_filling`.
For `close_all_positions` without a mode and `engage_kill_switch`, each close uses the market order rule or
falls back to `return` if the symbol details are unavailable or give no usable mode. Neither refuses a close
for this reason. MT4 and cTrader are unchanged: MT4 ignores `type_filling`, and cTrader fills market orders
`ioc` only. More:
[the filling mode](https://docs.brokersocket.com/mt5-field-map#the-filling-mode).

### Manage tools

Need `manage` in the account's, hook's, webhook's, copier's, rule's, Journal's or Hosted EA's workspace
(`create_hook`, `create_webhook`, `create_copier`, `update_journal_day` and `create_ea_compile_url`: the
workspace they act in; `create_rule`, `apply_rule_preset` and `clone_rules`: the accounts' workspace).

| Tool | Scope | Marked | What it does |
| --- | --- | --- | --- |
| `start_account` | manage | changes | Starts the account's terminal. |
| `stop_account` | manage | destructive | Stops the terminal: Brokersocket sends nothing to the account until it's started. Positions, pending orders and their stops stay at the broker as they are; to close them, use the kill switch first. |
| `restart_account` | manage | changes | Restarts the terminal. |
| `create_hook` | manage | changes | Makes a TradingView hook in the workspace. Every target must be an account of that workspace. Answers the hook and its `url`. |
| `update_hook` | manage | changes | The hook's own settings: name, age limit, TradingView addresses only and quota. |
| `pause_hook` | manage | changes | Alerts are recorded, not acted on. `status` is `pausing` until the hook and every engine have it, then `paused`. |
| `resume_hook` | manage | changes | New alerts trade again. |
| `delete_hook` | manage | destructive | Deletes the hook. Owned positions and managed stops stay until they close (`list_owned`). |
| `rotate_hook_url` | manage | destructive | A new secret: the old URL stops working at once. Answers the new `url`. |
| `get_new_hook_url` | manage | read-only | The hook's URL, only if this connection made its current secret in the last 15 minutes. `superseded`: don't rotate again. `expired`: the user reveals it in the dashboard. |
| `add_hook_target` | manage | changes | Adds a target account of the hook's workspace, with its sizing and settings. |
| `update_hook_target` | manage | changes | Changes a target's short name, enabled flag or settings. |
| `remove_hook_target` | manage | destructive | Removes a target account from the hook. |
| `test_hook` | manage | read-only | A dry run of a message on the hook's targets, checked and sized by each engine as for real; it never trades. Give real values, not `{{placeholders}}`. |
| `set_symbol_map` | manage | changes | Maps a TradingView symbol or ticker to a broker symbol on the account. |
| `delete_symbol_map` | manage | changes | Removes a mapping. |
| `release_owned` | manage | destructive | Releases a hook lane's ownership on the account: its positions are no longer the hook's. |
| `create_webhook` | manage | changes | Makes a webhook in the workspace for the events and accounts you name. Answers the webhook, without its secret. |
| `update_webhook` | manage | changes | Changes the webhook's name, URL, events or accounts. |
| `delete_webhook` | manage | destructive | Deletes the webhook and its deliveries. |
| `rotate_webhook_secret` | manage | changes | A new signing secret. The old one keeps signing for 24 hours, so deploy the new one meanwhile. |
| `pause_webhook` | manage | changes | No new events are sent to it, and waiting deliveries wait. |
| `resume_webhook` | manage | changes | Events and waiting deliveries go again. |
| `test_webhook` | manage | changes | A test delivery now, with one attempt and no retries. With `resume`, a `2xx` makes a paused webhook active again. |
| `replay_webhook_delivery` | manage | changes | Sends a delivered or failed delivery's event again, as a new delivery, now. |
| `retry_webhook_delivery` | manage | changes | Makes a pending or retrying delivery's next attempt now. |
| `create_copier` | manage | changes | Makes a copier in the workspace, with 1 to 20 Followers. It starts at once. |
| `update_copier` | manage | changes | Renames it, or pauses (`paused`) or resumes (`active`) it. Paused, it copies nothing new, and closes still reach the Followers. |
| `delete_copier` | manage | destructive | Deletes the copier. Copied positions stay open on the Followers and nothing manages them anymore: to keep closes flowing, pause it instead. |
| `add_copier_follower` | manage | changes | Adds a Follower, with its settings. Read its symbols next. |
| `update_copier_follower` | manage | changes | Changes its settings (a field left out keeps its value), turns its copying off (`enabled: false`, closes keep flowing) or on, or resumes it after a conflict or spec drift (`resume: true`). |
| `remove_copier_follower` | manage | destructive | Removes the Follower. Its copied positions stay open and nothing manages them anymore: to keep closes flowing, turn its copying off instead. |
| `update_copier_follower_symbols` | manage | changes | Confirms, changes or unmaps the Follower's symbols. Nothing copies on a symbol until its mapping is confirmed. |
| `rescan_copier_follower_symbols` | manage | changes | Scans the Follower's symbols again and stores what changed. Exact matches are confirmed. |
| `create_rule` | manage | changes | Creates a rule on the account. Answers the rule and any overlap or Hosted EA warnings. |
| `update_rule` | manage | changes | Changes a rule's name, definition, enabled state or dry-run mode. Answers the rule and any warnings. |
| `delete_rule` | manage | destructive | Deletes a rule. Refused (`409 conflict`) while the rule holds a lock: lift the lock first. |
| `clone_rules` | manage | changes | Copies one or more rules to other accounts in the workspace. Answers the rules made and any warnings. |
| `apply_rule_preset` | manage | changes | Applies a preset pack to one or more accounts. Answers the rules made and any warnings. |
| `update_journal_trade` | manage | changes | Updates a closed trade's review in the Journal (fields left out stay; `null` clears). Never places or changes trades at the broker. |
| `update_journal_day` | manage | changes | Updates a day's premarket and debrief notes (up to 10,000 characters each; `null` clears) and checks off its daily routine items (`dr_...`). Never places or changes trades at the broker. |
| `create_ea_compile_url` | manage | changes | Issues a 15-minute `compile_url` and bearer `grant`. POST MQL5 or MQL4 source there to get `diagnostics`, `analysis` and a link to the `.ex5` or `.ex4`. Attaches nothing and never trades. |
| `get_hosted_ea_logs` | manage | read-only | Reads structured `experts` or `journal` log lines, oldest first, up to 300 lines (100 by default). Pass `current_run: true` after a restart. |
| `create_ea_upload_url` | manage | changes | Issues 30-minute upload grants (`upload`, `url`, `expires_at` and per-file grants) for `expert`, `indicator` or `data_file` uploads (programs or one `data_file` per upload, never both). |
| `attach_hosted_ea` | manage | changes | Attaches a scanned EA, indicators, `WebRequest` URLs and charts, and restarts the terminal. New charts default to `allow_trading: false` (observe mode). |
| `replace_hosted_ea` | manage | destructive | Swaps an EA build in place, keeping its charts, inputs and trading switches, archives the outgoing build and restarts the terminal. Omit `urls` to keep current addresses; pass `[]` to clear. |
| `rollback_hosted_ea` | manage | destructive | Restores an EA to a previous build in history (the most recent when `sha256` is omitted) and restarts the terminal. Restores the EA file only. |
| `delete_hosted_ea` | manage | destructive | Removes the EA and all its charts, stopping it from trading. Open positions stay open. This can't be undone. |
| `update_hosted_ea_urls` | manage | changes | Replaces the EA's `https://` `WebRequest` allow-list in place (up to 16 per EA, 32 per account). Restarts the terminal when changed. |
| `update_hosted_ea_chart` | manage | destructive | With `chart`: edits the named fields (`inputs` merges unless `replace_inputs: true`) or removes the chart (`remove: true`). Without `chart`: adds a chart to `ea` (defaults `allow_trading: false`). Restarts the terminal. |
| `control_hosted_ea` | manage | changes | Runs `pause`, `resume` or `restart`, or sets terminal-wide `auto_trading` (`true` or `false`). Pass exactly one of `action` or `auto_trading`. |
| `hosted_ea_data_files` | manage | destructive | Works on `MQL5/Files` (or `MQL4/Files`): `list` (up to 200 files, depth 4), `read` (UTF-8/UTF-16 text up to 128 KiB), `commit` (writes a scanned `data_file` upload at `path`, no restart) or `delete`. |

### Safety

- **Hook URLs are secrets**: whoever holds one can send trades. Over MCP a URL is shown only to the
  connection that made it, in the `create_hook` or `rotate_hook_url` answer and, for 15 minutes, from
  `get_new_hook_url`. A lost answer is recovered with `list_hooks` and `get_new_hook_url`, never by creating
  or rotating again. The URL goes into your chat with the app, so treat that chat as you would the URL.
- **Webhook secrets never go through the app.** Webhook tools answer `secret_hint` only; the secret is shown
  in the dashboard.
- **Account actions are asked once.** `start_account`, `stop_account` and `restart_account` aren't sent
  again: after a `503` the outcome is unknown, so read `get_account_status` rather than asking again; `409`
  means the account is busy: wait.
- **Pausing keeps closes flowing.** Pausing a copier (`update_copier`) or turning a Follower's copying off
  (`update_copier_follower`) stops new copies and still copies closes. Deleting a copier or removing a
  Follower leaves its copied positions open and unmanaged. Pausing or deleting a hook doesn't close what it
  already opened.
- **Rules act on their own.** A live rule (not `monitor_only`) can move stops, close positions or take
  partial profits, and an account rule that reaches its limit can close positions and lock the account.
  `monitor_only: true` is a dry run: it records what it would do in the Execution log and changes nothing.
- **Rule locks hold the account's kill switch.** A manual kill switch and locks from different rules can stand
  side by side, and trading stays locked until the last lock is gone. `lift_kill_switch` removes only the
  manual lock; lift each rule's lock with `lift_rule_lock` (`confirm: true`), which suspends the rule until
  its next reset (or restarts Max drawdown from current equity) and reopens trading only if no other lock is
  held. `delete_rule` is refused while the rule holds a lock.
- **Hosted EAs default to observe mode.** `attach_hosted_ea` and `update_hosted_ea_chart` (when adding a
  chart) default `allow_trading` to `false`. Ask before setting `allow_trading: true`. Hosted EAs stopped by
  the kill switch or a rule's lock stay stopped after it lifts, until you resume them with
  `control_hosted_ea`.
- **Hosted EA grants and download URLs are secrets.** Source and file bytes stay off MCP: source goes
  straight to `compile_url`, and compiled binaries or data files go straight to `<url>/v1/files` with their
  bearer grants. Treat those grants and `download_url` as secrets. No MCP tool can create a paid
  subscription, open a checkout or charge a card.
- **Journal tools never trade.** `update_journal_trade` and `update_journal_day` write only to the Trade
  journal and never touch orders or positions at the broker. Notes are replaced whole when sent, so read
  them first with `get_journal_trade` or `get_journal_day`. Setting `risk` excludes the trade from
  `Verified R`.
- **Unknown arguments are refused.** Account, hook, webhook, copier, rule, Journal and Hosted EA tools
  refuse an argument they don't know, so a misspelled setting never passes as a change that wasn't asked for.

## Disconnect an app

Each workspace's **AI apps** page, in the dashboard's sidebar under **Integrations**, lists the connections
into that workspace: each app, its host, who connected it, its scopes there and when it was last used. You
can uncheck **Trade** or **Manage** on your own connections, and **Remove** takes the workspace out of a
connection. Owners and admins can remove the workspace from anyone's connection. Once its last workspace is
out, the connection ends. Resetting your password ends every connection of yours.

Every call reads the connection live, so a change takes effect on the app's next call, trading tools and
the kill switch included. Ending a connection doesn't touch what it set up: hooks it made keep trading when
alerts arrive, copiers it made keep copying, rules it made keep acting, Hosted EAs it attached keep running,
and trades it placed stay open. To stop trading on an account at once, engage the
[kill switch](https://docs.brokersocket.com/api/kill-switch) from the dashboard or the API, and remove the
workspace from the connection too.

## What isn't available over MCP

| | Instead |
| --- | --- |
| Connecting an account, or changing its password | `connect_account_link` gives you a link to the dashboard's connect dialog, filled in. The password never goes through the app. A cTrader account is connected there by signing in with cTrader ID. |
| Removing an account | The dashboard |
| Enabling or disabling Hosted EAs billing | The dashboard (managing EAs, builds, charts, logs and files works over MCP; file bytes go directly to the compile and upload URLs) |
| Revealing a hook's URL or a webhook's secret again | The dashboard (it asks you to confirm it's you), or `rotate_hook_url` for a new URL |
| Settling a request whose outcome is unknown | The dashboard |
| API keys, members, invitations, workspace settings, billing, AI app connections | The dashboard: an app can't widen its own access |
| Streams | None: MCP is request and answer. For prices use `get_tick` and `get_bars`, and for a trade's outcome `get_request`. |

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
  so a removed workspace or a changed role applies at once. Refresh tokens live 30 days and rotate on every
  use, with no grace period: a refresh token used twice ends the connection. Bearer tokens only; DPoP isn't
  offered.
- **Refusals**: a missing scope where a call acts answers `403` with an `insufficient_scope` challenge
  naming the workspace and scope. A role that doesn't allow it answers `403` with `forbidden_role` in the
  body.

The full list, including how to handle a failed token request:
[for app builders](https://docs.brokersocket.com/mcp#for-app-builders).

## The registry entry

[`server.json`](server.json) is the server's entry in the official MCP Registry, under the name
`com.brokersocket/mcp`. CI checks it against the schema it names, with the registry's own validator, and
against the versions already published. It also checks this README's tools, scopes and platforms against
the published [MCP tools](https://docs.brokersocket.com/mcp-tools), [MCP server](https://docs.brokersocket.com/mcp)
and [OpenAPI](https://docs.brokersocket.com/openapi.json) documents, weekly as well as on every change.
[PUBLISHING.md](PUBLISHING.md) has the steps to publish a new version of the entry.

## Support

Questions about your account, or the server itself: [support@brokersocket.com](mailto:support@brokersocket.com).
Problems with these setup steps or the registry entry: open an issue in this repository.

## License

[MIT](LICENSE)

MetaTrader is a trademark of MetaQuotes Ltd. Brokersocket is not affiliated with MetaQuotes.
