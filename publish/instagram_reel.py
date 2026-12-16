#!/usr/bin/env python3
"""instagram_reel.py - publish the day's finished videos as Instagram Reels (Instagram Graph API via Facebook Login).

Route (since 16 Dec 2026): @dailyinfocse is linked to the Facebook Page "CSE daily". The Page access token
(never expires; scopes instagram_basic, instagram_content_publish, pages_read_engagement, pages_manage_posts ...)
posts to both Facebook and Instagram. Meta's "Instagram API with Instagram Login" now needs a business portfolio,
so it is no longer used. Host: graph.facebook.com.

OFF by default: the workflow only runs this when repo variable PUBLISH_ENABLED == 'true' AND IG_USER_ID + IG_ACCESS_TOKEN exist.
Secrets (environment): IG_USER_ID      = 17841471311046806 (Instagram business account linked to the Page)
                       IG_ACCESS_TOKEN = the PAGE access token (same value as FB_PAGE_ACCESS_TOKEN)
Optional env: IG_API_VERSION (default v21.0)   IG_SHARE_TO_FEED (default true)
              GITHUB_TOKEN + GITHUB_REPOSITORY (for --upload release; set automatically inside GitHub Actions)

FLOW (docs: https://developers.facebook.com/docs/instagram-platform/content-publishing)
  1. POST https://graph.facebook.com/{ver}/{IG_USER_ID}/media   media_type=REELS, video_url, caption, share_to_feed -> container id
  2. GET  https://graph.facebook.com/{ver}/{container-id}?fields=status_code,status   until FINISHED (ERROR/EXPIRED -> stop)
  3. POST https://graph.facebook.com/{ver}/{IG_USER_ID}/media_publish   creation_id=<container id>
  --no-publish does steps 1-2 only: the container is never published and expires by itself after 24 h (Instagram has no drafts).

HOW THE VIDEO REACHES INSTAGRAM (Meta must fetch it from a public URL):
  --upload release   (default, free) upload the mp4 as an asset of a temporary GitHub Release "videos-YYYY-MM-DD" in this
                     PUBLIC repo and pass its public download URL as video_url. The release is deleted afterwards
                     (--keep-release to keep it). For those minutes the file is publicly downloadable from GitHub.
  --upload resumable direct binary upload to rupload.facebook.com (needs upload_type=resumable; no hosting).
  --video-url URL    you already host the file somewhere public.

Usage:
  python publish/instagram_reel.py --all daily_output [--only video1_briefing] [--no-publish] [--dry-run]
Limit: 100 API-published posts per 24 h per account. Stdlib only. Tokens are sent in request bodies/headers, never printed."""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NAMES, die, find_day_files, metadata, need_env

HOST = "graph.facebook.com"
VER = os.environ.get("IG_API_VERSION", "v21.0")


def _redact(txt, tok):
    return txt.replace(tok, "***") if tok else txt


def call(method, url, params=None, headers=None, data=None, timeout=120, tok=None):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        txt = _redact(e.read().decode(errors="replace")[:600], tok)
        raise RuntimeError("HTTP %s %s: %s" % (e.code, url.split("?")[0], txt))
    except urllib.error.URLError as e:
        raise RuntimeError("network error for %s: %s" % (url.split("?")[0], e.reason))


def caption(name, T):
    title, desc, _ = metadata(name, T)
    c = title.replace(" #Shorts", "") + "\n\n" + desc.replace("#Shorts ", "")
    return c[:2150]


# ---------- GitHub Release hosting (free public URL) ----------
def gh(method, path, data=None, ctype="application/json", host="api.github.com"):
    gtok, repo = need_env("GITHUB_TOKEN", "GITHUB_REPOSITORY")
    url = "https://%s/repos/%s%s" % (host, repo, path)
    hdr = {"Authorization": "Bearer " + gtok, "Accept": "application/vnd.github+json", "Content-Type": ctype}
    return call(method, url, headers=hdr, data=data)


def release_url(mp4, tag):
    try:
        rel = gh("GET", "/releases/tags/" + tag)
    except RuntimeError:
        rel = gh("POST", "/releases", data=json.dumps(dict(tag_name=tag, name=tag, body="Temporary hosting for Instagram publishing. Not financial advice. Data: CSE.lk", prerelease=True)).encode())
    nm = os.path.basename(mp4)
    for a in rel.get("assets", []):
        if a["name"] == nm:
            gh("DELETE", "/releases/assets/%d" % a["id"])
    asset = gh("POST", "/releases/%d/assets?name=%s" % (rel["id"], urllib.parse.quote(nm)), data=open(mp4, "rb").read(),
               ctype="video/mp4", host="uploads.github.com")
    url = asset["browser_download_url"]
    # resolve GitHub's redirect so Meta gets a direct 200 URL (signed CDN URL, short-lived: create the container right away)
    class NoRedir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    try:
        urllib.request.build_opener(NoRedir).open(urllib.request.Request(url, method="HEAD"), timeout=30)
        return url, rel["id"]
    except urllib.error.HTTPError as e:
        return (e.headers.get("Location") or url), rel["id"]


def delete_release(rel_id, tag):
    try:
        gh("DELETE", "/releases/%d" % rel_id)
    except RuntimeError as e:
        print("WARNING: could not delete temporary release: %s" % e)
    try:
        gh("DELETE", "/git/refs/tags/" + tag)
    except RuntimeError as e:
        print("WARNING: could not delete temporary tag %s: %s" % (tag, e))
    print("Temporary release %s removed." % tag)


# ---------- Instagram (graph.facebook.com, Page token) ----------
def create_container(uid, tok, cap, video_url=None, resumable=False):
    p = {"media_type": "REELS", "caption": cap, "share_to_feed": os.environ.get("IG_SHARE_TO_FEED", "true"),
         "access_token": tok}
    if resumable:
        p["upload_type"] = "resumable"
    else:
        p["video_url"] = video_url
    r = call("POST", "https://%s/%s/%s/media" % (HOST, VER, uid), data=urllib.parse.urlencode(p).encode(), tok=tok)
    if not r.get("id"):
        raise RuntimeError("container creation returned no id: %s" % _redact(json.dumps(r)[:300], tok))
    return r["id"], r.get("uri")


def rupload(cid, tok, mp4):
    size = os.path.getsize(mp4)
    return call("POST", "https://rupload.facebook.com/ig-api-upload/%s/%s" % (VER, cid),
                headers={"Authorization": "OAuth " + tok, "offset": "0", "file_size": str(size)}, data=open(mp4, "rb").read(), timeout=600, tok=tok)


def wait_ready(cid, tok, max_s=600):
    t0 = time.time()
    last = None
    while time.time() - t0 < max_s:
        r = call("GET", "https://%s/%s/%s" % (HOST, VER, cid), params={"fields": "status_code,status", "access_token": tok}, tok=tok)
        sc = r.get("status_code")
        if sc != last:
            print("  container %s status: %s (%s) after %d s" % (cid, sc, r.get("status"), time.time() - t0))
            last = sc
        if sc == "FINISHED":
            return sc
        if sc in ("ERROR", "EXPIRED"):
            raise RuntimeError("container %s: %s (%s)" % (cid, sc, r.get("status")))
        if sc == "PUBLISHED":
            raise RuntimeError("container %s is already PUBLISHED" % cid)
        time.sleep(10)
    raise RuntimeError("container %s not ready after %d s (last status %s)" % (cid, max_s, last))


def container_status(cid, tok):
    return call("GET", "https://%s/%s/%s" % (HOST, VER, cid), params={"fields": "status_code,status", "access_token": tok}, tok=tok)


def publish(uid, tok, cid):
    return call("POST", "https://%s/%s/%s/media_publish" % (HOST, VER, uid),
                data=urllib.parse.urlencode({"creation_id": cid, "access_token": tok}).encode(), tok=tok)["id"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", metavar="OUTDIR")
    ap.add_argument("--upload", choices=["release", "resumable"], default=os.environ.get("IG_UPLOAD_MODE", "release"))
    ap.add_argument("--video-url", help="public URL of ONE video (use with --only)")
    ap.add_argument("--only", choices=list(NAMES))
    ap.add_argument("--keep-release", action="store_true")
    ap.add_argument("--no-publish", action="store_true", help="create the container, wait for FINISHED, stop BEFORE media_publish (test mode)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not a.all:
        ap.error("give --all OUTDIR")
    names = [a.only] if a.only else list(NAMES)
    jobs = [(n,) + find_day_files(a.all, n) for n in names]
    if a.dry_run:
        for n, mp4, T, qa in jobs:
            print("== %s\n%s\n" % (mp4, caption(n, T)))
        return
    uid, tok = need_env("IG_USER_ID", "IG_ACCESS_TOKEN")
    releases = {}   # rel_id -> tag
    failed = []
    try:
        for n, mp4, T, qa in jobs:
            cap = caption(n, T); tag = "videos-" + os.path.basename(mp4)[:10]
            try:
                if a.video_url:
                    cid, _ = create_container(uid, tok, cap, video_url=a.video_url)
                elif a.upload == "resumable":
                    cid, _ = create_container(uid, tok, cap, resumable=True)
                    rupload(cid, tok, mp4)
                else:
                    url, rel = release_url(mp4, tag)
                    releases[rel] = tag
                    cid, _ = create_container(uid, tok, cap, video_url=url)
                print("%s: container %s created" % (n, cid))
                wait_ready(cid, tok)
                if a.no_publish:
                    st = container_status(cid, tok)
                    print("NOT PUBLISHED (--no-publish) %s -> container %s status_code=%s. media_publish was NOT called; the container expires by itself in 24 h." % (n, cid, st.get("status_code")))
                    continue
                mid = publish(uid, tok, cid)
                print("PUBLISHED %s -> Instagram media id %s" % (n, mid))
                with open(os.environ.get("PUBLISH_LOG", "publish_log.jsonl"), "a") as f:
                    f.write(json.dumps(dict(platform="instagram", time=time.strftime("%Y-%m-%dT%H:%M:%S%z"), name=n, id=mid)) + "\n")
            except RuntimeError as e:
                print("ERROR: Instagram %s failed: %s" % (n, _redact(str(e), tok)), file=sys.stderr)
                failed.append(n)
    finally:
        if not a.keep_release:
            for rel, tag in releases.items():
                delete_release(rel, tag)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
