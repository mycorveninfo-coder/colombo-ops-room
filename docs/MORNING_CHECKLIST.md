# MORNING CHECKLIST - finishing the publishing setup (written 16 Dec 2026, 01:02 SLT)

Short list of what only YOU can do, in order. Everything else is already built. Nothing is posted anywhere until step 12.

## Already done (status on 16 Dec 2026)
- **Automation:** GitHub makes both videos every weekday at 3:47 PM Sri Lanka time, free. Publishing is switched OFF.
- **YouTube:** the channel **"CSE daily"** (id `UCsyXV9unJ454Rwujjl5CMaA`) is connected. The three YouTube keys are saved in GitHub. The Google app is published ("In production"), so the key does not expire after 7 days.
  - Private test uploads (only you can see them, signed in as dailyinfocse):
    - Daily Briefing: https://youtu.be/Zb3Smoi8Grk
    - Sector Report: https://youtu.be/_FurgQlIfEU
- **Instagram:** @dailyinfocse is already a **Professional** account. The rest is waiting for step 1.
- **Facebook:** the posting script is written (`publish/facebook_reel.py`) and tested without posting. It waits for a Facebook Page and its key (steps 8-10).
- **Website pages** (used by the Google sign-in screen):
  - Home: https://mycorveninfo-coder.github.io/colombo-ops-room/
  - Privacy: https://mycorveninfo-coder.github.io/colombo-ops-room/privacy.html
  - Terms: https://mycorveninfo-coder.github.io/colombo-ops-room/terms.html

## Your steps

### Meta (Instagram + Facebook) - about 20 minutes
1. **Verify your phone** for the Meta developer account: open https://developers.facebook.com/async/registration/dialog/?src=default while signed in to Facebook as dailyinfocse, enter your mobile number, type the SMS code, and finish.
2. **Create a Meta app:** go to https://developers.facebook.com/apps → **Create app**. Name it "Colombo Ops Room". When asked for a use case, pick the one for **Instagram** ("Manage messaging & content on Instagram" or similar). If asked for a business portfolio, you may skip it.
3. **Add Instagram:** in the app, open **Instagram → API setup with Instagram login**. (This setup does **not** need a Facebook Page linked to the Instagram account.)
4. **Add the account:** under "Generate access tokens", press **Add account** and sign in as @dailyinfocse. If Meta asks you to accept a tester invite, accept it in Instagram → Settings → Apps and websites → Tester invites.
5. **Make the token:** press **Generate token** next to @dailyinfocse, allow access, and copy the token. Also copy the **Instagram account ID** shown there (a long number).
6. Tell me the token and ID are ready. I will give you the secure box to paste them into; **never paste them in chat**. They become the GitHub secrets `IG_ACCESS_TOKEN` and `IG_USER_ID`.

### Facebook Page
7. Do you have a Facebook Page? **Instagram does not need one, but Facebook posting does**, because the Reels API only posts to Pages, not personal profiles. If you have none: on Facebook press **Create → Page**, name it (for example "Colombo Ops Room"), category "Media".
8. In the same Meta app, add the use case **"Manage everything on your Page"** (or the product "Facebook Login for Business").
9. Open **Graph API Explorer** (https://developers.facebook.com/tools/explorer/), choose the app, choose **User token**, add the permissions `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, press **Generate access token** and allow your Page.
10. Ask for `me/accounts` in the Explorer and copy the Page's `id` and its `access_token`. Tell me; I will give you the secure box. They become `FB_PAGE_ID` and `FB_PAGE_ACCESS_TOKEN`. I will first save the reel as a **draft** on the Page as a test (`FB_STATE=draft`).

### Going public
11. Watch the two private YouTube tests above. Optionally rename the channel from "CSE daily" to the final name in YouTube Studio.
12. When you are happy, say **"go public"**. Then these two GitHub **variables** (Settings → Secrets and variables → Actions → Variables) are set:
    - `PUBLISH_ENABLED` = `true`
    - `YT_PRIVACY` = `public`
    Instagram and Facebook only start once their secrets from steps 6 and 10 exist.
