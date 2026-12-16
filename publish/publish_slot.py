#!/usr/bin/env python3
"""publish_slot.py - timed, idempotent PUBLIC publishing of the day's CSE Operations Room videos.

Added 16 Dec 2026 (owner approved automatic public posting). Called by .github/workflows/publish-slots.yml.
The daily render workflow (daily-videos) only MAKES the videos and uploads them as artifact daily-videos-<run_id>.
This script posts them later, one video per slot:
  slot1   -> Video 1 Daily Briefing   (19:07 SLT cron)
  slot2   -> Video 2 Sector Report    (21:07 SLT cron)
  catchup -> anything from today that a slot missed (22:41 SLT cron)

Steps: find today's daily-videos run -> download its artifact -> verify (QA PASS, file date = today SLT,
timeline date = today, design v2 = 60 fps) -> post the slot's video to YouTube, Instagram and the Facebook Page.
Each (date, video, platform) gets a marker tag  published/<date>/<video>/<platform>  BEFORE the upload starts,
so a video is never posted twice, even if a job is re-run or two jobs overlap. If an upload fails, the job
turns red (GitHub emails the owner) and the marker stays: check the platform before removing a marker.

Skipped quietly (exit 0): publishing switched off, no trading day / holiday, render failed, stale date.
Exit 1: a platform upload failed, or the render was still not finished by the cut-off time.
Dry run (--dry-run): finds, downloads and checks the files and prints the titles/captions. No network calls to
YouTube/Meta, no markers, nothing posted. --date lets a dry run look at an earlier day's artifacts.
Stdlib only. Never prints secrets."""
import argparse, datetime as dt, glob, json, os, shutil, subprocess, sys, time, urllib.error, urllib.request
from zoneinfo import ZoneInfo

SLT = ZoneInfo("Asia/Colombo")
REPO = os.environ.get("GITHUB_REPOSITORY", "mycorveninfo-coder/colombo-ops-room")
RENDER_WF = "daily.yml"
VIDEOS = {"slot1": "video1_briefing", "slot2": "video2_sector_report"}
PLATFORMS = ("youtube", "instagram", "facebook")
FIRST_DATE = os.environ.get("PUBLISH_FIRST_DATE", "2026-12-17")   # first day that may be posted (16 Dec render used old design)
POLL_S = int(os.environ.get("PUBLISH_POLL_S", "120"))
# give-up times (SLT, minutes after midnight) when today's render is still running / not started
CUTOFF = {"slot1": 20 * 60 + 45, "slot2": 22 * 60 + 30, "catchup": 23 * 60 + 15}
GAP_MIN = int(os.environ.get("PUBLISH_GAP_MIN", "90"))            # catch-up keeps >= 90 min between Video 1 and Video 2
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def log(msg):
    print("[%s SLT] %s" % (dt.datetime.now(SLT).strftime("%H:%M:%S"), msg), flush=True)


def summary(msg):
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a") as f:
            f.write(msg + "\n")


def gh_api(method, path, body=None, ok404=False):
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    url = path if path.startswith("http") else "https://api.github.com/repos/%s%s" % (REPO, path)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json", "Content-Type": "application/json",
        **({"Authorization": "Bearer " + tok} if tok else {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            b = r.read()
            return json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        if e.code == 404 and ok404:
            return None
        raise RuntimeError("GitHub API %s %s -> HTTP %s: %s" % (method, path, e.code, e.read().decode(errors="replace")[:300]))


def utc(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


# ---------------- markers (annotated tags) ----------------
def marker_name(date, video, platform):
    return "published/%s/%s/%s" % (date, video, platform)


def marker_get(date, video, platform):
    """Return marker info dict, or None. Raises on unexpected API errors (fail closed: never post when unsure)."""
    ref = gh_api("GET", "/git/ref/tags/" + marker_name(date, video, platform), ok404=True)
    if ref is None:
        return None
    info = {"exists": True, "time": None, "status": "unknown"}
    if ref["object"]["type"] == "tag":
        t = gh_api("GET", "/git/tags/" + ref["object"]["sha"])
        try:
            m = json.loads(t.get("message", "{}"))
            info.update(m)
        except ValueError:
            pass
        info["time"] = t.get("tagger", {}).get("date")
    return info


def marker_create(date, video, platform, status):
    head = gh_api("GET", "/git/ref/heads/main")["object"]["sha"]
    now = dt.datetime.now(dt.timezone.utc)
    msg = json.dumps({"status": status, "video": video, "platform": platform, "date": date,
                      "run": os.environ.get("GITHUB_RUN_ID", "local")})
    t = gh_api("POST", "/git/tags", {"tag": marker_name(date, video, platform), "message": msg, "object": head,
                                     "type": "commit", "tagger": {"name": "colombo-ops-room-bot",
                                     "email": "dailyinfocse@gmail.com", "date": now.strftime("%Y-%m-%dT%H:%M:%SZ")}})
    gh_api("POST", "/git/refs", {"ref": "refs/tags/" + marker_name(date, video, platform), "sha": t["sha"]})


def claim(date, video, platform):
    """Create the marker. False if it already exists (claimed by another job) or cannot be created."""
    try:
        marker_create(date, video, platform, "started")
        return True
    except Exception as e:
        log("WARNING: could not claim %s (%s) - not posting" % (marker_name(date, video, platform), e))
        return False


def marker_update(date, video, platform, status):
    try:
        gh_api("DELETE", "/git/refs/tags/" + marker_name(date, video, platform))
        marker_create(date, video, platform, status)
    except Exception as e:   # the 'started' marker still blocks a repost
        log("WARNING: could not update marker status: %s" % e)


# ---------------- finding today's render ----------------
def render_runs(date, dry=False):
    """daily-videos runs created on <date> (SLT). Live: only runs of main. Dry run: any branch (test renders)."""
    runs = gh_api("GET", "/actions/workflows/%s/runs?per_page=60" % RENDER_WF).get("workflow_runs", [])
    out = []
    for r in runs:
        d = utc(r["created_at"]).astimezone(SLT).date().isoformat()
        if d == date and (dry or r.get("head_branch") == "main"):
            out.append(r)
    return out


def artifacts_of(run_id):
    arts = gh_api("GET", "/actions/runs/%d/artifacts" % run_id).get("artifacts", [])
    return [a for a in arts if a["name"] == "daily-videos-%d" % run_id and not a.get("expired")]


def download(run_id, dest):
    """Download artifact daily-videos-<run_id> through the GitHub API (zip) - no dependency on gh."""
    import io, zipfile
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest, exist_ok=True)
    arts = artifacts_of(run_id)
    if not arts:
        raise RuntimeError("artifact daily-videos-%d not found" % run_id)
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    url = "https://api.github.com/repos/%s/actions/artifacts/%d/zip" % (REPO, arts[0]["id"])
    last = None
    for attempt in range(4):
        try:
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *a, **k):
                    return None
            req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                       **({"Authorization": "Bearer " + tok} if tok else {})})
            try:   # the API answers 302 to a signed blob URL, which must be fetched WITHOUT the GitHub token
                urllib.request.build_opener(NoRedirect).open(req, timeout=60)
                raise RuntimeError("expected a redirect from the artifact download")
            except urllib.error.HTTPError as e:
                if e.code not in (301, 302, 303, 307) or not e.headers.get("Location"):
                    raise
                blob = e.headers["Location"]
            with urllib.request.urlopen(blob, timeout=300) as r:
                data = r.read()
            zipfile.ZipFile(io.BytesIO(data)).extractall(dest)
            break
        except Exception as e:
            last = e
            log("artifact download attempt %d failed: %s" % (attempt + 1, e))
            time.sleep(15)
    else:
        raise RuntimeError("could not download artifact: %s" % last)
    sub = os.path.join(dest, "daily_output")
    return sub if os.path.isdir(sub) else dest


def probe_fps(mp4):
    try:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                            "-of", "csv=p=0", mp4], capture_output=True, text=True, timeout=60).stdout.strip()
        n, d = o.splitlines()[0].strip().strip(",").split("/")[:2]
        return float(n) / float(d)
    except Exception:
        return 0.0


MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def verify(outdir, video, date):
    """Return (ok, reason, mp4)."""
    mp4 = os.path.join(outdir, "%s_%s.mp4" % (date, video))
    if os.path.exists(os.path.join(outdir, "%s_%s.FAILED_QA.mp4" % (date, video))):
        return False, "video failed QA", None
    if not os.path.exists(mp4):
        others = sorted(os.path.basename(x) for x in glob.glob(os.path.join(outdir, "*_%s*.mp4" % video)))
        return False, "no %s for %s in the artifact (found: %s)" % (video, date, others or "none"), None
    qa = mp4[:-4] + ".qa.txt"
    if not os.path.exists(qa) or "QA PASS" not in open(qa).read():
        return False, "no QA PASS for %s" % os.path.basename(mp4), None
    tl = mp4[:-4] + ".timeline.json"
    if not os.path.exists(tl):
        return False, "timeline missing", None
    asof = json.load(open(tl)).get("asOf", "").split(" ")
    d = dt.date.fromisoformat(date)
    want = "%02d %s %d" % (d.day, MONTHS[d.month - 1], d.year)
    if " ".join(asof[:3]).upper() != want:
        return False, "timeline date '%s' is not %s" % (" ".join(asof[:3]), want), None
    fps = probe_fps(mp4)
    if abs(fps - 60) > 0.5:
        return False, "%s is %.0f fps, not design v2 (60 fps) - refusing to publish an old-design video" % (os.path.basename(mp4), fps), None
    return True, "QA PASS, date %s, %.0f fps" % (date, fps), mp4


def locate(date, slot, dry, video):
    """Wait for today's render if needed. Return (outdir or None, reason)."""
    dest = os.path.join(ROOT, "publish_dl")
    while True:
        runs = render_runs(date, dry)
        if dry:   # newest successful artifact of that day that holds the slot's video in design v2 (60 fps)
            good_all = sorted([r for r in runs if r["status"] == "completed" and r["conclusion"] == "success" and artifacts_of(r["id"])],
                              key=lambda r: r["created_at"], reverse=True)
            for r in good_all:
                od = download(r["id"], dest)
                if verify(od, video, date)[0]:
                    log("dry run: using render run %d (branch %s, %s)" % (r["id"], r["head_branch"], r["event"]))
                    return od, "run %d" % r["id"]
            if good_all:
                r = good_all[0]
                log("dry run: no v2 artifact found; using newest artifact, run %d (branch %s)" % (r["id"], r["head_branch"]))
                return download(r["id"], dest), "run %d" % r["id"]
            return None, "dry run: no successful render artifact for %s" % date
        good = [r for r in runs if r["status"] == "completed" and r["conclusion"] == "success" and artifacts_of(r["id"])]
        if good:
            r = sorted(good, key=lambda r: r["created_at"])[-1]
            log("today's render: run %d (%s, started %s SLT)" % (r["id"], r["event"], utc(r["created_at"]).astimezone(SLT).strftime("%H:%M")))
            return download(r["id"], dest), "run %d" % r["id"]
        active = [r for r in runs if r["status"] != "completed"]
        failed = [r for r in runs if r["status"] == "completed" and r["conclusion"] != "success"]
        now = dt.datetime.now(SLT)
        mins = now.hour * 60 + now.minute
        if dry:
            return None, "dry run: no successful render artifact for %s" % date
        if active:
            why = "today's render run %d is still %s" % (active[0]["id"], active[0]["status"])
        elif failed and not [r for r in runs if r["conclusion"] == "success"]:
            return None, "SKIP: today's render run failed (run %d) - nothing to publish" % failed[0]["id"]
        elif runs:
            return None, "SKIP: today's render made no videos (no trading day / holiday)"
        else:
            why = "today's render run has not started yet (GitHub cron delay)"
        if mins >= CUTOFF[slot] or now.date().isoformat() != date:
            if not runs and not active:
                return None, "SKIP: no render run today by the cut-off (holiday or schedule disabled)"
            log("GIVE UP: %s, cut-off reached" % why)
            sys.exit(1)
        log("%s - checking again in %d s" % (why, POLL_S))
        time.sleep(POLL_S)


# ---------------- publishing ----------------
def upload_cmd(platform, outdir, video, dry):
    py = sys.executable
    if platform == "youtube":
        mp4 = sorted(glob.glob(os.path.join(outdir, "*_%s.mp4" % video)))[-1]
        cmd = [py, os.path.join(HERE, "youtube_upload.py"), "--file", mp4]
    elif platform == "instagram":
        cmd = [py, os.path.join(HERE, "instagram_reel.py"), "--all", outdir, "--only", video]
    else:
        cmd = [py, os.path.join(HERE, "facebook_reel.py"), "--all", outdir, "--only", video]
    if dry:
        cmd.append("--dry-run")
    return cmd


def publish_video(date, video, outdir, dry, platforms):
    failed = []
    for p in platforms:
        m = marker_get(date, video, p)
        if m and not dry:
            log("%s / %s: already handled (marker %s, status %s) - not posting again" % (video, p, marker_name(date, video, p), m.get("status")))
            if m.get("status") != "done":
                log("WARNING: %s / %s was claimed earlier but not confirmed (status %s). Check the platform by hand." % (video, p, m.get("status")))
                summary("- WARNING: %s → %s marker status %s (check the platform)" % (video, p, m.get("status")))
            continue
        if not dry and not claim(date, video, p):
            failed.append(p)
            continue
        env = dict(os.environ, PUBLISH_LOG=os.path.join(ROOT, "publish_log.jsonl"))
        log("%s%s / %s: %s" % ("DRY RUN " if dry else "", video, p, "checking" if dry else "uploading"))
        rc = subprocess.run(upload_cmd(p, outdir, video, dry), env=env, cwd=ROOT).returncode
        if dry:
            if rc:
                failed.append(p)
            continue
        if rc == 0:
            marker_update(date, video, p, "done")
            log("%s / %s: PUBLISHED" % (video, p))
            summary("- %s → %s: published" % (video, p))
        else:
            marker_update(date, video, p, "failed")
            failed.append(p)
            log("ERROR: %s / %s upload failed (exit %d). Marker kept so it is not retried blindly." % (video, p, rc))
            summary("- %s → %s: FAILED (exit %d)" % (video, p, rc))
    return failed


def video1_done_time(date):
    ts = []
    for p in PLATFORMS:
        m = marker_get(date, "video1_briefing", p)
        if m and m.get("time"):
            ts.append(utc(m["time"]))
    return max(ts) if ts else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True, choices=["slot1", "slot2", "catchup"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--date", help="dry run only: look at this day's artifacts (YYYY-MM-DD)")
    ap.add_argument("--platforms", default=",".join(PLATFORMS))
    a = ap.parse_args()
    dry = a.dry_run
    platforms = [p for p in a.platforms.split(",") if p in PLATFORMS]
    today = dt.datetime.now(SLT).date().isoformat()
    date = today
    if a.date and a.date != today:
        if not dry:
            sys.exit("ERROR: --date is only allowed with --dry-run")
        date = a.date
    log("slot=%s date=%s dry_run=%s PUBLISH_ENABLED=%s YT_PRIVACY=%s" % (a.slot, date, dry, os.environ.get("PUBLISH_ENABLED", ""), os.environ.get("YT_PRIVACY", "")))
    if not dry and os.environ.get("PUBLISH_ENABLED") != "true":
        log("SKIP: publishing is switched off (repo variable PUBLISH_ENABLED is not 'true').")
        return
    if not dry and date < FIRST_DATE:
        log("SKIP: %s is before the first publishing day %s." % (date, FIRST_DATE))
        return

    if a.slot == "slot1":
        todo = ["video1_briefing"]
    elif a.slot == "slot2":   # Video 1 first only if slot 1 missed it (late render)
        todo = ["video2_sector_report"]
        if not dry and all(marker_get(date, "video1_briefing", p) is None for p in platforms):
            todo = ["video1_briefing", "video2_sector_report"]
    else:
        todo = ["video1_briefing", "video2_sector_report"]
    if dry and a.slot == "slot2":
        todo = ["video2_sector_report"]
    if not dry:   # idempotency shortcut: nothing left to do?
        pend = [v for v in todo if any(marker_get(date, v, p) is None for p in platforms)]
        if not pend:
            log("SKIP: everything for this slot is already posted today.")
            return

    outdir, why = locate(date, a.slot, dry, todo[0])
    if outdir is None:
        log(why)
        summary("- " + why)
        return
    log("files: " + ", ".join(sorted(os.listdir(outdir))))

    failed = []
    bad = []
    for v in todo:
        ok, reason, mp4 = verify(outdir, v, date)
        log("%s: %s (%s)" % (v, "OK" if ok else "NOT PUBLISHABLE", reason))
        summary("- %s: %s (%s)" % (v, "OK" if ok else "NOT PUBLISHABLE", reason))
        if not ok:
            bad.append(v)
            continue
        if a.slot in ("catchup", "slot2") and v == "video2_sector_report" and not dry:
            t1 = video1_done_time(date)
            if t1:
                wait = GAP_MIN * 60 - (dt.datetime.now(dt.timezone.utc) - t1).total_seconds()
                if wait > 0:
                    log("waiting %d min so Video 2 follows Video 1 by at least %d min" % (wait // 60 + 1, GAP_MIN))
                    time.sleep(wait)
        failed += publish_video(date, v, outdir, dry, platforms)
    if dry:
        log("DRY RUN finished: nothing was posted, no markers written." + (" Problems: %s" % failed if failed else ""))
    if failed or (dry and bad):
        sys.exit(1)


if __name__ == "__main__":
    main()
