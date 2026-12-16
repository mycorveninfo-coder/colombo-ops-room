# MORNING CHECKLIST - publishing setup (updated 16 Dec 2026, morning SLT)

Short list. Almost everything is done. Nothing is posted publicly until the last step.

## Done
- **Automation:** GitHub makes both videos every weekday at 3:47 PM Sri Lanka time, free. Publishing is switched OFF.
- **YouTube:** channel **"CSE daily"** is connected. Private test uploads (only you can see them, signed in as dailyinfocse):
  - Daily Briefing: https://youtu.be/Zb3Smoi8Grk
  - Sector Report: https://youtu.be/_FurgQlIfEU
- **Meta:** your phone is verified and the app **"Colombo Ops Room Publisher"** exists.
- **Facebook Page:** ["CSE daily"](https://www.facebook.com/profile.php?id=61597690678090) (Page ID `1544717868717458`) exists with the logo.
- **Instagram:** @dailyinfocse is linked to that Page.
- **One key for both:** a never-expiring Page key posts to Facebook **and** Instagram. It is saved in GitHub as secrets
  `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN`, `IG_USER_ID`, `IG_ACCESS_TOKEN` (plus `META_USER_TOKEN`, a spare).
- **Safe tests (16 Dec, morning):**
  - Facebook: one Daily Briefing saved as a **draft** on the Page (video id `1375546154583522`). It is **not published** (the API says `published: false`). You can see it in Meta Business Suite → Content → Drafts, and delete it there if you like.
  - Instagram: one video was uploaded and prepared (`FINISHED`) but **not published**. The Instagram account still has 0 posts.
- **Weekly key check:** workflow **"meta-token-health"** runs every Monday 8:53 AM Sri Lanka time. If the key stops working, the run fails and GitHub emails you.

## Left for you
1. Watch the two private YouTube tests above. Optionally rename the channel in YouTube Studio.
2. When you are happy, say **"go public"**. Then these two GitHub **variables** are set:
   - `PUBLISH_ENABLED` = `true`
   - `YT_PRIVACY` = `public`

## If the weekly key check fails
See `NEXT_PHASE_PUBLISHING.md`, section "Meta token health". The key's "data access" ends around **16 Mar 2027**; the check warns 30 days before.
