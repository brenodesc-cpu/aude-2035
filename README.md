# Aude, a company for 2035

Aude is a fictional company, created in December 2026 for the second phase of the Norte Compass program. The brief: pick a problem that will matter in 2035 and design a company to solve it.

By 2035 most people have an AI agent that works, buys and decides for them, and the brain falls out of use. Aude is the wearable for your brain, with gyms to train it. Every morning a 3-minute check gives Form, the main number, read against your own last 90 days. The small piece behind the ear reads your sleep (Rest), and Load counts your training minutes in Aude this week. The goal is a mind kept in shape for the decisions that are yours.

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
