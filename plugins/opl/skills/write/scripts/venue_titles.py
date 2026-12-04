"""Pull post titles and scores for subreddits from the public arctic-shift archive and compare hits with duds.

The archive is run by a third party; this script never contacts Reddit. It pages newest-first, paces its
requests, backs off when the archive says to slow down, and caches the pull so a rerun only analyzes.

usage: python venue_titles.py --subreddits ClaudeCode,ClaudeAI [--weeks 5] [--words built,made,plugin]
                              [--cache FILE.json] [--max-requests 120] [--top 30]

Scores are snapshots, so posts younger than three days are left out of the comparison.
"""
import argparse, json, random, re, statistics, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://arctic-shift.photon-reddit.com/api/posts/search"
UA = "venue-title-research/1.0"
FIELDS = "id,title,score,num_comments,created_utc,subreddit,link_flair_text"
PACE, BACKOFF, MAX_MISSES = 2.5, 10, 4
DEFAULT_WORDS = "built,made,wrote,created,open source,plugin,skill,hook,mcp,tool,workflow,show"


def get(params):
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:200]
    except Exception as e:  # reported to the caller, never hidden
        return 0, repr(e)[:200]


def pull(subs, weeks, budget, seen):
    stop_at = time.time() - weeks * 7 * 86400
    calls = 0
    for sub in subs:
        mine = [int(r["created_utc"]) for r in seen.values() if r.get("subreddit", "").lower() == sub.lower()]
        before = min(mine) if mine else None
        misses = 0
        while calls < budget and (before is None or before > stop_at):
            p = {"subreddit": sub, "limit": 100, "sort": "desc", "fields": FIELDS}
            if before:
                p["before"] = before
            status, data = get(p)
            calls += 1
            time.sleep(PACE)
            if status != 200 or isinstance(data, str):
                misses += 1
                print(f"[archive] r/{sub}: HTTP {status} {str(data)[:80]}", file=sys.stderr)
                if misses >= MAX_MISSES:
                    break
                time.sleep(BACKOFF)
                continue
            misses = 0
            rows = data.get("data") or []
            if not rows:
                break
            for r in rows:
                seen[r["id"]] = r
            before = min(int(r["created_utc"]) for r in rows)
        got = sum(1 for r in seen.values() if r.get("subreddit", "").lower() == sub.lower())
        print(f"[archive] r/{sub}: {got} posts", file=sys.stderr)
    return calls


def features(rows):
    t = [r["title"] for r in rows]
    n = len(t) or 1
    share = lambda pat, flags=re.I: sum(bool(re.search(pat, x, flags)) for x in t) / n
    return {
        "posts": len(rows),
        "median title length": statistics.median(len(x) for x in t) if t else 0,
        "opens with I/we built or made": share(r"^\s*(i|we)\s+(built|made|created|wrote)"),
        "first person": share(r"\b(I|my|me)\b", 0),
        "question mark": share(r"\?"),
        "colon or dash split": share(r":| - | – | — "),
        "has a number": share(r"\d"),
        "free or open source": share(r"\bfree\b|open.?source"),
    }


def report(rows, words, top):
    newest = max(int(r["created_utc"]) for r in rows)
    old = [r for r in rows if newest - int(r["created_utc"]) > 3 * 86400 and r.get("title")]
    pat = re.compile(r"\b(" + "|".join(re.escape(w.strip()) for w in words if w.strip()) + r")\b", re.I)
    comp = [r for r in old if pat.search(r["title"])]
    if not comp:
        print("No comparable posts matched the words; try other --words.")
        return
    score = lambda r: r.get("score") or 0
    s_all, s = sorted(map(score, old)), sorted(map(score, comp))
    cut = s[int(len(s) * 0.9)]
    hits = [r for r in comp if score(r) >= max(cut, 3)]
    duds = [r for r in comp if score(r) <= 2 and len(r["title"]) > 25]
    days = (newest - min(int(r["created_utc"]) for r in rows)) / 86400
    print(f"{len(rows)} posts over {days:.0f} days; {len(old)} older than 3 days; {len(comp)} comparable.")
    print(f"All posts: median score {s_all[len(s_all) // 2]}, {sum(x >= 50 for x in s_all) / len(s_all):.1%} reached 50.")
    print(f"Comparable: median {s[len(s) // 2]}, top tenth starts at {cut}, {len(duds) / len(comp):.0%} scored 2 or less.\n")
    print(f"TOP {top} COMPARABLE (score, comments, title)")
    for r in sorted(comp, key=score, reverse=True)[:top]:
        print(f"{score(r):>6} {r.get('num_comments') or 0:>4}c  {r['title'][:140]}")
    random.seed(3)
    print(f"\n{top} RANDOM DUDS of {len(duds)} (score 2 or less)")
    for r in random.sample(duds, min(top, len(duds))):
        print(f"{score(r):>6} {r.get('num_comments') or 0:>4}c  {r['title'][:140]}")
    fh, fd = features(hits), features(duds)
    print(f"\n{'FEATURE':34}{'hits':>8}{'duds':>8}")
    for k in fh:
        fmt = (lambda v: f"{v:8.2f}") if isinstance(fh[k], float) and k != "median title length" else (lambda v: f"{v:8.0f}")
        print(f"{k:34}{fmt(fh[k])}{fmt(fd[k])}")
    print("\nRead the titles before the table: wording mechanics usually explain little, and most posts sink.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--subreddits", required=True)
    ap.add_argument("--weeks", type=float, default=5)
    ap.add_argument("--words", default=DEFAULT_WORDS)
    ap.add_argument("--cache")
    ap.add_argument("--max-requests", type=int, default=120)
    ap.add_argument("--top", type=int, default=30)
    a = ap.parse_args()
    subs = [s.strip() for s in a.subreddits.split(",") if s.strip()]
    cache = Path(a.cache) if a.cache else Path(tempfile.gettempdir()) / ("venue-titles-" + "-".join(subs).lower() + ".json")
    seen = {r["id"]: r for r in json.loads(cache.read_text(encoding="utf-8"))} if cache.exists() else {}
    calls = pull(subs, a.weeks, a.max_requests, seen)
    cache.write_text(json.dumps(list(seen.values()), ensure_ascii=False), encoding="utf-8")
    print(f"[archive] {calls} requests; cache: {cache}", file=sys.stderr)
    if not seen:
        sys.exit("The archive returned nothing; see the messages above.")
    report(list(seen.values()), a.words.split(","), a.top)


if __name__ == "__main__":
    main()
