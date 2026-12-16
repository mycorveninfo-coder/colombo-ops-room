#!/usr/bin/env python3
"""meta_token_health.py - weekly check that the stored Meta (Facebook Page + Instagram) access token still works.

Run by .github/workflows/meta-token-health.yml. Exit 0 = healthy; exit 1 = problem (the workflow fails and GitHub
emails the repo owner). Never prints tokens.
Env: FB_PAGE_ACCESS_TOKEN (Page token), FB_PAGE_ID, IG_USER_ID, optional META_USER_TOKEN.
Checks: debug_token (is_valid, expiry, data-access expiry, permissions), GET the Page, GET the linked Instagram account.
Warns (does not fail) when the token or its data access ends within 30 days."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

VER = "v21.0"
GRAPH = "https://graph.facebook.com"
WARN_DAYS = 30
problems, warnings = [], []


def get(path, tok, **params):
    params["access_token"] = tok
    url = "%s/%s/%s?%s" % (GRAPH, VER, path, urllib.parse.urlencode(params))
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")[:500].replace(tok, "***")
        return {"_error": "HTTP %s: %s" % (e.code, txt)}
    except urllib.error.URLError as e:
        return {"_error": "network error: %s" % e.reason}


def days_left(ts):
    return (ts - time.time()) / 86400


def fmt(ts):
    return time.strftime("%d %b %Y", time.gmtime(ts + 19800)) + " SLT"


def main():
    tok = os.environ.get("FB_PAGE_ACCESS_TOKEN", "")
    page = os.environ.get("FB_PAGE_ID", "")
    ig = os.environ.get("IG_USER_ID", "")
    miss = [n for n, v in (("FB_PAGE_ACCESS_TOKEN", tok), ("FB_PAGE_ID", page), ("IG_USER_ID", ig)) if not v]
    if miss:
        print("::error::Missing GitHub secret(s): " + ", ".join(miss))
        sys.exit(1)

    d = get("debug_token", tok, input_token=tok)
    d = d.get("data") or d
    if d.get("is_valid") is True:
        print("OK  token is valid (type %s, app %s)" % (d.get("type"), d.get("app_id")))
    else:
        problems.append("token is NOT valid: %s" % json.dumps(d.get("error") or d)[:300].replace(tok, "***"))
    exp = d.get("expires_at") or 0
    if exp:
        print("    token expires %s (%.0f days)" % (fmt(exp), days_left(exp)))
        if days_left(exp) < WARN_DAYS:
            warnings.append("token expires in %.0f days (%s)" % (days_left(exp), fmt(exp)))
    else:
        print("    token has no expiry date (never-expiring Page token)")
    dae = d.get("data_access_expires_at") or 0
    if dae:
        print("    data access expires %s (%.0f days)" % (fmt(dae), days_left(dae)))
        if days_left(dae) <= 0:
            problems.append("data access has expired (%s)" % fmt(dae))
        elif days_left(dae) < WARN_DAYS:
            warnings.append("data access expires in %.0f days (%s) - re-generate the token before then" % (days_left(dae), fmt(dae)))
    scopes = set(d.get("scopes") or [])
    need = {"pages_manage_posts", "pages_read_engagement", "instagram_basic", "instagram_content_publish"}
    if scopes and not need <= scopes:
        problems.append("token is missing permission(s): " + ", ".join(sorted(need - scopes)))

    p = get(page, tok, fields="id,name,instagram_business_account")
    if "_error" in p:
        problems.append("cannot read the Facebook Page %s: %s" % (page, p["_error"]))
    else:
        print("OK  Facebook Page %s (%s)" % (p.get("name"), p.get("id")))
        linked = (p.get("instagram_business_account") or {}).get("id")
        if linked != ig:
            problems.append("Instagram account linked to the Page is %s, expected %s (was the link removed?)" % (linked, ig))

    i = get(ig, tok, fields="id,username,media_count")
    if "_error" in i:
        problems.append("cannot read the Instagram account %s: %s" % (ig, i["_error"]))
    else:
        print("OK  Instagram @%s (%s), posts so far: %s" % (i.get("username"), i.get("id"), i.get("media_count")))

    ut = os.environ.get("META_USER_TOKEN", "")
    if ut:
        u = get("debug_token", ut, input_token=ut)
        u = u.get("data") or u
        if u.get("is_valid") is True:
            ue = u.get("expires_at") or 0
            print("OK  spare long-lived user token (META_USER_TOKEN) is valid%s" % (", expires %s" % fmt(ue) if ue else ""))
        else:
            warnings.append("spare long-lived user token (META_USER_TOKEN) is no longer valid (daily posting is not affected)")

    for w in warnings:
        print("::warning::" + w)
    for pr in problems:
        print("::error::" + pr)
    if problems:
        print("META TOKEN HEALTH: FAILED - see docs/NEXT_PHASE_PUBLISHING.md, section 'Meta token health'.")
        sys.exit(1)
    print("META TOKEN HEALTH: OK")


if __name__ == "__main__":
    main()
