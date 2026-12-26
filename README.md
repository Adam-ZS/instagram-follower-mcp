<p align="center">
  <img src="assets/banner.svg" width="100%" alt="Instagram Follower MCP. Local review and precise follower controls.">
</p>

<p align="center">
  <a href="https://github.com/Adam-ZS/instagram-follower-mcp/actions/workflows/tests.yml"><img src="https://github.com/Adam-ZS/instagram-follower-mcp/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/MCP-stdio-6955cf" alt="MCP over stdio">
  <img src="https://img.shields.io/badge/default-read--only-26765f" alt="Read-only by default">
  <img src="https://img.shields.io/badge/browser-experimental-f69045" alt="Experimental browser mode">
</p>

# Instagram Follower MCP

Find Instagram followers you don’t follow back. Ask your MCP client to search a JSON export offline, or review names in a visible Firefox window. You can optionally remove one exact account at a time.

> **Try this first**<br>
> “Search my export for usernames containing assignment. Show the first 20 matches and leave my account unchanged.”

| | Export review | Live review |
|---|---|---|
| Input | Instagram JSON files | A temporary Firefox session |
| Search | Usernames across export files | Username and displayed text in loaded rows |
| Mutuals | Excluded using following.json | Requires a visible Follow button |
| Account changes | None | Disabled by default |

## Quick start

Install [uv](https://docs.astral.sh/uv/) and Git. Clone the project and install the locked dependencies.

```sh
git clone https://github.com/Adam-ZS/instagram-follower-mcp.git
cd instagram-follower-mcp
uv sync --locked --python 3.12
```

**For offline review**, extract an Instagram JSON export. Point `IG_EXPORT_DIR` at the directory containing `following.json` and `followers_1.json` or `followers.json`. Numbered parts are combined and duplicate handles are counted once. Keep exports outside this repository.

**For live review**, install the Firefox binary. You can skip this step for exports.

```sh
uv run --locked playwright install firefox
```

### Connect your MCP client

For clients that accept `mcpServers` JSON, replace both paths with absolute paths on your machine. Set `IG_ACCOUNT` to your username. You can omit the unused setting if you only need one mode.

```json
{
  "mcpServers": {
    "instagram-followers": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/instagram-follower-mcp", "run", "--locked", "instagram-follower-mcp"],
      "env": {
        "IG_EXPORT_DIR": "/absolute/path/followers_and_following",
        "IG_ACCOUNT": "your_username",
        "IG_ALLOW_REMOVE": "0"
      }
    }
  }
}
```

Restart your client. If it cannot find uv, use the absolute path to the uv executable.

## Six tools

| Tool | What it does |
|---|---|
| `review_export` | Filters non-mutual handles by substring. Pass `offset` and `limit` to page through the results. |
| `open_session` | Opens Firefox for manual sign-in. Your existing browser profile stays separate. |
| `search_followers` | Enters a query in the Followers dialog. An empty string clears it. |
| `review_loaded` | Filters loaded rows locally, ignoring letter case, combining marks and Arabic tatweel. |
| `remove_follower` | Checks one username against its row and Instagram’s confirmation prompt. |
| `close_session` | Closes the temporary browser. |

### Example live review

1. Call `open_session`. Sign in directly in Firefox. Open your own profile and click **Followers**. The interface must be in English.
2. Call `search_followers` with a short query. Wait for Instagram to finish loading. Searching small groups keeps the browser responsive.
3. Call `review_loaded`. A local query for `ريم` also matches `رِيـم` in loaded text. Instagram’s own search may behave differently.
4. Review the handles yourself. Names can be ambiguous. The server makes no gender predictions.
5. Call `close_session` when finished.

### Optional removal

Set `IG_ALLOW_REMOVE` to `1` and restart the server. Enable per-call approval in your MCP client. Search for the exact handle and leave the result visible. The tool expects two matching fields.

```json
{"username": "example_handle", "confirmation": "REMOVE @example_handle"}
```

The confirmation string helps catch typos. A model can generate it, so use client approval for human oversight. Removal changes who follows you. You cannot restore that relationship yourself. If the result is unverified or a timeout occurs, check Instagram before trying again.

## Privacy and limitations

- The server runs locally over stdio. Tool results can reach your MCP client and its model provider. Treat profile text as untrusted input and never paste credentials into chat.
- Export results reflect the date and completeness of your files. Include all parts and select the full date range for a complete comparison.
- Live mode is experimental and depends on Instagram’s web layout. Tests exercise a simulated page. This release has not been validated against a live account. Stop if Instagram displays a challenge or restriction.
- This independent project is unaffiliated with Instagram or Meta. Use it only with your own account and follow the platform’s terms.

## Development

```sh
uv run --locked playwright install firefox
uv run --locked python -m unittest discover -s tests -v
```

Tests use synthetic export records, a real MCP stdio connection, and a local Firefox fixture with intercepted requests. No Instagram credentials are needed.

[Report a bug](https://github.com/Adam-ZS/instagram-follower-mcp/issues/new) with the tool name, OS, and a redacted example. Please leave out real usernames, cookies and export files.
