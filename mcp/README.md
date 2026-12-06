# Aude sample connector (MCP)

A sample MCP server for Aude, a fictional company created for the Norte Compass case and set in 2035. It lets an AI agent such as Claude read Aude directly, with no website in between. Every answer comes from example data in `data.json`. Nothing is charged, booked or saved.

It runs two ways, both with the Python standard library only. `aude_server.py` speaks MCP over stdio on a laptop, and `api/mcp.py` at the repo root serves the same connector over HTTP as a Vercel function. All protocol logic lives in `aude_core.py`, which both use.

## The five tools

- `get_plans`: what Aude is (the wearable for your mind), the two plans and prices, the three numbers, the piece, the training week, the quarterly test and the Aude rooms in São Paulo.
- `join_aude`: sign the person up for a plan. Asks for the person's yes first, and returns a confirmation marked as a sample.
- `get_todays_training`: the member's three numbers for today (Form, how sharp the mind is; Rest, last night's sleep; Load, yesterday's minutes of mental effort against their own average), the three parts of this morning's check marked right or wrong, the week's training so far, today's training (exercise, skill practice and the class), the next quarterly test, and what Aude asks the agent to do.
- `book_class`: book the weekly 45-minute class in an Aude room, by room and day. Aude rooms are in São Paulo: one owned by Aude, the rest licensed inside gyms, a university and a professional association. Asks for the person's yes first, and returns a confirmation marked as a sample.
- `offer_free_check`: offer the free 3-minute check of attention, memory and reasoning, built on the person's own work of the day before and read with their permission. Aude keeps the score and does not keep the documents. It gives the person's first Form and needs no piece. Asks for the person's yes first, and returns a sample.

## Run the test

```
python3 mcp/test_handshake.py
```

It starts the server, runs the handshake, lists the tools, calls all five and tries a few bad inputs, then prints PASS or FAIL.

## Try it with Claude Code

From the repo folder:

```
claude -p "What is my training today at Aude?" --mcp-config mcp/mcp-config.json --strict-mcp-config --allowedTools "mcp__aude__get_todays_training"
```

The `.mcp.json` file at the repo root registers the same server as `aude`, so an interactive `claude` session started in this folder can offer it too. Both files use the relative path `mcp/aude_server.py`, so run them from the repo root.

## Remote endpoint

Once the site is deployed on Vercel, the connector answers at `/api/mcp` (also at `/mcp`). It speaks MCP Streamable HTTP, stateless, with no login, and serves sample data only.

To add it to Claude, open the connector settings, choose to add a custom connector, and paste the URL `https://YOUR-DEPLOYMENT/api/mcp`. Leave authentication empty.

To check it by hand:

```
curl -s https://YOUR-DEPLOYMENT/api/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "MCP-Protocol-Version: 2025-11-25" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_todays_training","arguments":{}}}'
```

A POST with a request returns JSON, a notification returns 202 with no body, and GET returns 405. Nothing is recorded.
