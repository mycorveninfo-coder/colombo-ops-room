#!/usr/bin/env python3
"""youtube_upload.py - upload the day's finished videos to YouTube (Data API v3, resumable upload, OAuth refresh token).

OFF by default: the workflow only runs this when repo variable PUBLISH_ENABLED == 'true' AND the 3 secrets exist.
Secrets (environment): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN   (get the token once with youtube_get_refresh_token.py)
Privacy: --privacy private|unlisted|public, else env YT_PRIVACY, else "private" (default - nothing public by accident).

Usage:
  python publish/youtube_upload.py --all daily_output               # both videos (Video 1 first)
  python publish/youtube_upload.py --file daily_output/2026-12-15_video1_briefing.mp4
  python publish/youtube_upload.py --all daily_output --dry-run     # print title/description only, no network
Docs: https://developers.google.com/youtube/v3/docs/videos/insert , https://developers.google.com/youtube/v3/guides/using_resumable_upload_protocol
Quota: videos.insert has its own bucket (default 100 uploads/day per project). Stdlib only."""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NAMES, die, find_day_files, metadata, need_env

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"


def access_token():
    cid, csec, rt = need_env("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
    body = urllib.parse.urlencode(dict(client_id=cid, client_secret=csec, refresh_token=rt, grant_type="refresh_token")).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=body), timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        err = e.read().decode(errors="replace")[:300]
        die("token refresh failed (HTTP %s): %s\nIf 'invalid_grant': the refresh token expired/revoked (OAuth app left in 'Testing' = 7-day tokens). Run youtube_get_refresh_token.py again." % (e.code, err))


def upload(path, title, desc, tags, privacy, token):
    size = os.path.getsize(path)
    meta = {
        "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": os.environ.get("YT_CATEGORY_ID", "25"),
                    "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "embeddable": True},
    }
    req = urllib.request.Request(UPLOAD_URL, data=json.dumps(meta).encode(), method="POST", headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"})
    with urllib.request.urlopen(req, timeout=60) as r:
        session = r.headers["Location"]
    data = open(path, "rb").read()
    sent = 0
    for attempt in range(8):
        req = urllib.request.Request(session, data=data[sent:], method="PUT", headers={
            "Authorization": "Bearer " + token, "Content-Type": "video/mp4",
            "Content-Range": "bytes %d-%d/%d" % (sent, size - 1, size)})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 308:  # incomplete -> ask where to resume
                rng = e.headers.get("Range")
                sent = int(rng.split("-")[1]) + 1 if rng else 0
                continue
            if e.code in (500, 502, 503, 504):
                time.sleep(2 ** attempt)
                st = urllib.request.Request(session, data=b"", method="PUT", headers={"Authorization": "Bearer " + token, "Content-Range": "bytes */%d" % size})
                try:
                    with urllib.request.urlopen(st, timeout=60) as r:
                        return json.load(r)
                except urllib.error.HTTPError as e2:
                    if e2.code == 308:
                        rng = e2.headers.get("Range"); sent = int(rng.split("-")[1]) + 1 if rng else 0
                        continue
                    raise
            die("upload failed (HTTP %s): %s" % (e.code, e.read().decode(errors="replace")[:500]))
    die("upload did not complete after retries")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", metavar="OUTDIR", help="upload video1 then video2 from OUTDIR (daily_output)")
    ap.add_argument("--file", help="one mp4 (its .timeline.json and .qa.txt must sit next to it)")
    ap.add_argument("--privacy", choices=["private", "unlisted", "public"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    privacy = a.privacy or os.environ.get("YT_PRIVACY") or "private"
    if privacy not in ("private", "unlisted", "public"):
        die("bad privacy " + privacy)
    jobs = []
    if a.all:
        jobs = [(n,) + find_day_files(a.all, n) for n in NAMES]
    elif a.file:
        n = [x for x in NAMES if a.file.endswith(x + ".mp4")]
        if not n:
            die("file name must end with one of " + str(NAMES))
        jobs = [(n[0],) + find_day_files(os.path.dirname(a.file) or ".", n[0])]
    else:
        ap.error("give --all or --file")
    token = None if a.dry_run else access_token()
    log = []
    for name, mp4, T, qa in jobs:
        title, desc, tags = metadata(name, T)
        print("== %s  [%s]\nTITLE: %s\n%s\n" % (mp4, privacy, title, desc))
        if a.dry_run:
            continue
        res = upload(mp4, title, desc, tags, privacy, token)
        vid = res.get("id"); st = res.get("status", {}).get("privacyStatus")
        print("UPLOADED %s -> https://youtu.be/%s (privacy reported by YouTube: %s)" % (name, vid, st))
        if st != privacy:
            print("WARNING: YouTube set privacy '%s' instead of '%s' (unverified project / account setting?) - see docs/NEXT_PHASE_PUBLISHING.md" % (st, privacy))
        log.append(dict(name=name, file=os.path.basename(mp4), id=vid, privacy=st))
    if log:
        with open(os.environ.get("PUBLISH_LOG", "publish_log.jsonl"), "a") as f:
            for x in log:
                f.write(json.dumps(dict(platform="youtube", time=time.strftime("%Y-%m-%dT%H:%M:%S%z"), **x)) + "\n")


if __name__ == "__main__":
    main()
