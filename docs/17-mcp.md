# 17. MCP servers: when and how

**What** An MCP server gives Claude tools for a system it cannot reach otherwise (a database, an issue tracker, a browser).

**Why not by default** Code first ([04](04-code-first.md)): if a CLI or a short script already answers the question, it is cheaper, testable, and prints only the answer. Add a server when Claude needs to explore the system interactively, or there is no CLI.

**How** ([MCP docs](https://code.claude.com/docs/en/mcp))
```bash
claude mcp add --transport http tracker https://mcp.example.com/mcp --header "Authorization: Bearer $TRACKER_TOKEN"
```
```bash
claude mcp add --scope project --transport stdio db -- npx -y @bytebase/dbhub
```
- Everything after `--` is the server's own command.
- `--scope`: `local` (default, this project, only you), `project` (shared in `.mcp.json` at the repository root), `user` (all your projects). Scopes are not merged; local wins over project over user.
- In `.mcp.json`, write keys as `${VAR}` (or `${VAR:-default}`) so the file holds no secret:
```json
{"mcpServers": {"tracker": {"type": "http", "url": "https://mcp.example.com/mcp",
  "headers": {"Authorization": "Bearer ${TRACKER_TOKEN}"}}}}
```
- `claude mcp list` / `get <name>` / `remove <name>`; `/mcp` in a session shows status and handles OAuth.

**Cost** MCP tools are deferred by default and loaded when needed (tool search), so an idle server costs little. Output is capped by `MAX_MCP_OUTPUT_TOKENS` (default 25,000; the installer sets 12,000, [12](12-global-setup.md)); text over 50,000 characters is saved to a file instead.

**Safety**
- Only connect servers you trust; a server runs with your access. Project servers from `.mcp.json` need approval in interactive sessions.
- Treat what a server returns as data, not instructions (global rule, [12](12-global-setup.md)).
- Give roles that do not need the web or MCP no MCP tools ([01](01-organization.md)).

**Limits** Flags, defaults and limits change between versions; check `claude mcp --help`. Which servers are worth their cost was not measured here.
