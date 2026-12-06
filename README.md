# Aude, a company for 2035

Aude is a fictional company, created in December 2026 for the second phase of the Norte Compass program. The brief: pick a problem that will matter in 2035 and design a company to solve it.

In 2035 the agent does the mental work, the mind weakens from lack of use, and you can neither describe the loss nor look after it. Aude is a wearable for your mind. A piece behind your ear reads how much your mind worked and how well it rested, a 3-minute check shows how sharp it is, and you train it outside work.

The piece reads sleep at night (Rest) and mental effort during the day (Load, minutes of hard thinking against your own average). It logs exercise and does not read thoughts. The morning check gives Form: you find the one fact Aude changed in a text from your own day, explain from memory a decision you made yesterday, and solve one small problem before you see any answer. Every three months a 45-minute test runs in an Aude room with a coach present. The training is effort on purpose: something hard done with your own head, outside work, counted by the piece. A weekly class in an Aude room is an optional plan.

Aude is for people paid to think: lawyers, doctors, engineers, analysts. It is founded in 2033 and opens to members on March 5, 2035. You use the piece for 30 days and pay if you keep it. Plans cost US$ 29 and US$ 89 a month in 2035 dollars; the class starts in São Paulo.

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
