"""Refresh videos.json from the Shorts feeds of the channels in channels.json.
Uses only YouTube's public RSS feeds and its oEmbed check (which says whether a video may be played on other sites)."""
import json, re, pathlib, datetime, urllib.request, urllib.error, urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).parent
NS = {"a": "http://www.w3.org/2005/Atom", "y": "http://www.youtube.com/xml/schemas/2015"}
NEWS_DAYS, KEEP = 5, 40          # news goes stale; other topics keep the newest 40 per channel
# Titles with these words are usually promos, entertainment or sport rather than lessons.
SKIP = re.compile(r"\b(trailer|merch|giveaway|subscribe|livestream|live now|behind the scenes|out now|new episode|premieres?|recipes?|cocktails?|"
                  r"celebrit\w+|box office|red carpet|nfl|nba|premier league|goal|teaser|advent|sale|gift guide|bloopers?|tour dates|tickets?|kardashian|taylor swift|paid content|presented by|sponsored|patreon|store|props from|franchise|jigsaw|poster|books of|subscribers|santa|carols?|nativity|merry christmas|holiday tree|elephants|royals|away game|get unready|daily wrap|warmup|dogs dogs|actor|diplo|fun facts|safari experience|free money|best gift|must try|in the field|into the field)\b", re.I)

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=12) as r:
        return r.read()

def feed(c):
    try:
        root = ET.fromstring(get("https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH" + c["id"][2:]))
    except Exception as e:
        return c, None, str(e)
    return c, [{"v": e.find("y:videoId", NS).text, "h": re.sub(r"\s*#\w+", "", e.find("a:title", NS).text).strip(),
                "d": e.find("a:published", NS).text[:10], "c": c["name"], "t": c["topic"]} for e in root.findall("a:entry", NS)], None

def playable(v):
    """True / False from YouTube's answer, None when it could not be checked."""
    try:
        get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote("https://www.youtube.com/watch?v=" + v["v"], safe=""))
        return True
    except urllib.error.HTTPError as e:
        return False if e.code in (401, 403, 404) else None
    except Exception:
        return None

def update():
    channels, out = json.loads((HERE/"channels.json").read_text("utf-8")), HERE/"videos.json"
    old = json.loads(out.read_text("utf-8"))["items"] if out.exists() else []
    hidden = set(json.loads((HERE/"blocked.json").read_text("utf-8")))   # videos judged not educational
    known, names, today = {x["v"] for x in old} | hidden, {c["name"] for c in channels}, datetime.date.today()
    with ThreadPoolExecutor(6) as p:
        got = list(p.map(feed, channels))
        fresh = [v for _, vs, _ in got for v in vs or [] if v["h"] and not SKIP.search(v["h"]) and v["v"] not in known]
        ok = list(p.map(playable, fresh))
    blocked = sum(x is False for x in ok)
    pool = [v for v, x in zip(fresh, ok) if x] + [x for x in old if x["c"] in names and x["v"] not in hidden and not SKIP.search(x["h"])]
    pool.sort(key=lambda v: v["d"], reverse=True)
    keep, n = [], {}
    for v in pool:
        if v["t"] == "news" and (today - datetime.date.fromisoformat(v["d"])).days > NEWS_DAYS: continue
        n[v["c"]] = n.get(v["c"], 0) + 1
        if n[v["c"]] <= KEEP: keep.append(v)
    errors = [f"{c['name']}: {e}" for c, vs, e in got if vs is None]
    if not keep: raise SystemExit("No videos found; kept the old list. " + "; ".join(errors))
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps({"ts": datetime.datetime.now().isoformat(timespec="seconds"), "items": keep}, ensure_ascii=False, indent=0), "utf-8")
    tmp.replace(out)
    print(f"{len(keep)} videos, {sum(bool(x) for x in ok)} new, {blocked} can't play outside YouTube, {ok.count(None)} unchecked" + ("; problems: " + "; ".join(errors) if errors else ""))

if __name__ == "__main__":
    update()
