#!/usr/bin/env python3
"""Fetch RSS feeds and write news.json. Standard library only."""
import json, os, re, sys, html, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
LATER = re.compile(r"\b(plan|plans|project|scheme|to launch|will launch|upcoming|proposed|reform|roadmap|2027|2028|2030|next year|future|long-term|bill|delimitation|policy|investment|ai|climate|summit|talks)\b", re.I)
SOON = re.compile(r"\b(court|verdict|election|poll|tariff|budget|rbi|rate|deadline|strike|ban|law|order|alert|warning|cyclone|rain|fight|title|final|series|announce|announced|schedule|parliament|assembly|minister|cm|pm)\b", re.I)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (DailyBrief personal reader)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()

def clean(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or ""))
    return re.sub(r"\s+", " ", t).strip()

def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    out = []
    for it in root.iter("item"):
        title = clean(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        desc = clean(it.findtext("description"))
        src = clean(it.findtext("source"))
        try:
            dt = parsedate_to_datetime(it.findtext("pubDate"))
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
        except Exception:
            dt = datetime.now(timezone.utc)
        if " - " in title and not src:
            title, src = title.rsplit(" - ", 1)
        elif src and title.endswith(" - " + src):
            title = title[: -len(src) - 3]
        if title and link.startswith("https://"):
            out.append({"t": title, "u": link, "s": desc[:200] if desc != title else "", "src": src or "News", "dt": dt})
    return out

def norm(t): return re.sub(r"[^a-z0-9]", "", t.lower())[:45]

def level(item, idx, now):
    text = item["t"]
    age = now - item["dt"]
    if LATER.search(text) and idx > 1: return "later"
    if idx < 2 and age < timedelta(hours=36): return "now"
    if SOON.search(text): return "soon"
    return "now" if age < timedelta(hours=18) else "soon"

def claude_refine(sections):
    """Optional: ask Claude for one-line summaries and importance. Needs ANTHROPIC_API_KEY."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key: return
    for r, items in sections.items():
        if not items: continue
        lines = "\n".join(f"{i}. {x['t']}" for i, x in enumerate(items))
        prompt = ("For each headline, give a plain one-sentence summary (max 25 words, no hype) and an importance: "
                  "'now' (big today), 'soon' (important this week) or 'later' (will matter in future). "
                  'Reply ONLY with JSON: [{"i":0,"s":"...","l":"now"}]\n\n' + lines)
        body = json.dumps({"model": "claude-haiku-5-5", "max_tokens": 1500,
                           "messages": [{"role": "user", "content": prompt}]}).encode()
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
            "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                text = json.load(resp)["content"][0]["text"]
            for row in json.loads(re.search(r"\[.*\]", text, re.S).group(0)):
                x = items[row["i"]]
                if row.get("s"): x["s"] = row["s"]
                if row.get("l") in ("now", "soon", "later"): x["l"] = row["l"]
        except Exception as e:
            print("Claude step skipped for", r, e, file=sys.stderr)

def main():
    cfg = json.load(open(os.path.join(HERE, "feeds.json")))
    now = datetime.now(timezone.utc)
    sections = {}
    for r, c in cfg.items():
        pool = []
        for url in c["feeds"]:
            try: pool += parse(get(url))
            except Exception as e: print("Feed failed:", url, e, file=sys.stderr)
        pool.sort(key=lambda x: x["dt"], reverse=True)
        seen, items = set(), []
        for x in pool:
            k = norm(x["t"])
            if k in seen or now - x["dt"] > timedelta(days=4): continue
            seen.add(k); items.append(x)
            if len(items) >= c["limit"]: break
        for i, x in enumerate(items): x["l"] = level(x, i, now)
        sections[r] = items
    claude_refine(sections)
    out = []
    for r, items in sections.items():
        for x in items:
            out.append({"r": r, "l": x["l"], "t": x["t"], "s": x["s"], "src": x["src"],
                        "u": x["u"], "p": x["dt"].isoformat()})
    if not out:
        print("No items fetched; keeping old news.json", file=sys.stderr); sys.exit(1)
    json.dump({"updated": now.isoformat(), "items": out}, open(os.path.join(HERE, "news.json"), "w"), ensure_ascii=False, indent=1)
    print("Wrote", len(out), "items")

if __name__ == "__main__": main()
