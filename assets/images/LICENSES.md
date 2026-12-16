# Image library (design v2) - sources and licences

29 vertical images (1080x1920 JPEG) made **once** for this project on 16 Dec 2026 with the Grok Bot image generator (GenerateImage tool).
They are original AI-generated illustrations: no stock photos, no copyrighted photos, no company logos, no text, no real identifiable people.
After generation they were cropped/scaled to 1080x1920 and brightened (FFmpeg eq filter) so they read well on phones.
The daily GitHub run does NOT generate images: it only picks from this fixed set (mapping: images.json) by topic and CSE sector.
On screen every photo panel is labelled "ILLUSTRATIVE IMAGE".

| File | Used for |
|---|---|
| colombo_skyline_night, colombo_skyline_dusk | city / turnover |
| trading_floor | indices (flat day), S&P SL20 shot |
| screens_red, screens_green | indices down / up, sector rank orders |
| foreign_money_out, foreign_money_in | foreign flow |
| ops_room | breadth order |
| sector_* (20 files + tea plantations alternative) | one per CSE GICS sector (see images.json) |

Licence: owned by the channel owner (generated for her); free to use in the CSE daily videos.

## Earth and map textures (assets/earth/)
- earth_night_8k.jpg: NASA Earth Observatory "Black Marble 2016" (BlackMarble_2016_3km), resized. NASA imagery, public domain (credit: NASA Earth Observatory).
- earth_day_4k.jpg: NASA "Blue Marble: Next Generation" via NASA GIBS (BlueMarble_NextGeneration), public domain.
- lka_closeup.jpg: Sri Lanka close-up built from NASA GIBS BlueMarble_NextGeneration + BlueMarble_ShadedRelief_Bathymetry and Black Marble 2016 (tile C1), styled (slate-blue relief + city lights) by our script. Public domain sources.
- Sri Lanka outline: Natural Earth 1:10m (public domain), app/src/lka.json.
- Logo (assets/brand/logo.jpg): the owner's own channel logo.
