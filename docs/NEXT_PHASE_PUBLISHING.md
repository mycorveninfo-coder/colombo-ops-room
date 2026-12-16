# NEXT PHASE - FREE AUTOMATION AND PUBLISHING (automation LIVE; YouTube, Instagram and Facebook connected and tested privately; publishing OFF - 16 Dec 2026; SUPERSEDED: timed public publishing LIVE from 17 Dec 2026, see PIPELINE_RUNBOOK "Timed publishing")


## 0b. STATUS UPDATE - 16 Dec 2026 (morning) - CURRENT STATE, read this first
Meta changed its "Instagram API with Instagram Login" setup so that it now needs a business portfolio. We switched to the **Facebook Login route**: @dailyinfocse is linked to the Facebook Page "CSE daily", and **one never-expiring Page access token** posts to both.

| Item | Status |
|---|---|
| Facebook Page **"CSE daily"** | Page ID `1544717868717458` · https://www.facebook.com/profile.php?id=61597690678090 · holds the logo |
| Instagram **@dailyinfocse** | Business account ID `17841471311046806`, linked to the Page |
| Meta app **"Colombo Ops Room Publisher"** | App ID `2141674370044547`, development mode (we are admins, which is enough to post to our own Page/account) |
| Page access token | type PAGE, `expires_at` 0 (never expires). Scopes: `pages_show_list`, `business_management`, `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`, `pages_manage_posts`, `public_profile`. **Data access expires 16 Mar 2027, 07:49 SLT** |
| GitHub secrets | `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_USER_ID`, `IG_ACCESS_TOKEN` (= the Page token), `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN` (= the same Page token), `META_USER_TOKEN` (long-lived user token, expires 14 Feb 2027; spare for making a new Page token) |
| Instagram script | `publish/instagram_reel.py` rewritten for `graph.facebook.com/v21.0`: `POST /{IG_USER_ID}/media` (REELS, `video_url`, caption, `share_to_feed=true`) → poll container `status_code` until FINISHED → `POST /{IG_USER_ID}/media_publish`. `--no-publish` stops after FINISHED. Video is hosted for a few minutes as a temporary GitHub Release asset (`--upload release`, default; the release is deleted afterwards, also on errors). The old `--refresh-token` (Instagram-Login only) was removed |
| Facebook test (16 Dec, 07:54 SLT) | `--only video1_briefing --state DRAFT`: reel video id `1375546154583522` saved as draft; `publishing_phase.publish_status = draft`, video `published: false`, its post `is_published: false`. Not public |
| Instagram test (16 Dec, morning) | `--only video1_briefing --no-publish`: container `17914906608377035` reached **FINISHED** after ~40 s; `media_publish` not called; IG `media_count` still 0. Temporary release `videos-2026-12-15` deleted (0 releases, 0 tags afterwards) |
| Token health | New weekly workflow **meta-token-health** (Mondays 08:53 SLT) - see below |
| Publishing switch | `PUBLISH_ENABLED` and `YT_PRIVACY` still **not set** → nothing is posted. Set only when the owner says "go public" |

Note: Instagram has **no draft**. The first real Instagram post will be public; do it only after the owner agrees. A container made with `--no-publish` is never shown and expires by itself after 24 h.

### Meta token health (weekly check)
Workflow `.github/workflows/meta-token-health.yml`, name **meta-token-health**, runs `publish/meta_token_health.py` every Monday 03:23 UTC (08:53 SLT) or by hand (Actions → meta-token-health → Run workflow). It calls `debug_token` on the Page token, reads the Page and checks that the linked Instagram account is still `17841471311046806`, reads the Instagram account, and checks the spare `META_USER_TOKEN`. It never posts and never prints tokens. It fails (red X, GitHub emails the repo owner) if the token is invalid, data access has expired, a needed permission is missing, or the Page/Instagram cannot be read. It adds a warning (no failure) 30 days before the token or its data access ends. Local run on 16 Dec 2026: OK.

**If the check fails - make a new Page token (about 5 minutes):**
1. Sign in to Facebook as **Cse Daily** (dailyinfocse). Open Graph API Explorer: https://developers.facebook.com/tools/explorer/
2. Choose app **Colombo Ops Room Publisher**, token type **User Token**, add permissions `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`, `instagram_content_publish`, `business_management`. Press **Generate Access Token** and allow the Page and Instagram.
3. (Optional) Make it long-lived: GET `oauth/access_token?grant_type=fb_exchange_token&client_id=2141674370044547&client_secret=<app secret>&fb_exchange_token=<user token>`.
4. Ask for `me/accounts`. Copy the `access_token` of the Page **CSE daily** (id `1544717868717458`). A Page token made from a long-lived user token does not expire.
5. Save that value as **both** GitHub secrets `FB_PAGE_ACCESS_TOKEN` and `IG_ACCESS_TOKEN` (Settings → Secrets and variables → Actions). Never paste tokens in chat.
6. Run **meta-token-health** by hand and check it says OK.

If the cause is only the data-access date (about 16 Mar 2027), the same steps renew it.

## 0a. STATUS UPDATE (superseded by 0b) - 16 Dec 2026 (early morning) - read this first
**Owner to-do for today: `docs/MORNING_CHECKLIST.md`.**

| Item | Status |
|---|---|
| Daily automation (GitHub Actions, weekdays 15:47 SLT) | LIVE, free |
| YouTube channel **"CSE daily"** (`UCsyXV9unJ454Rwujjl5CMaA`) | **Connected.** Secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` are set in GitHub. Google OAuth app published (**In production**), so the refresh token does not expire after 7 days |
| YouTube private test uploads | Daily Briefing https://youtu.be/Zb3Smoi8Grk · Sector Report https://youtu.be/_FurgQlIfEU (private; visible only to the owner signed in as dailyinfocse) |
| Instagram **@dailyinfocse** | Already a **Professional** account. Blocked until the owner verifies her phone for the Meta developer account (https://developers.facebook.com/async/registration/dialog/?src=default). Then: Meta app → Instagram → *API setup with Instagram login* (Meta: "This API setup does not require a Facebook Page to be linked") → add account → Generate token → secrets `IG_USER_ID`, `IG_ACCESS_TOKEN` |
| Facebook Page Reels | Script `publish/facebook_reel.py` added and wired into the workflow (OFF). Needs a **Facebook Page** (the Reels API publishes only to Pages), a **Page access token** for a user who can do the `CREATE_CONTENT` task on the Page, with `pages_show_list`, `pages_read_engagement`, `pages_manage_posts` → secrets `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN`. Optional variable `FB_STATE` = `PUBLISHED` (default) or `DRAFT` (first test) |
| GitHub Pages site (gh-pages branch) | Home https://mycorveninfo-coder.github.io/colombo-ops-room/ · Privacy https://mycorveninfo-coder.github.io/colombo-ops-room/privacy.html · Terms https://mycorveninfo-coder.github.io/colombo-ops-room/terms.html (all HTTP 200). Home page + privacy link were required to publish the Google OAuth app |
| Publishing switch | Repo variable `PUBLISH_ENABLED` is **not set** → nothing is posted. Go public only when the owner says "go public": set `PUBLISH_ENABLED=true` and `YT_PRIVACY=public` |

**Facebook Reels flow** (`publish/facebook_reel.py`, docs https://developers.facebook.com/docs/video-api/guides/reels-publishing/, Graph API latest v27.0 checked 16 Dec 2026):
1. `POST https://graph.facebook.com/v27.0/{page-id}/video_reels` with `upload_phase=start` → `video_id`.
2. `POST https://rupload.facebook.com/video-upload/v27.0/{video-id}` with the mp4 as the binary body and headers `Authorization: OAuth <page token>`, `offset: 0`, `file_size` (direct upload, no public hosting needed).
3. `GET https://graph.facebook.com/v27.0/{video-id}?fields=status` until the upload phase is complete.
4. `POST https://graph.facebook.com/v27.0/{page-id}/video_reels` with `upload_phase=finish`, `video_id`, `video_state=PUBLISHED` (or `DRAFT` when `FB_STATE=draft`), `description` and `title`.
5. Poll `status` until `publishing_phase.publish_status` is `published` (or `draft`); errors stop that video and the step fails (the workflow continues with the other platforms).
The token is sent in headers only and never printed. Caption = the same builder as Instagram (`common.metadata`): day's title + facts + "Not financial advice. For information only." + "Data: CSE.lk ...". Files without "QA PASS" are refused. `--dry-run` prints captions only. Results go to `publish_log.jsonl` (`platform: facebook`). Limit: 30 API-published reels per 24 h per Page.
Test (no network): `python3 publish/facebook_reel.py --dry-run /tmp/art/daily_output`.

**Workflow order and isolation:** YouTube → Instagram → Facebook. Each step runs only if `steps.run.outputs.rc == '0' && vars.PUBLISH_ENABLED == 'true'` AND its own secrets exist (`HAS_YT`, `HAS_IG`, `HAS_FB`). Each has `continue-on-error: true`, so one platform failing does not block the next.

## In plain English (what YOU, the owner, must do)
The video factory is finished. What is left is (1) a **free place to run it every day** and (2) **permission for a program to post on your accounts**. Programs may not simply log in to YouTube/Instagram/TikTok with your password: each platform requires you to create a small "developer app" once and approve it yourself. Those steps need your own accounts and phone, so only you can do them. Order of difficulty: **YouTube (easiest) → Instagram → TikTok (hardest, optional)**.

Your to-do list (everything is free):
1. **GitHub account** (https://github.com/signup) → create a **public** repository, e.g. "cse-ops-room" (public = free unlimited Actions minutes for standard runners). We will push this folder there. *Never* upload passwords/tokens into the repo.
2. **YouTube**: a Google account with a YouTube channel (create the channel with a name; YouTube may ask you to verify your phone number for some features - do it when asked). Then a **Google Cloud project** (https://console.cloud.google.com, free, no card needed for this API), enable "YouTube Data API v3", configure the **OAuth consent screen**, create an **OAuth client ID (Desktop app)**, and do a **one-time sign-in** to authorise uploads. We will help step by step.
3. **Instagram**: switch the Instagram account to a **Professional (Business or Creator) account**; create a **Meta developer account + app** (https://developers.facebook.com); add the "Instagram" product; sign in once as the account owner to authorise; we store a long-lived token (renewed automatically every ~50 days). Needs a way to give Instagram a **public link to the mp4**.
4. **TikTok (optional, last):** create a TikTok developer account/app, request the Content Posting API; until TikTok audits the app, posts are private; the "draft" route sends the video to your TikTok inbox so you press Post yourself.
5. **Decide the channel names, profile pictures, and description/hashtag text** (we will draft; you approve). Do not use the reference creator's name or logo.
6. **Check the CSE website terms** about reusing market data in a commercial/monetised channel (see DATA_SOURCES.md `7).
Everything you create is saved by you; send tokens/secrets only into GitHub "Secrets" (never in chat).

## 0. STATUS (15 Dec 2026, night) - what is ready
- **Daily automation is LIVE on GitHub Actions** (free, public repo https://github.com/mycorveninfo-coder/colombo-ops-room): every weekday 15:47 SLT both videos are made, QA-checked and kept for 7 days as a downloadable artifact on the Actions page. First real run: https://github.com/mycorveninfo-coder/colombo-ops-room/actions/runs/49606844148 - success, 11 min 16 s, both videos QA PASS. cse.lk and edge-tts both worked from GitHub's network.
- **Publishing scripts are written but OFF** (nothing is ever posted until the owner turns it on):
  - `publish/youtube_upload.py` - YouTube Data API v3 resumable upload, OAuth refresh-token auth, stdlib only. Title/description built from the day's real data (+ "#Shorts", "Not financial advice", "Data: CSE.lk"). Privacy from `--privacy` or env `YT_PRIVACY`, **default private**. Warns if YouTube reports a different privacy than requested. Refuses any file without "QA PASS". `--dry-run` prints the metadata only.
  - `publish/youtube_get_refresh_token.py` - one-time sign-in helper (PKCE; copy-paste mode for a browser on another device, or `--listen` loopback). Saves the refresh token to `~/.config/colombo-ops-room/yt_refresh_token.txt` (mode 600, outside the repo); never prints it unless `--print`.
  - `publish/instagram_reel.py` - Instagram Reels via the Content Publishing API (`media_type=REELS` container → poll `status_code` until FINISHED → `media_publish`). `--refresh-token --out FILE` renews the 60-day token into a file (never printed). `--dry-run` prints captions.
  - `publish/common.py` - shared metadata/QA-gate helpers.
- **Workflow gates:** each publish step runs only if repo **variable** `PUBLISH_ENABLED` == `true` AND its secrets exist. Today neither is set.

### Secrets and values to collect from the owner (store ONLY in GitHub → Settings → Secrets and variables → Actions)
| Name | Type | What it is / where it comes from |
|---|---|---|
| `YT_CLIENT_ID` | secret | Google Cloud → APIs & Services → Credentials → OAuth client ID (type **Desktop app**) |
| `YT_CLIENT_SECRET` | secret | same OAuth client |
| `YT_REFRESH_TOKEN` | secret | produced once by `publish/youtube_get_refresh_token.py` after the owner signs in with the channel's Google account (OAuth consent screen must be **In production**, otherwise the token dies after 7 days) |
| `IG_USER_ID` | secret | the Instagram professional account's user ID (returned by `GET https://graph.instagram.com/me?fields=user_id,username` with the token, or shown in the Meta App Dashboard "API setup with Instagram login") |
| `IG_ACCESS_TOKEN` | secret | long-lived Instagram User access token (60 days) with `instagram_business_basic` + `instagram_business_content_publish`; generated in the Meta App Dashboard (Instagram → API setup with Instagram login → Generate token) for the owner's account added as an Instagram tester |
| `PUBLISH_ENABLED` | **variable** | set to `true` only when the owner says "go public" |
| `FB_PAGE_ID` | secret | numeric id of the Facebook Page |
| `FB_PAGE_ACCESS_TOKEN` | secret | Page access token (see 0a) |
| `FB_STATE` | variable (optional) | `PUBLISHED` (default) or `DRAFT` |
| `YT_PRIVACY` | variable (optional) | `private` (default) → `unlisted` → `public` after a successful private test |
| `IG_API_HOST` / `IG_UPLOAD_MODE` | variables (optional) | default `graph.instagram.com` / `release`; Facebook-Login variant: `graph.facebook.com` / `resumable` |
`GITHUB_TOKEN` for the temporary release is provided automatically by Actions (no action needed).

### Instagram: how the video gets a public URL (researched 15 Dec 2026)
Meta's docs: "We cURL media used in publishing attempts, so the media must be hosted on a publicly accessible server at the time of the attempt." The binary **resumable upload** (`upload_type=resumable` + `POST https://rupload.facebook.com/ig-api-upload/<container>`) is documented as "**Only for apps that have implemented Facebook Login for Business**" (host graph.facebook.com), so it does not apply to the simpler Instagram-Login variant (host graph.instagram.com).
Chosen free option (default `IG_UPLOAD_MODE=release`): the script uploads the mp4 as an asset of a temporary **GitHub Release** "videos-YYYY-MM-DD" in this public repo, resolves GitHub's redirect to the direct CDN URL, creates the container immediately with `video_url`, waits for FINISHED, publishes, then **deletes the release** (`--keep-release` to keep). Trade-off: for a few minutes the mp4 is publicly downloadable from GitHub (it is the same public video anyway). The resolved CDN URL is signed and short-lived, which is why the container is created right away - **untested until the first real post; test on a private/test Instagram account first**. Alternatives: Facebook-Login variant + `resumable` (no hosting), or any public static host.
Token refresh: long-lived Instagram User tokens last **60 days** and can be refreshed (token must be at least 24 h old) via `GET https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=…` → run `python publish/instagram_reel.py --refresh-token --out <file>` monthly on the box and update the secret. (https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/business-login)

### First-publish test plan (do in this order, with the owner watching)
1. YouTube: run `youtube_get_refresh_token.py` with the owner → add the 3 secrets → on the box: `YT_PRIVACY=private python publish/youtube_upload.py --all daily_output` (env vars from the secrets) → owner checks the private video in YouTube Studio.
2. Instagram: owner creates the Meta app + token → add 2 secrets → test on a test/private account if possible.
3. Only then set `PUBLISH_ENABLED=true` (and later `YT_PRIVACY=public`).

## 1. Hosting / scheduling options (both free)
| Option | How | Pros | Cons |
|---|---|---|---|
| **A. GitHub Actions (public repo)** | workflow with `on: schedule` (cron, UTC) runs `setup→run_daily→publish` | no machine of yours must be on; standard runners free and unlimited in public repos | public code (fine - no secrets in repo); cron can be delayed; auto-disabled after 60 days without repository activity; cse.lk and edge-tts might block datacentre IPs (**untested**); render time unknown (`PIPELINE_RUNBOOK.md `6`) |
| **B. This box + cron** | `30 15 * * 1-5 TZ=Asia/Colombo ./run_daily.sh` then the publish script | already works; exact timing; no IP blocking issues | box must be up at 15:30 SLT; box replacement wipes things not in git |
Recommended: **develop on the box (B), then move to GitHub Actions (A)** once one real day has been published successfully; keep B as the fallback.
Official facts (verified 15 Dec 2026):
- "Use of the standard GitHub-hosted runners is free and unlimited on public repositories"; Linux standard runner for public repos = **4 CPU, 16 GB RAM, 14 GB SSD** (`ubuntu-latest`). https://docs.github.com/en/actions/reference/runners/github-hosted-runners and https://docs.github.com/en/billing/concepts/product-billing/github-actions
- Schedule trigger: "can be delayed during periods of high loads ... include the start of every hour ... schedule your workflow to run at a different time of the hour"; runs only from the default branch; "In a public repository, scheduled workflows are automatically disabled when no repository activity has occurred in 60 days." https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows (section "schedule")
- Workflow run time limit: 35 days per run (https://docs.github.com/en/actions/reference/limits); the per-job limit for GitHub-hosted runners is documented on the same page - check it (our job needs well under an hour or two).
Option A is now live: `.github/workflows/daily.yml` (details in PIPELINE_RUNBOOK.md section 8). The old `docs/templates/daily.yml.example` is superseded.

## 2. YouTube (Data API v3, "Shorts" = vertical video ≤ 3 minutes)
- Shorts: vertical/square videos up to **3 minutes** are eligible (https://support.google.com/youtube/answer/10059070). Our files are 1080×1920, ~55 s → eligible. Put "#Shorts" in the title/description (recommended, not mandatory).
- Method: `videos.insert` (resumable upload). Docs: https://developers.google.com/youtube/v3/docs/videos/insert and guide https://developers.google.com/youtube/v3/guides/uploading_a_video
- OAuth scope: `https://www.googleapis.com/auth/youtube.upload`. Flow: OAuth 2.0 "installed app/desktop" once → **refresh token** saved as a secret → each day exchange for an access token.
- **Quota:** per the official docs, `videos.insert` has its **own bucket: 1 unit per call, default 100 uploads/day and 100/min per project**; all other methods share 10,000 units/day (quota resets midnight Pacific). Two uploads a day is far below the limit. https://developers.google.com/youtube/v3/determine_quota_cost and revision history https://developers.google.com/youtube/v3/revision_history (entries 4 Dec 2025: upload cost ≈1600 → ≈100 units; 1 Jun 2026: granular buckets).
- **Private-by-default / audit:** the revision history entry of **2 Nov 2026** states that uploads from **unverified API projects are no longer restricted to private viewing** (it reverses the 28 Jul 2020 policy), that **omitting `status.privacyStatus` defaults to public**, and that "certain uploads might default to private based on creator account settings". Older pages in the docs still mention the audit requirement → **always send `privacyStatus` explicitly and run one real test upload (first as "private", then switch to "public" in YouTube Studio) to confirm behaviour before relying on it.** Fallback if public uploads are still forced private: submit the YouTube API Services compliance audit / quota-extension form that is linked from the Data API documentation (free but slow).
- **Refresh token trap:** a Google Cloud project whose OAuth consent screen is **external + "Testing"** gets refresh tokens that **expire after 7 days** (https://developers.google.com/identity/protocols/oauth2 , section "Refresh token expiration"). Set the publishing status to **"In production"** (it may show an "unverified app" warning for your own account - acceptable for a personal tool; verification is optional for personal use) so the token no longer has the 7-day limit (Google may still revoke tokens that are revoked by you or long unused - see the same page). Put the token in GitHub Secrets.
- Altered/synthetic content: our voices are synthetic; the video is clearly stylised data graphics. In YouTube Studio's upload settings, answer the "altered or synthetic content" disclosure honestly (YouTube's policy: realistic synthetic voices/people of real persons need disclosure; stylised TTS narration of facts usually does not - **search YouTube Help for "altered or synthetic content" disclosure and decide**). Mark "Made for kids: No".
- Metadata template (daily): title `"CSE Daily Briefing – 15 Dec 2026 | Colombo Stock Exchange #Shorts"`, description with the data credit and disclaimer "Not financial advice. Data: cse.lk", tags, category 25 (News & Politics) or 27 (Education), language en, `privacyStatus` explicit, `selfDeclaredMadeForKids=false`. Video 2 title "CSE Sector Report – 15 Dec 2026".
- Library: `google-api-python-client` + `google-auth-oauthlib` (free, open-source). Not installed/pinned yet (add to requirements when implementing).

## 3. Instagram (Graph/Instagram Platform "Content Publishing" - Reels)
Official guide: https://developers.facebook.com/docs/instagram-platform/content-publishing . Overview/access levels: https://developers.facebook.com/docs/instagram-platform/overview
- **Account:** Instagram **professional** account (Business or Creator). Depending on the login variant it may also need a linked **Facebook Page**:
| Variant | Token | Permissions | Needs Facebook Page? |
|---|---|---|---|
| Instagram API with **Instagram Login** (simplest) | Instagram User access token | `instagram_business_basic`, `instagram_business_content_publish` | no |
| Instagram API with Facebook Login | Facebook Page access token | `instagram_basic`, `instagram_content_publish`, `pages_read_engagement` | yes |
- Process (2 calls): (1) `POST /<IG_ID>/media` with `media_type=REELS`, `video_url=<public URL>`, `caption` → container id; (2) poll `GET /<container>?fields=status_code` until FINISHED; (3) `POST /<IG_ID>/media_publish` with `creation_id`. The guide says **"the media must be hosted on a publicly accessible server at the time of the attempt"** (they cURL it) - or use the **resumable upload** (`rupload.facebook.com`) to send the file directly (documented option) so no hosting is needed.
- **Limits:** 100 API-published posts per 24-hour moving window per account (we need 2). Standard Access is enough "if your app only serves your Instagram professional account or an account you manage" (overview page) → **no app review needed for personal use** (you add yourself as a tester/role).
- **Token:** the short-lived token is exchanged for a **long-lived token valid 60 days**, refreshable via `GET https://graph.instagram.com/refresh_access_token` ("refresh a valid long-lived access token for another 60 days") (https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/business-login). Plan: monthly refresh job that stores the new token in GitHub Secrets (needs a fine-grained PAT with secrets write, or run the refresh on the box). If the token expires, someone must sign in again.
- Page Publishing Authorization: if the linked Facebook Page requires PPA, publishing is blocked until completed.
- The page text near the top says "Reels and stories are not supported" next to the alt_text note; the same page lists `media_type=REELS` and Reels upload via rupload, so this sentence appears to concern alt_text only - **confirm with the first test post** (post to a private/test account first).
- Free public URL for the mp4 (if not using resumable upload): GitHub **Release asset** (public repo) or GitHub Pages; delete after publishing.
- Caption template: market date, 2-line summary of the numbers, "Not financial advice. Data: CSE.LK", hashtags (#CSE #ColomboStockExchange #SriLanka #ASPI #StockMarket). Don't use trademarks of others.

## 4. TikTok (optional, last)
- Content Posting API: https://developers.tiktok.com/doc/content-posting-api-get-started (updated 15 Dec 2026). Scope `video.publish` (direct post) / `video.upload` (draft).
- "**Until your app passes the Content Posting API audit, every direct post is restricted to private viewing**" and unaudited content "is restricted to private viewing" (same page, section "Lift the private-viewing restriction") → request the audit, **or** use **Upload as Draft** (https://developers.tiktok.com/doc/content-posting-api-reference-upload-video): the video lands in your TikTok inbox and **you press Post** (about 10 seconds a day, 100 % allowed).
- Recommendation: skip TikTok until YouTube + Instagram run reliably.

## 5. Proposed daily flow once built
1. 15:47 SLT cron → `run_daily.sh` → files `daily_output/<date>_*.mp4` with QA PASS.
2. `publish_youtube.py` (two uploads, explicit privacy, Video 1 first, Video 2 second) → logs the video ids.
3. `publish_instagram.py` (two Reels) → logs ids.
4. Failure → mark the run failed and email/notify the owner (GitHub sends failure emails automatically); **never publish if QA failed or exit code ≠ 0**.
5. On exit 3 (holiday) nothing is posted (optionally post nothing at all - "no trading day = no video").
Publishing scripts are written (section 0) but untested against real accounts. Rules for them: read secrets only from environment variables; never print tokens; first run in "private/test" mode; keep a log `publish_log.csv` (date, platform, id).

## 6. Risks and honest notes
- cse.lk and Microsoft's TTS endpoint are unofficial/unguaranteed → monitor weekly; keep the box as fallback.
- Platform rules change (YouTube changed its private-upload policy in Nov 2026; Meta/TikTok revise often). Re-read the linked pages before building each uploader.
- Auto-posting AI-voiced financial content: keep the disclaimer; avoid advice; check each platform's financial-content and AI-disclosure rules before monetising.
- Monetisation rules (YouTube Partner Programme thresholds, Instagram/TikTok payouts) change often and were **not researched** here.
