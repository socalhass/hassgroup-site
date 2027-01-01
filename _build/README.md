# How hassgroup.com is built

The pages in the top folder are plain HTML and are what GitHub Pages publishes.
They are generated from this folder so the header, footer and license line stay identical on every page.

- `pages/` : one file per page (title, description, then the page content)
- `static/` : styles, script, font and images, copied as they are
- `build.py` : puts the header and footer around each page

To rebuild after a change, from the top folder of the site:

    python3 _build/build.py .

Rules for this site (Andy, 12/31/2026):
- The name is HASS GROUP. The logo is the HassGroup house mark in navy and red (static/img/logo.svg, logo-white.svg, logo-mark.svg). Never the red H with a star.
- LPT Realty is NOT in the header. It appears only at the bottom, beside Andy's license number, and in the license card on the About page.
- Andy's photo is not on the home page. A small one is on the About page.
- Market: Ventura County and Santa Barbara County. Never "California Real Estate".
- Look: bold plain sans (Jost). Navy #172A72 and red #DF002C come from the logo; bright blue #2F56E0 is the accent.
- Every market number shows its source and date. No claims we cannot back up.
- rentals/113-n-alvarado.html is edited by hand and is not built from here.
- Where the contact forms send: `LEAD_ENDPOINT` in build.py. Empty means the form opens the visitor's email app.

## The pitch (Andy, 12/31/2026)
- "Sell it fast. For maximum cash." Everything runs on AI: its own website and 3D virtual tour for every home, targeted marketing pushed hard, real money spent on ads. Never "sell it for what it's worth".
- "HASS GROUP AIQ Search" is the name of the MLS search page.

## Hassbot, the chat (Andy saw it in the preview 12/31/2026 and likes it)
- Hassbot is the site's AI chat. It is OFF on the live site until `HASSBOT_ENDPOINT` in build.py is set. See `hassbot/README.md`.
- Parts of a page that should show only when Hassbot is on go between `{{#HASSBOT}}` and `{{/HASSBOT}}`.
- `python3 build.py <folder> --preview` builds the private-preview copy, where Hassbot uses the viewer's Claude account.

## Andy's photo (12/31/2026)
- About page only: the full portrait (face, puppy, hands, tie and suit), 280px wide (230px on phones), never a tight crop of the face. Use the softened v3 headshot in 02 HASS GROUP/Headshots. Never large, never on the home page.

## Red (Andy, 12/31/2026)
- The site red is #B22234, the darker red of the American flag. The brighter #DF002C read as "blood red" to Andy. The logo on the site uses the same darker red; the master logo files are unchanged.
