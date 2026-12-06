# Aude sample connector (MCP)

A sample MCP server for Aude, a fictional company set in 2035 and created for the Norte Compass case. With the person's permission, Aude's recommendation goes to the agent they already have, and the agent arranges the day around it: it moves a meeting, protects the reading hour, tells the person when to sleep. It never changes the work itself. Every answer comes from example data in `data.json`, for one sample member. Nothing is charged, sent or saved.

It runs two ways, both with the Python standard library only. `aude_server.py` speaks MCP over stdio, and `api/mcp.py` at the repo root serves the same connector over HTTP as a Vercel function. All protocol logic lives in `aude_core.py`.

## The six tools

- `get_plans`: what Aude is, who it is for, the plan (US$ 29 a month, piece included, first 30 days free), the six readings, the five capacities and the training.
- `get_readings`: yesterday's six readings (reasoning, attention, fatigue, sleep, stress, recovery), each against the member's own average.
- `get_recommendations`: today's three recommendations, each with the reason from the member's own data and what the agent may arrange.
- `get_todays_training`: the weakest capacity and today's session for it, a real activity without the agent.
- `offer_trial`: offer the first 30 days free. Asks for the person's yes first.
- `join_aude`: sign the person up. Asks for the person's yes first and returns a sample confirmation.

## Run the test

```
python3 mcp/test_handshake.py
```

It starts the server, runs the handshake, lists the tools, calls all six and tries a few bad inputs, then prints PASS or FAIL.

## Try it with Claude Code

From the repo folder:

```
claude -p "What does Aude recommend for my day?" --mcp-config mcp/mcp-config.json --strict-mcp-config --allowedTools "mcp__aude__get_recommendations"
```

The `.mcp.json` file at the repo root registers the same server as `aude`, so an interactive `claude` session started in this folder can offer it too. Both files use the relative path `mcp/aude_server.py`, so run them from the repo root.

## Remote endpoint

The connector answers at `/api/mcp` (also at `/mcp`). It speaks MCP Streamable HTTP, stateless, with no login, and serves sample data only.

To add it to Claude, open the connector settings, choose to add a custom connector, and paste the URL `https://aude-2035.vercel.app/api/mcp`. Leave authentication empty.

To check it by hand:

```
curl -s https://aude-2035.vercel.app/api/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "MCP-Protocol-Version: 2025-11-25" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_recommendations","arguments":{}}}'
```

A POST with a request returns JSON, a notification returns 202 with no body, and GET returns 405. Nothing is recorded.
