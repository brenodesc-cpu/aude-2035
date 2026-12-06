# Aude, a company for 2035

Aude is a fictional company, created in December 2026 for the second phase of the Norte Compass program. The brief: pick a problem that will matter in 2035 and design a company to solve it.

In 2035 the agent does the mental work, the mind weakens from lack of use, and you can neither describe the loss nor look after it.

Aude is a small piece worn behind the ear. It reads how your mind is doing, all day and all night: reasoning, attention, fatigue, sleep, stress and recovery, each against your own average. It never reads what you think. Aude tells you what to do about it today ("be asleep by 22:30", "put the hard thing between 9 and 11"). With your permission the recommendation goes to the agent you already have, and the agent arranges your day around it. Short training sessions without the agent, with real activities such as long reading or an instrument, raise five capacities you watch go up over the months.

Aude is for people paid to think: lawyers, doctors, engineers, analysts. It is founded in 2033 and opens to members on March 5, 2035, at US$ 29 a month with the piece included. The first 30 days are free, and you pay if you keep it.

Everything about Aude is invented: the company, the people, the 2035 headlines and the numbers. Every real fact on the site has its source on the sources page.

## What is inside

- `index.html`: the case panel, the entry point.
- `aude/`: the Aude website as it would look in 2035, with how it works, membership, business model and market size, the road to 2035 in invented headlines, a launch article dated 2035, an app prototype, a page written for AI agents and the sources.
- `brand/`: the brand book.
- `process/`: how the case was built, the ideas that were dropped, the research and how AI was used.
- `mcp/` and `api/mcp.py`: a sample MCP connector, so an AI agent can read Aude's recommendations and arrange the day around them. See `mcp/README.md`.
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
