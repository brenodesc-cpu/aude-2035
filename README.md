# Aude, a company for 2035

Aude is a fictional company, created in December 2026 for the second phase of the Norte Compass program. The brief: pick a problem that will matter in 2035 and design a company to solve it.

By 2035 most people have an AI agent that does part of their daily work, and the people who sign for that work have no way to check whether they can still judge it. Aude measures every morning whether you still understand and can correct the work your agent did, and trains it in one class a week. The 3-minute morning check is built on what your own agent did for you yesterday, read with your permission: you find an error Aude planted in one of its drafts, explain a decision you approved, and solve one problem before you see the agent's answer. That gives Form, the main number. The small piece behind the ear reads your sleep (Rest) and your physical effort, and Load counts your minutes of training this week. The training week is exercise, one 45-minute class in an Aude gym and one hard skill practised without the agent for three months.

Aude is founded in 2033 and opens to members on March 5, 2035, in São Paulo, first for lawyers, doctors, engineers and managers who sign for what an agent does. Plans cost US$ 29 and US$ 89 a month in 2035 dollars.

Everything about Aude is invented: the company, the people, the 2035 headlines and the numbers. Every real fact on the site has its source on the sources page.

## What is inside

- `index.html`: the case panel, the entry point.
- `aude/`: the Aude website as it would look in 2035, with how it works, membership, business model and market size, the road to 2035 in invented headlines, a launch article dated 2035, an app prototype, a page written for AI agents and the sources.
- `brand/`: the brand book.
- `process/`: how the case was built, the ideas that were dropped, the research and how AI was used.
- `mcp/` and `api/mcp.py`: a sample MCP connector, so an AI agent can talk to Aude with no website in between. See `mcp/README.md`.
- `llms.txt` and `aude/agent.md`: pages written for agents to read.

## Run it

It is plain HTML with no build step. From this folder:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Built with AI

The case was built with Claude Code (Anthropic), with research and debate in Claude, Grok and ChatGPT. The page `process/ai.html` tells what worked and what did not.

## License

MIT. See `LICENSE`.

One exception: Nox, the star character in `img/nox-aude.svg` and `img/nox-aude-head.svg`, belongs to Norte Ventures. It appears here wearing an Aude as a tribute for the Norte Compass case and is not covered by the MIT license.
