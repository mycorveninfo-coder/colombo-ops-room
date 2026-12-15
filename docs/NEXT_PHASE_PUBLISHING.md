# NEXT PHASE - FREE AUTOMATION AND PUBLISHING (research of 15 Dec 2026; **not built yet**)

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
A template is in `docs/templates/daily.yml.example` (kept out of `.github/` on purpose so nothing runs until you decide; copy it to `.github/workflows/daily.yml` when ready).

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
Publishing scripts are **not written** because they cannot be tested without your accounts. Rules for them: read secrets only from environment variables; never print tokens; first run in "private/test" mode; keep a log `publish_log.csv` (date, platform, id).

## 6. Risks and honest notes
- cse.lk and Microsoft's TTS endpoint are unofficial/unguaranteed → monitor weekly; keep the box as fallback.
- Platform rules change (YouTube changed its private-upload policy in Nov 2026; Meta/TikTok revise often). Re-read the linked pages before building each uploader.
- Auto-posting AI-voiced financial content: keep the disclaimer; avoid advice; check each platform's financial-content and AI-disclosure rules before monetising.
- Monetisation rules (YouTube Partner Programme thresholds, Instagram/TikTok payouts) change often and were **not researched** here.
