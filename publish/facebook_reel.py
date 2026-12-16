#!/usr/bin/env python3
"""facebook_reel.py - publish the day's finished videos as Facebook Page Reels (official Graph API "Reels Publishing API").

OFF by default: the workflow only runs this when repo variable PUBLISH_ENABLED == 'true' AND FB_PAGE_ID + FB_PAGE_ACCESS_TOKEN exist.
Secrets (environment): FB_PAGE_ID            the numeric id of the Facebook Page
                       FB_PAGE_ACCESS_TOKEN a PAGE access token for that Page, from a user who can perform the CREATE_CONTENT
                                            task on the Page, with pages_show_list, pages_read_engagement, pages_manage_posts.
                                            A Page token made from a long-lived User token does not expire (still: renew if the
                                            password changes or access is revoked).
Optional env: FB_API_VERSION (default v27.0, the latest Graph API version on 16 Dec 2026)
              FB_STATE       PUBLISHED (default) or DRAFT (reel is saved as a draft on the Page - use for a first test)
              FB_TITLE       "true" (default) also sends the day's title as the reel title

Flow (docs: https://developers.facebook.com/docs/video-api/guides/reels-publishing/):
  1. POST https://graph.facebook.com/{ver}/{page-id}/video_reels   upload_phase=start          -> video_id
  2. POST https://rupload.facebook.com/video-upload/{ver}/{video_id}  binary body, headers
     Authorization: OAuth <page token>, offset: 0, file_size: <bytes>     (direct upload; no public hosting needed)
  3. POST https://graph.facebook.com/{ver}/{page-id}/video_reels   upload_phase=finish, video_id, video_state, description, title
  4. GET  https://graph.facebook.com/{ver}/{video_id}?fields=status  until processing/publishing is finished (or error)
Limit: 30 API-published reels per 24 h per Page. Stdlib only. Tokens are sent in headers and never printed.

Usage:
  python publish/facebook_reel.py --all daily_output [--only video1_briefing] [--dry-run]   (or: python publish/facebook_reel.py [OUTDIR] --dry-run) [--state DRAFT|PUBLISHED]
"""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NAMES, die, find_day_files, metadata, need_env

VER = os.environ.get("FB_API_VERSION", "v27.0")
GRAPH = "https://graph.facebook.com"
DONE = ("completed", "complete")


def call(method, url, params=None, headers=None, data=None, timeout=120):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")[:600]
        raise RuntimeError("HTTP %s %s: %s" % (e.code, url.split("?")[0], txt))
    except urllib.error.URLError as e:
        raise RuntimeError("network error for %s: %s" % (url.split("?")[0], e.reason))


def auth(tok):
    return {"Authorization": "Bearer " + tok}


def caption(name, T):
    """Same caption as Instagram: the day's title + the shared description (facts, 'Not financial advice', 'Data: CSE.lk')."""
    title, desc, _ = metadata(name, T)
    c = title.replace(" #Shorts", "") + "\n\n" + desc.replace("#Shorts ", "")
    return c[:2150]


def start(page, tok):
    r = call("POST", "%s/%s/%s/video_reels" % (GRAPH, VER, page), headers=auth(tok),
             data=urllib.parse.urlencode({"upload_phase": "start"}).encode())
    if not r.get("video_id"):
        raise RuntimeError("start did not return a video_id: %s" % json.dumps(r)[:300])
    return r["video_id"]


def upload_binary(vid, tok, mp4):
    size = os.path.getsize(mp4)
    hdr = {"Authorization": "OAuth " + tok, "offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"}
    r = call("POST", "https://rupload.facebook.com/video-upload/%s/%s" % (VER, vid), headers=hdr,
             data=open(mp4, "rb").read(), timeout=600)
    if r.get("success") is False:
        raise RuntimeError("upload failed: %s" % json.dumps(r)[:300])
    return r


def upload_hosted(vid, tok, file_url):
    hdr = {"Authorization": "OAuth " + tok, "file_url": file_url}
    return call("POST", "https://rupload.facebook.com/video-upload/%s/%s" % (VER, vid), headers=hdr, data=b"", timeout=600)


def status(vid, tok):
    return call("GET", "%s/%s/%s" % (GRAPH, VER, vid), params={"fields": "status"}, headers=auth(tok)).get("status", {})


def wait_uploaded(vid, tok, max_s=300):
    t0 = time.time()
    while time.time() - t0 < max_s:
        st = status(vid, tok)
        up = st.get("uploading_phase", {}).get("status")
        if up in DONE or st.get("video_status") in ("upload_complete", "ready"):
            return st
        if up == "error" or st.get("video_status") in ("error", "upload_failed", "expired"):
            raise RuntimeError("upload status error for %s: %s" % (vid, json.dumps(st)[:400]))
        time.sleep(5)
    raise RuntimeError("upload of %s not confirmed after %d s" % (vid, max_s))


def finish(page, tok, vid, state, desc, title=None):
    p = {"upload_phase": "finish", "video_id": vid, "video_state": state, "description": desc}
    if title:
        p["title"] = title[:255]
    return call("POST", "%s/%s/%s/video_reels" % (GRAPH, VER, page), headers=auth(tok), data=urllib.parse.urlencode(p).encode())


def wait_published(vid, tok, state, max_s=600):
    want = "published" if state == "PUBLISHED" else "draft"
    t0 = time.time()
    last = {}
    while time.time() - t0 < max_s:
        last = status(vid, tok)
        pub = last.get("publishing_phase", {})
        if last.get("video_status") == "error" or last.get("processing_phase", {}).get("status") == "error" or pub.get("status") == "error":
            raise RuntimeError("processing/publishing error for %s: %s" % (vid, json.dumps(last)[:500]))
        if pub.get("publish_status") == want or (pub.get("status") in DONE and pub.get("publish_status") in (want, None)):
            return last
        time.sleep(10)
    print("WARNING: reel %s not confirmed '%s' after %d s; last status: %s" % (vid, want, max_s, json.dumps(last)[:300]))
    return last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", metavar="OUTDIR", help="publish video1 then video2 from OUTDIR (default: daily_output)")
    ap.add_argument("outdir", nargs="?", help="same as --all OUTDIR")
    ap.add_argument("--only", choices=list(NAMES), help="only this one video")
    ap.add_argument("--state", choices=["PUBLISHED", "DRAFT"])
    ap.add_argument("--dry-run", action="store_true", help="check QA + print the captions only; no network, no secrets needed")
    a = ap.parse_args()
    a.all = a.all or a.outdir or "daily_output"
    state = (a.state or os.environ.get("FB_STATE") or "PUBLISHED").upper()
    if state not in ("PUBLISHED", "DRAFT"):
        die("bad FB_STATE %s (use PUBLISHED or DRAFT)" % state)
    jobs = [(n,) + find_day_files(a.all, n) for n in ([a.only] if a.only else list(NAMES))]   # refuses files without QA PASS
    if a.dry_run:
        for n, mp4, T, qa in jobs:
            title, _, _ = metadata(n, T)
            print("== %s  [Facebook Reel, %s, QA PASS]\nTITLE: %s\n%s\n" % (mp4, state, title.replace(" #Shorts", ""), caption(n, T)))
        print("DRY RUN: nothing sent to Facebook.")
        return
    page, tok = need_env("FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN")
    failed = []
    for n, mp4, T, qa in jobs:
        title, _, _ = metadata(n, T)
        desc = caption(n, T)
        try:
            vid = start(page, tok)
            upload_binary(vid, tok, mp4)
            wait_uploaded(vid, tok)
            finish(page, tok, vid, state, desc, title.replace(" #Shorts", "") if os.environ.get("FB_TITLE", "true") == "true" else None)
            st = wait_published(vid, tok, state)
            pub = st.get("publishing_phase", {}).get("publish_status")
            print("%s %s -> Facebook reel video id %s (https://www.facebook.com/reel/%s, status: %s)" % (
                "PUBLISHED" if state == "PUBLISHED" else "SAVED AS DRAFT", n, vid, vid, pub or st.get("video_status")))
            with open(os.environ.get("PUBLISH_LOG", "publish_log.jsonl"), "a") as f:
                f.write(json.dumps(dict(platform="facebook", time=time.strftime("%Y-%m-%dT%H:%M:%S%z"), name=n,
                                        file=os.path.basename(mp4), id=vid, state=state, publish_status=pub)) + "\n")
        except RuntimeError as e:
            msg = str(e).replace(tok, "***")
            print("ERROR: Facebook %s failed: %s" % (n, msg), file=sys.stderr)
            failed.append(n)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
