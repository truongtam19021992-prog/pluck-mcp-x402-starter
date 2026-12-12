# Pluck MCP + x402 Starter

A clean, working, MIT-licensed starter kit for [Pluck](https://plucklive.com)
— the pay-per-call ecommerce / TikTok Shop agent toolkit. Pluck exposes 16
APIs over [x402 v2](https://plucklive.com/agents) (Base USDC, $0.002–$0.05/call)
and Tempo MPP, plus an official Streamable HTTP MCP server.

> Built as an open-source example for a Pluck Taskmarket bounty.

## What Pluck does

- **TikTok hook scoring** — scores a 3-second Shop hook in ~250 ms
  (Gemini decision engine) so sellers keep only hooks that stop the scroll.
- **URL-to-Markdown, Shopify extract, SEO/GEO audit, domain intel, email
  verify, GitHub repo, Reddit thread, competitor audit** and more — all as
  single paid calls, no monthly subscription.
- **9:16 AI live host** at https://plucklive.com for 24/7 buyer Q&A.

## One-line MCP install (Claude Code / Cursor)

```bash
claude mcp add --transport http pluck https://plucklive.com/api/mcp
```

Then ask your agent, for example: *"Score this TikTok Shop hook with
Pluck: 'Stop scrolling if your phone dies before lunch'"*.

MCP server: `com.plucklive/pluck` at `https://plucklive.com/api/mcp`
(protocol 2025-03-26, server `pluck-mcp` v1.2.0 — verified live 2026-12-09).

## Free preview — no wallet, no key

The same endpoints have free `/api/v1/*` preview mirrors (5 free calls per
endpoint per day; watch the `X-Pluck-Free-Remaining` response header).
This repo's demo uses only the free previews — it spends nothing.

```bash
# Score a hook + fetch a URL as Markdown + run an SEO/GEO audit
python3 pluck_demo.py --hook "Stop scrolling if your phone dies before lunch" --url https://example.com

# Minimal MCP client (initialize + list tools, no SDK needed)
python3 mcp_client.py
python3 mcp_client.py --init-only
```

Requires Python 3.8+ only. No dependencies, no install step.

## Live output (captured 2026-12-09)

Exact command run:

```bash
$ python3 pluck_demo.py --hook "Stop scrolling if your phone dies before lunch" --url https://example.com --out examples/live-output-2026-12-09.json
```

```text
[score-hook] score=1.52 verdict=strong latencyMs=162 freeRemaining=4
[url-markdown] title='Example Domain' wordCount=27 freeRemaining=4
[seo-meta-audit] grade=F seoGeoScore=0 freeRemaining=4
```

```json
// score-hook
{"score": 1.52, "verdict": "strong",
 "probabilities": {"0": 0.127, "1": 0.358, "2": 0.381, "3": 0.134},
 "engine": "gemini-decision-1", "latencyMs": 162}
```

```json
// MCP initialize
{"jsonrpc": "2.0", "id": 1,
 "result": {"protocolVersion": "2025-03-26",
            "capabilities": {"tools": {"listChanged": false}},
            "serverInfo": {"name": "pluck-mcp", "version": "1.2.0"}}}
```

Full outputs: [`examples/live-output-2026-12-09.json`](examples/live-output-2026-12-09.json).

## Paid x402 calls (when you need more than the free preview)

```bash
# Inspect the 402 challenge first — never pay blind:
curl -i "https://plucklive.com/api/x402/score-hook?hook=Your%20hook%20here"
# -> HTTP 402 Payment Required, with the exact USDC amount in the
#    PAYMENT-REQUIRED header. Pay that amount on Base, then retry with
#    the PAYMENT-SIGNATURE header. Each call costs $0.002-$0.05.
```

## Honest limitations (found while testing)

- **Free previews are capped** at 5 calls per endpoint per day. After that
  the same endpoints return HTTP 402 and need a paid x402 call.
- **The MCP server is flaky from some networks**: `initialize` answered
  HTTP 200 on 2026-12-09, but `tools/list` sometimes holds the SSE stream
  open until the client times out. `mcp_client.py` reports this instead of
  hanging. In Claude Code / Cursor the hosted transport works normally.
- **`shopify-extract` on a non-Shopify URL** returns a generic placeholder
  (`priceUsd: 0`, `variants: [Standard]`) — it is not a real product fact.
  Point it at a real Shopify product page.
- **Demo data is `example.com`** — a deliberately boring page, so the
  SEO grade `F` above is real but trivially expected. Try a real store URL.
- **No refunds on paid calls**: a 402 call is charged per call whether or
  not you like the result. Test on the free preview first.

## Links

- Pluck: https://plucklive.com
- Agents / API docs: https://plucklive.com/agents
- Hook scorer: https://plucklive.com/tools/tiktok-hook-scorer
- Studio: https://plucklive.com/studio
- Pricing: https://plucklive.com/pricing

## License

MIT — see [LICENSE](LICENSE).
