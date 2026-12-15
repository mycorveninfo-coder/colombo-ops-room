"""Shared helpers for the publishing scripts (stdlib only - no extra dependencies).
Never prints secrets. Reads the day's finished files from daily_output/ (made by run_daily.sh)."""
import glob, json, os, re, sys

BRAND = os.environ.get("BRAND_NAME", "Colombo Ops Room")
NAMES = ("video1_briefing", "video2_sector_report")


def die(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def need_env(*names):
    miss = [n for n in names if not os.environ.get(n)]
    if miss:
        die("missing environment variable(s): " + ", ".join(miss) + " (set them as GitHub Actions secrets; never in files)")
    return [os.environ[n] for n in names]


def find_day_files(outdir, name):
    """Return (mp4, timeline_json, qa_txt) for the newest day of <name> in outdir. Refuses anything without QA PASS."""
    vids = sorted(glob.glob(os.path.join(outdir, "*_%s.mp4" % name)))
    vids = [v for v in vids if "FAILED_QA" not in v]
    if not vids:
        die("no finished %s mp4 in %s" % (name, outdir))
    mp4 = vids[-1]
    base = mp4[:-4]
    tl, qa = base + ".timeline.json", base + ".qa.txt"
    if not os.path.exists(qa) or "QA PASS" not in open(qa).read():
        die("%s has no 'QA PASS' in %s - refusing to publish" % (mp4, qa))
    if not os.path.exists(tl):
        die("timeline file missing: " + tl)
    return mp4, json.load(open(tl)), qa


def pct(x):
    x = round(x, 2)
    return ("+" if x > 0 else "") + "%.2f%%" % x


def day_text(T):
    # asOf like "15 DEC 2026 14:57 SLT" -> "15 Dec 2026"
    d = T["asOf"].split(" ")[:3]
    return "%s %s %s" % (d[0], d[1].title(), d[2])


def metadata(name, T):
    """Title (<=100 chars), description and tags built ONLY from the day's timeline (real data)."""
    day = day_text(T)
    shots = {s["id"]: s for s in T["shots"]}
    facts = [re.sub(r"^(Yes sir\.|Copy, Commander\.|Yes, Commander\.)\s*", "", l["cap"]) for l in T["lines"]
             if l["role"] == "OPERATOR" and re.search(r"\d", l["cap"])]
    if name == "video1_briefing":
        a = shots["aspi"]["payload"]["change"].split()[0]
        title = "CSE Daily Briefing %s | ASPI %s | %s #Shorts" % (day, a, BRAND)
        other = "Next video: CSE Sector Report."
    else:
        g = [s for s in T["shots"] if s["id"] == "g0"]
        top = (" | Top sector: %s %s" % (g[0]["payload"]["name"], g[0]["payload"]["value"])) if g else ""
        title = "CSE Sector Report %s%s #Shorts" % (day, top)
        if len(title) > 100:
            title = "CSE Sector Report %s | %s #Shorts" % (day, BRAND)
        other = "Previous video: CSE Daily Briefing."
    title = title[:100]
    desc = "\n".join([
        "Colombo Stock Exchange (CSE) market close - %s." % day,
        "",
        *["- " + f for f in facts[:12]],
        "",
        other,
        "",
        "Not financial advice. For information only.",
        "Data: CSE.lk (Colombo Stock Exchange public market data), %s." % T["asOf"],
        "",
        "#Shorts #CSE #ColomboStockExchange #SriLanka #ASPI #StockMarket",
    ])
    tags = ["CSE", "Colombo Stock Exchange", "Sri Lanka", "ASPI", "S&P SL20", "stock market", "Shorts", BRAND]
    return title, desc, tags
