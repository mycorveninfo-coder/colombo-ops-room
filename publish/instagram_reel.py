#!/usr/bin/env python3
"""instagram_reel.py - publish the day's finished videos as Instagram Reels (Instagram Platform "Content Publishing").

OFF by default: the workflow only runs this when repo variable PUBLISH_ENABLED == 'true' AND IG_USER_ID + IG_ACCESS_TOKEN exist.
Secrets (environment): IG_USER_ID (the Instagram professional account id), IG_ACCESS_TOKEN (long-lived token, 60 days).
Optional env: IG_API_HOST  graph.instagram.com (default; "Instagram API with Instagram Login", no Facebook Page needed)
                           or graph.facebook.com ("with Facebook Login", Page-linked account; enables --upload resumable)
              IG_API_VERSION (default v24.0)   IG_SHARE_TO_FEED (default true)
              GITHUB_TOKEN + GITHUB_REPOSITORY (for --upload release; set automatically inside GitHub Actions)

HOW THE VIDEO REACHES INSTAGRAM (Meta must fetch it; docs: "media must be hosted on a publicly accessible server"):
  --upload release   (default, free) upload the mp4 as an asset of a GitHub Release "videos-YYYY-MM-DD" in this PUBLIC repo,
                     resolve its public download URL and pass it as video_url. The release is deleted afterwards
                     (--keep-release to keep it). Note: for those minutes the file is publicly downloadable from GitHub.
  --upload resumable direct binary upload to rupload.facebook.com (no hosting). Per Meta's docs this is
                     "only for apps that have implemented Facebook Login for Business" -> needs IG_API_HOST=graph.facebook.com.
  --video-url URL    you already host the file somewhere public.

TOKEN REFRESH (long-lived Instagram User token lasts 60 days; refresh before it expires, token must be >= 24 h old):
  python publish/instagram_reel.py --refresh-token --out ~/.config/colombo-ops-room/ig_token.txt
  -> GET https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=...  (writes the new token to
  --out with mode 600; never printed). Then update the GitHub secret IG_ACCESS_TOKEN and delete the file. Do it monthly.

Usage:
  python publish/instagram_reel.py --all daily_output [--dry-run]
Docs: https://developers.facebook.com/docs/instagram-platform/content-publishing
Limit: 100 API-published posts per 24 h per account. Stdlib only."""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NAMES, die, find_day_files, metadata, need_env

HOST = os.environ.get("IG_API_HOST", "graph.instagram.com")
VER = os.environ.get("IG_API_VERSION", "v24.0")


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


def caption(name, T):
    title, desc, _ = metadata(name, T)
    c = title.replace(" #Shorts", "") + "\n\n" + desc.replace("#Shorts ", "")
    return c[:2150]


# ---------- GitHub Release hosting (free public URL) ----------
def gh(method, path, data=None, ctype="application/json", host="api.github.com"):
    tok, repo = need_env("GITHUB_TOKEN", "GITHUB_REPOSITORY")
    url = "https://%s/repos/%s%s" % (host, repo, path)
    hdr = {"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json", "Content-Type": ctype}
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
        gh("DELETE", "/git/refs/tags/" + tag)
    except RuntimeError as e:
        print("WARNING: could not delete temporary release: %s" % e)


# ---------- Instagram ----------
def create_container(uid, tok, cap, video_url=None, resumable=False):
    p = {"media_type": "REELS", "caption": cap, "share_to_feed": os.environ.get("IG_SHARE_TO_FEED", "true")}
    if resumable:
        p["upload_type"] = "resumable"
    else:
        p["video_url"] = video_url
    r = call("POST", "https://%s/%s/%s/media" % (HOST, VER, uid), headers={"Authorization": "Bearer " + tok}, data=urllib.parse.urlencode(p).encode())
    return r["id"], r.get("uri")


def rupload(cid, tok, mp4):
    size = os.path.getsize(mp4)
    return call("POST", "https://rupload.facebook.com/ig-api-upload/%s/%s" % (VER, cid),
                headers={"Authorization": "OAuth " + tok, "offset": "0", "file_size": str(size)}, data=open(mp4, "rb").read(), timeout=600)


def wait_ready(cid, tok, max_s=600):
    t0 = time.time()
    while time.time() - t0 < max_s:
        r = call("GET", "https://%s/%s/%s" % (HOST, VER, cid), params={"fields": "status_code,status"}, headers={"Authorization": "Bearer " + tok})
        sc = r.get("status_code")
        if sc == "FINISHED":
            return
        if sc in ("ERROR", "EXPIRED"):
            die("container %s: %s (%s)" % (cid, sc, r.get("status")))
        time.sleep(15)
    die("container not ready after %d s" % max_s)


def publish(uid, tok, cid):
    return call("POST", "https://%s/%s/%s/media_publish" % (HOST, VER, uid), headers={"Authorization": "Bearer " + tok},
                data=urllib.parse.urlencode({"creation_id": cid}).encode())["id"]


def refresh_token(out):
    (tok,) = need_env("IG_ACCESS_TOKEN")
    r = call("GET", "https://graph.instagram.com/refresh_access_token", params={"grant_type": "ig_refresh_token", "access_token": tok})
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(r["access_token"])
    print("New long-lived token written to %s (valid ~%d days). Update GitHub secret IG_ACCESS_TOKEN, then delete the file." % (out, int(r.get("expires_in", 0)) // 86400))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", metavar="OUTDIR")
    ap.add_argument("--upload", choices=["release", "resumable"], default=os.environ.get("IG_UPLOAD_MODE", "release"))
    ap.add_argument("--video-url", help="public URL of ONE video (use with --only)")
    ap.add_argument("--only", choices=list(NAMES))
    ap.add_argument("--keep-release", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--refresh-token", action="store_true")
    ap.add_argument("--out", default=os.path.expanduser("~/.config/colombo-ops-room/ig_token.txt"))
    a = ap.parse_args()
    if a.refresh_token:
        return refresh_token(a.out)
    if not a.all:
        ap.error("give --all OUTDIR")
    names = [a.only] if a.only else list(NAMES)
    jobs = [(n,) + find_day_files(a.all, n) for n in names]
    if a.dry_run:
        for n, mp4, T, qa in jobs:
            print("== %s\n%s\n" % (mp4, caption(n, T)))
        return
    if a.upload == "resumable" and HOST != "graph.facebook.com":
        die("resumable upload is only for the Facebook Login variant: set IG_API_HOST=graph.facebook.com")
    uid, tok = need_env("IG_USER_ID", "IG_ACCESS_TOKEN")
    for n, mp4, T, qa in jobs:
        cap = caption(n, T); rel = None; tag = "videos-" + os.path.basename(mp4)[:10]
        if a.video_url:
            cid, _ = create_container(uid, tok, cap, video_url=a.video_url)
        elif a.upload == "resumable":
            cid, _ = create_container(uid, tok, cap, resumable=True)
            rupload(cid, tok, mp4)
        else:
            url, rel = release_url(mp4, tag)
            cid, _ = create_container(uid, tok, cap, video_url=url)
        wait_ready(cid, tok)
        mid = publish(uid, tok, cid)
        print("PUBLISHED %s -> Instagram media id %s" % (n, mid))
        with open(os.environ.get("PUBLISH_LOG", "publish_log.jsonl"), "a") as f:
            f.write(json.dumps(dict(platform="instagram", time=time.strftime("%Y-%m-%dT%H:%M:%S%z"), name=n, id=mid)) + "\n")
    if rel and not a.keep_release:
        delete_release(rel, tag)


if __name__ == "__main__":
    main()
