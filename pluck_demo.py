#!/usr/bin/env python3
"""Pluck MCP + x402 starter: call Pluck's FREE /api/v1 preview endpoints.

Pluck (https://plucklive.com) exposes 16 pay-per-call APIs over x402 v2
(Base USDC) and Tempo MPP. The same endpoints have free /api/v1 preview
mirrors - no wallet, no payment, no API key needed (5 free calls per
endpoint per day; see the X-Pluck-Free-Remaining response header).

Live output captured 2026-12-09 (see examples/):
  $ python3 pluck_demo.py --hook "Stop scrolling if your phone dies before lunch"
  $ python3 pluck_demo.py --url https://example.com

Usage:
  python3 pluck_demo.py --hook "Your TikTok Shop opening hook"
  python3 pluck_demo.py --url https://example.com
  python3 pluck_demo.py --hook "..." --url https://example.com --out examples/live.json
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

BASE = "https://plucklive.com/api/v1"


def get(path, params):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        free = resp.headers.get("X-Pluck-Free-Remaining")
        data = json.loads(resp.read().decode("utf-8"))
    return data, free


def main():
    ap = argparse.ArgumentParser(description="Pluck free-preview demo")
    ap.add_argument("--hook", help="TikTok Shop opening hook to score")
    ap.add_argument("--url", help="URL to fetch as Markdown / audit for SEO")
    ap.add_argument("--out", help="Write combined JSON output to this file")
    args = ap.parse_args()
    if not args.hook and not args.url:
        ap.error("pass --hook and/or --url")
    result = {}
    if args.hook:
        data, free = get("/score-hook", {"hook": args.hook})
        result["score_hook"] = data
        print(f"[score-hook] score={data.get('score')} verdict={data.get('verdict')} "
              f"latencyMs={data.get('latencyMs')} freeRemaining={free}")
        print(json.dumps(data, indent=2))
    if args.url:
        data, free = get("/url-markdown", {"url": args.url})
        result["url_markdown"] = data
        print(f"[url-markdown] title={data.get('title')!r} wordCount={data.get('wordCount')} "
              f"freeRemaining={free}")
        print(json.dumps(data, indent=2)[:800])
        audit, free2 = get("/seo-meta-audit", {"url": args.url})
        result["seo_meta_audit"] = audit
        print(f"[seo-meta-audit] grade={audit.get('grade')} seoGeoScore={audit.get('seoGeoScore')} "
              f"freeRemaining={free2}")
        print(json.dumps({k: audit.get(k) for k in
                          ("grade", "seoGeoScore", "title", "h1Count", "hasOpenGraph")}, indent=2))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2, ensure_ascii=False)
        print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
