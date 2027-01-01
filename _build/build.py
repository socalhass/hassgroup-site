#!/usr/bin/env python3
"""Builds hassgroup.com from the page files in pages/ plus the shared header and footer below.

Run:  python3 build.py <output folder>
Every page is plain HTML when built, so a page can also be edited by hand afterwards.
Change the header, footer or license line HERE so every page stays the same.
"""
import os, re, shutil, sys, json, html

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://hassgroup.com"

# ---- facts used in more than one place -------------------------------------
BRAND = "HASS GROUP"
BROKER = "LPT Realty"
AGENT = "Andy Hass"
LICENSE_NAME = "Darrell Andre Hass"
DRE = "01894430"
BROKER_DRE = "02248983"
PHONE = "(805) 888-0133"
TEL = "+18058880133"
EMAIL = "hassgroupusa@gmail.com"
ADDRESS = ("9452 Telephone Rd, Suite 210", "Ventura, CA 93004")
YEAR = "2026"
LEAD_ENDPOINT = ""   # where forms post. Empty = the form opens the visitor's email app.
HASSBOT_ENDPOINT = ""    # address of the Hassbot chat server (see hassbot/README.md). Empty = no Hassbot chat on the live site.
PREVIEW = "--preview" in sys.argv   # private Claude preview: Hassbot answers through the viewer's own Claude account
HASSBOT_ON = bool(HASSBOT_ENDPOINT) or PREVIEW

NAV = [("buy.html", "Buy"), ("sell.html", "Sell"), ("search.html", "Search"),
       ("listings.html", "Listings"), ("areas.html", "Areas"), ("about.html", "About")]


STAR_SMALL = '<svg viewBox="0 0 10 10" aria-hidden="true"><rect width="10" height="10"/></svg>'  # small square marker before labels

# LOGO: Andy's HassGroup logo (house mark in red and navy, April 2025 brand sheet; it was on the old site).
# Vector files live in static/img: logo.svg (color), logo-white.svg (for dark backgrounds), logo-mark.svg (mark only).
def _svg(name):
    return open(os.path.join(HERE, "static", "img", name), encoding="utf-8").read().replace(' role="img" aria-label="HassGroup"', ' aria-hidden="true" focusable="false"')

LOGO = _svg("logo.svg")
LOGO_WHITE = _svg("logo-white.svg")
MARK_WHITE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 98" aria-hidden="true">'
              + LOGO_WHITE[LOGO_WHITE.index("<polygon"):LOGO_WHITE.index("<path")] + '</svg>')
FAVICON = open(os.path.join(HERE, "static", "img", "logo-mark.svg"), encoding="utf-8").read()

EHO = (
    '<svg viewBox="0 0 48 48" role="img" aria-label="Equal Housing Opportunity">'
    '<path fill-rule="evenodd" d="M24 3 2 18v6h5v19h34V24h5v-6L24 3Zm0 6.2L36 17.4V38H12V17.4L24 9.2ZM16 22h16v5H16v-5Zm0 8h16v5H16v-5Z"/>'
    '</svg>'
)

def header(active):
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == active else ''
        links.append('<a href="%s"%s>%s</a>' % (href, cur, label))
    cur = ' aria-current="page"' if active == "contact.html" else ''
    links.append('<a class="nav-cta" href="contact.html"%s>Contact</a>' % cur)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="licbar">
  <div class="wrap">
    <span><b>{AGENT}</b>, REALTOR&reg; &middot; DRE# {DRE}</span>
    <a href="tel:{TEL}">{PHONE}</a>
  </div>
</div>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="HASS GROUP home">{LOGO}</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav"><span aria-hidden="true"></span><b>Menu</b></button>
    <nav class="nav" id="nav" aria-label="Main">
      {"".join(links)}
    </nav>
  </div>
</header>'''


def footer():
    return f'''<footer class="site-foot">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <a class="brand" href="index.html" aria-label="HASS GROUP home">{LOGO_WHITE}</a>
      <p class="foot-tag">Real estate in Ventura and Santa Barbara counties.</p>
      <p class="foot-lic"><b>{AGENT}</b> ({LICENSE_NAME}), REALTOR&reg;<br>
      DRE#&nbsp;{DRE} &middot; LPT&nbsp;Realty, DRE#&nbsp;{BROKER_DRE}</p>
    </div>
    <div>
      <h2>Explore</h2>
      <ul>
        <li><a href="buy.html">Buy a home</a></li>
        <li><a href="sell.html">Sell a home</a></li>
        <li><a href="search.html">Search homes</a></li>
        <li><a href="listings.html">Listings</a></li>
        <li><a href="areas.html">Areas</a></li>
        <li><a href="about.html">About Andy</a></li>
      </ul>
    </div>
    <div>
      <h2>More</h2>
      <ul>
        <li><a href="rentals/113-n-alvarado.html">Garden Residence for rent</a></li>
        <li><a href="international.html">International</a></li>
        <li><a href="ai.html">HASS GROUP AI</a></li>
        <li><a href="contact.html">Contact</a></li>
      </ul>
    </div>
    <div>
      <h2>Contact</h2>
      <ul class="foot-contact">
        <li><span>Call or text</span><a href="tel:{TEL}">{PHONE}</a></li>
        <li><span>Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li><span>Mail</span><address>{ADDRESS[0]}<br>{ADDRESS[1]}</address></li>
      </ul>
    </div>
  </div>
  <div class="wrap"><div class="foot-bottom">
    <div class="eho">{EHO}<span>Equal Housing Opportunity</span></div>
    <nav class="foot-legal" aria-label="Legal">
      <a href="privacy.html">Privacy</a>
      <a href="terms.html">Terms</a>
      <a href="fair-housing.html">Fair Housing</a>
      <a href="accessibility.html">Accessibility</a>
      <a href="https://www2.dre.ca.gov/publicasp/pplinfo.asp?License_id={DRE}" rel="noopener">Check this license at the DRE</a>
    </nav>
    <p class="foot-small">{BRAND} is the team name of {AGENT}, a real estate salesperson licensed by the California Department of Real Estate (DRE# {DRE}) with {BROKER} (DRE# {BROKER_DRE}). REALTOR&reg; is a registered mark of the National Association of REALTORS&reg;. Information on this site is believed reliable but is not guaranteed. &copy; {YEAR} {BRAND}.</p>
  </div></div>
</footer>'''


# ---- Hassbot, the site's AI chat -------------------------------------------------
# Pages mark Hassbot-only parts with {{#HASSBOT}} ... {{/HASSBOT}}. They show only when the chat is on.
def hassbot_blocks(body):
    if HASSBOT_ON:
        return body.replace("{{#HASSBOT}}", "").replace("{{/HASSBOT}}", "")
    return re.sub(r"\{\{#HASSBOT\}\}.*?\{\{/HASSBOT\}\}\n?", "", body, flags=re.S)


ARROW = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">'
         '<path d="M12 19V5M5 12l7-7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def hassbot_markup():
    if not HASSBOT_ON:
        return ""
    return f"""<button class="hassbot-launch" type="button" aria-expanded="false" aria-controls="hassbot-panel"><span class="hassbot-mark">{MARK_WHITE}</span>Ask Hassbot</button>
<section class="hassbot-panel" id="hassbot-panel" role="dialog" aria-label="Chat with Hassbot AIQ, the HASS GROUP AI" data-endpoint="{HASSBOT_ENDPOINT}" hidden>
  <div class="hassbot-head"><span class="hassbot-mark">{MARK_WHITE}</span><b>Hassbot AIQ</b><button class="hassbot-close" type="button" aria-label="Close chat">&times;</button></div>
  <div class="hassbot-log" role="log" aria-live="polite"></div>
  <form class="hassbot-form">
    <input id="hassbot-q" name="q" maxlength="500" autocomplete="off" placeholder="Ask anything" aria-label="Your question for Hassbot">
    <button type="submit" aria-label="Send">{ARROW}</button>
  </form>
  <p class="hassbot-fine">Hassbot is an AI and can be wrong. It does not give legal, tax or lending advice. <a href="privacy.html">Privacy</a></p>
</section>
"""


def hassbot_scripts():
    if not HASSBOT_ON:
        return ""
    prompt = '<script src="js/hassbot-prompt.js" defer></script>\n' if not HASSBOT_ENDPOINT else ''
    return prompt + '<script src="js/hassbot.js" defer></script>\n'


# What Hassbot knows: its rules, Andy's local notes, and the words on the site's own pages.
HASSBOT_PAGES = [("sell.html", "Selling with HASS GROUP"), ("buy.html", "Buying with HASS GROUP"),
             ("areas.html", "Areas and market figures"), ("listings.html", "Listings"),
             ("search.html", "Home search"), ("about.html", "About HASS GROUP and Andy Hass"),
             ("international.html", "International clients"), ("ai.html", "HASS GROUP AI"),
             ("contact.html", "Contact")]
RENTAL_PAGE = [os.path.join(HERE, "..", "rentals", "113-n-alvarado.html"),
               os.path.join(HERE, "..", "rental_patched", "113-n-alvarado.html")]


def _text(markup):
    m = re.sub(r"(?is)<!--.*?-->", " ", markup)
    m = re.sub(r"(?is)<(script|style|svg|form|iframe|nav|select|head|footer|noscript)\b.*?</\1>", " ", m)
    m = re.sub(r"(?i)<(br|/p|/h[1-6]|/li|/div|/section|/article|/dt|/dd|/summary|/details|/tr|/blockquote|/figcaption)\b[^>]*>", "\n", m)
    m = html.unescape(re.sub(r"<[^>]+>", " ", m))
    lines = [re.sub(r"[ \t\xa0]+", " ", line).strip() for line in m.splitlines()]
    return "\n".join(line for line in lines if line)


def hassbot_prompt():
    d = os.path.join(HERE, "hassbot")
    rules = open(os.path.join(d, "rules.txt"), encoding="utf-8").read().strip()
    notes = open(os.path.join(d, "local-notes.txt"), encoding="utf-8").read().strip()
    parts = [rules, "FACTS", notes]
    for name, label in HASSBOT_PAGES:
        meta, body = read_page(os.path.join(HERE, "pages", name))
        body = re.sub(r"\{\{#HASSBOT\}\}.*?\{\{/HASSBOT\}\}", " ", body, flags=re.S)
        body = body.replace("{{STAR}}", "").replace("{{MARK}}", "").replace("{{PHONE}}", PHONE).replace("{{TEL}}", TEL) \
                   .replace("{{EMAIL}}", EMAIL).replace("{{DRE}}", DRE).replace("{{BROKER_DRE}}", BROKER_DRE).replace("{{ENDPOINT}}", "")
        parts.append("=== %s (page: %s) ===\n%s" % (label, name, _text(body)))
    for path in RENTAL_PAGE:
        if os.path.exists(path):
            raw = open(path, encoding="utf-8").read()
            parts.append("=== The Garden Residence, 113 N Alvarado St, for rent (page: rentals/113-n-alvarado.html) ===\n" + _text(raw))
            break
    return "\n\n".join(parts) + "\n"


def write_hassbot(out):
    """Builds the Hassbot server file (hassbot/worker.js) and, for the private preview, the prompt the page uses."""
    prompt = hassbot_prompt()
    d = os.path.join(HERE, "hassbot")
    tpl = open(os.path.join(d, "worker.template.js"), encoding="utf-8").read()
    assert '/*__PROMPT__*/""' in tpl
    open(os.path.join(d, "worker.js"), "w", encoding="utf-8").write(tpl.replace('/*__PROMPT__*/""', json.dumps(prompt)))
    if HASSBOT_ON and not HASSBOT_ENDPOINT:
        open(os.path.join(out, "js", "hassbot-prompt.js"), "w", encoding="utf-8").write("window.HASSBOT_PROMPT=" + json.dumps(prompt) + ";\n")
    return prompt


def jsonld():
    data = {
        "@context": "https://schema.org",
        "@type": "RealEstateAgent",
        "name": BRAND,
        "url": SITE + "/",
        "image": SITE + "/img/share.jpg",
        "telephone": TEL,
        "email": EMAIL,
        "address": {"@type": "PostalAddress", "streetAddress": ADDRESS[0],
                    "addressLocality": "Ventura", "addressRegion": "CA", "postalCode": "93004", "addressCountry": "US"},
        "areaServed": [{"@type": "AdministrativeArea", "name": "Ventura County, California"},
                       {"@type": "AdministrativeArea", "name": "Santa Barbara County, California"}],
        "employee": {"@type": "Person", "name": AGENT, "jobTitle": "REALTOR, California DRE# " + DRE},
        "parentOrganization": {"@type": "Organization", "name": BROKER},
    }
    return '<script type="application/ld+json">' + json.dumps(data, separators=(",", ":")) + '</script>'


def redirect_page(slug, meta):
    target = meta["redirect"]
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(meta["title"])}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{SITE}/{"" if target.split("#")[0] == "index.html" else target.split("#")[0]}">
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
<p><a href="{target}">This page has moved. Continue to HASS GROUP.</a></p>
</body>
</html>
'''


def page(slug, meta, body):
    title = meta["title"]
    desc = meta["description"]
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ''
    canonical = SITE + "/" + ("" if slug == "index.html" else slug)
    extra = jsonld() if slug == "index.html" else ''
    base = '<base href="/">\n' if slug == "404.html" else ''
    form_ep = LEAD_ENDPOINT
    body = hassbot_blocks(body)
    body = body.replace("{{STAR}}", STAR_SMALL).replace("{{PHONE}}", PHONE).replace("{{TEL}}", TEL) \
               .replace("{{EMAIL}}", EMAIL).replace("{{DRE}}", DRE).replace("{{BROKER_DRE}}", BROKER_DRE) \
               .replace("{{ENDPOINT}}", form_ep).replace("{{MARK}}", MARK_WHITE).replace("{{ARROW}}", ARROW)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{base}<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
{robots}<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="HASS GROUP">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/img/share.jpg">
<meta name="theme-color" content="#172A72">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/jost-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/site.css">
{extra}
</head>
<body>
{header(meta.get("nav", ""))}
<main id="main">
{body.strip()}
</main>
{footer()}
{hassbot_markup()}<script src="js/site.js" defer></script>
{hassbot_scripts()}</body>
</html>
'''


def read_page(path):
    raw = open(path, encoding="utf-8").read()
    head, _, body = raw.partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body


def main(out):
    os.makedirs(out, exist_ok=True)
    for sub in ("css", "js", "fonts", "img"):
        src = os.path.join(HERE, "static", sub)
        dst = os.path.join(out, sub)
        os.makedirs(dst, exist_ok=True)
        for name in sorted(os.listdir(src)):
            shutil.copy2(os.path.join(src, name), os.path.join(dst, name))
    favicon = FAVICON
    open(os.path.join(out, "img", "favicon.svg"), "w", encoding="utf-8").write(favicon)
    urls = []
    for name in sorted(os.listdir(os.path.join(HERE, "pages"))):
        if not name.endswith(".html"):
            continue
        meta, body = read_page(os.path.join(HERE, "pages", name))
        if meta.get("redirect"):
            open(os.path.join(out, name), "w", encoding="utf-8").write(redirect_page(name, meta))
            continue
        open(os.path.join(out, name), "w", encoding="utf-8").write(page(name, meta, body))
        if not meta.get("noindex"):
            urls.append(SITE + "/" + ("" if name == "index.html" else name))
    urls.append(SITE + "/rentals/113-n-alvarado.html")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += ["  <url><loc>%s</loc></url>" % u for u in urls] + ["</urlset>", ""]
    open(os.path.join(out, "sitemap.xml"), "w").write("\n".join(sm))
    open(os.path.join(out, "robots.txt"), "w").write("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE)
    prompt = write_hassbot(out)
    print("built", len(urls), "pages into", out, "| Hassbot:", "on" if HASSBOT_ON else "off", "| Hassbot prompt:", len(prompt), "characters")


if __name__ == "__main__":
    _args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(_args[0] if _args else os.path.join(HERE, "..", "out"))
