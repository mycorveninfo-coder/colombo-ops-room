#!/usr/bin/env python3
"""youtube_get_refresh_token.py - ONE-TIME helper: the channel owner signs in once and this prints/saves a refresh token
that lets youtube_upload.py upload without a password. Stdlib only. Run it on the box together with the owner.

Before running (owner, in Google Cloud Console, free):
  1. Create a project, enable "YouTube Data API v3".
  2. Google Auth Platform / OAuth consent screen: External, add the channel's Google account as a test user,
     then PUBLISH the app ("In production") - in "Testing" Google issues refresh tokens that expire after 7 days.
  3. Create OAuth client ID of type "Desktop app". Note the client ID and client secret.

Run:
  YT_CLIENT_ID=... YT_CLIENT_SECRET=... python publish/youtube_get_refresh_token.py            # copy-paste mode (works when the browser is on another device)
  ... python publish/youtube_get_refresh_token.py --listen      # loopback mode (browser on the same machine)
Copy-paste mode: open the printed URL on any device, sign in with the CHANNEL account, allow access. The browser then tries to
open http://127.0.0.1:8765/?code=... and shows "can't connect" - that is expected: copy the WHOLE address from the address bar
and paste it here.
Output: the refresh token is written to --out (default ~/.config/colombo-ops-room/yt_refresh_token.txt, permissions 600, outside
the repo). Put it into GitHub: Settings > Secrets and variables > Actions > New secret YT_REFRESH_TOKEN (or: gh secret set
YT_REFRESH_TOKEN < that file). Then delete the file. Use --print only on your own screen.
Scope: https://www.googleapis.com/auth/youtube.upload (upload only)."""
import argparse, base64, hashlib, http.server, json, os, secrets, sys, urllib.error, urllib.parse, urllib.request

SCOPE = "https://www.googleapis.com/auth/youtube.upload"
AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN = "https://oauth2.googleapis.com/token"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--listen", action="store_true", help="run a local server to catch the redirect (browser on this machine)")
    ap.add_argument("--client-json", help="client_secret_*.json downloaded from Google Cloud (alternative to env vars; keep it OUT of the repo)")
    ap.add_argument("--out", default=os.path.expanduser("~/.config/colombo-ops-room/yt_refresh_token.txt"))
    ap.add_argument("--print", action="store_true", help="also print the token on screen")
    a = ap.parse_args()
    cid, csec = os.environ.get("YT_CLIENT_ID"), os.environ.get("YT_CLIENT_SECRET")
    if a.client_json:
        j = json.load(open(a.client_json)); j = j.get("installed") or j.get("web") or j
        cid, csec = j["client_id"], j["client_secret"]
    if not cid or not csec:
        sys.exit("Set YT_CLIENT_ID and YT_CLIENT_SECRET (or --client-json).")
    redirect = "http://127.0.0.1:%d/" % a.port
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(48)).rstrip(b"=").decode()
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    url = AUTH + "?" + urllib.parse.urlencode(dict(client_id=cid, redirect_uri=redirect, response_type="code", scope=SCOPE,
                                                    access_type="offline", prompt="consent", state=state,
                                                    code_challenge=challenge, code_challenge_method="S256"))
    print("\n1) Open this URL and sign in with the YouTube CHANNEL's Google account:\n\n" + url + "\n")
    if a.listen:
        got = {}
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                got.update(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query))
                self.send_response(200); self.end_headers(); self.wfile.write(b"Done - you can close this tab.")
            def log_message(self, *x): pass
        srv = http.server.HTTPServer(("127.0.0.1", a.port), H)
        while "code" not in got and "error" not in got:
            srv.handle_request()
        q = got
    else:
        pasted = input("2) After allowing, paste the FULL address the browser ends on (http://127.0.0.1:%d/?...code=...):\n> " % a.port).strip()
        q = urllib.parse.parse_qs(urllib.parse.urlparse(pasted).query)
    if "error" in q:
        sys.exit("Google returned error: %s" % q["error"][0])
    if q.get("state", [""])[0] != state:
        sys.exit("State mismatch - start again.")
    body = urllib.parse.urlencode(dict(code=q["code"][0], client_id=cid, client_secret=csec, redirect_uri=redirect,
                                       grant_type="authorization_code", code_verifier=verifier)).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(TOKEN, data=body), timeout=30) as r:
            tok = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit("Token exchange failed (HTTP %s): %s" % (e.code, e.read().decode(errors="replace")[:300]))
    rt = tok.get("refresh_token")
    if not rt:
        sys.exit("No refresh_token returned. Remove the app's access at https://myaccount.google.com/permissions and run again.")
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fd = os.open(a.out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(rt)
    print("\nOK. Refresh token saved to %s (mode 600). Add it as GitHub secret YT_REFRESH_TOKEN, then delete the file." % a.out)
    if a.print:
        print("REFRESH TOKEN: " + rt)


if __name__ == "__main__":
    main()
