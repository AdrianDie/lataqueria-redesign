# -*- coding: utf-8 -*-
"""Bygger alle sidene til lataqueria.no som ferdig statisk HTML.
Kjør fra repo-roten:  python _src/build.py
Menydata: _src/menu-no.json og _src/menu-en.json. Endre der, og bygg på nytt."""
import sys
import json, os, re, html
from datetime import date
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://lataqueria.no/"
TODAY = date.today().isoformat()
E = html.escape

BOOK = "https://booking.gastroplanner.no/lataqueria/t"
WOLT = "https://wolt.com/en/nor/bergen/restaurant/la-taqueria-bergen"
GIFT = "https://givn.no/shop/la-taqueria"
TEL, TEL_SHOW = "tel:+4740318407", "403 18 407"
MAIL = "post@lataqueria.no"
FB, IG = "https://www.facebook.com/lataqueria.no/", "https://www.instagram.com/lataqueria.no/"
MAPS_DIR = "https://www.google.com/maps/dir/?api=1&destination=60.39181%2C5.32081"
MAPS_REVIEWS = "https://www.google.com/maps/search/?api=1&query=La%20Taqueria%20Engen%208%20Bergen"

# side-nøkkel -> sti per språk
PATHS = {
    "home":     {"no": "",            "en": "en/"},
    "menu":     {"no": "meny/",       "en": "en/menu/"},
    "buffet":   {"no": "tacobuffet/", "en": "en/taco-buffet/"},
    "catering": {"no": "catering/",   "en": "en/catering/"},
    "privacy":  {"no": "personvern/", "en": "en/privacy/"},
}

# ---------- ikoner ----------
I = {
 "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "out": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>',
 "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
 "close": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
 "chili": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 6c0-2 1.5-3 3-3"/><path d="M14 7c2-1.5 5-.5 5 2.5 0 5-5 10.5-13 11 1.5-1 3-3 3.5-6 .5-3.5 2-6 4.5-7.5Z"/></svg>',
 "leaf": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15M5 19l7-7"/></svg>',
 "heart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z"/></svg>',
 "bike": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="17" r="3"/><circle cx="18" cy="17" r="3"/><path d="M6 17l4-8h5l3 8M10 9 8 5H6M15 9l-1-3h3"/></svg>',
 "award": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 7 5-3 5 3-1.5-7"/></svg>',
 "star": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#e0952f" d="m12 2.5 2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg>',
 "star_part": '<svg viewBox="0 0 24 24" aria-hidden="true"><defs><linearGradient id="g3"><stop offset="30%" stop-color="#e0952f"/><stop offset="30%" stop-color="#e3c9b0"/></linearGradient></defs><path fill="url(#g3)" d="m12 2.5 2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg>',
}

# ---------- bilder ----------
ALT = {
 "no": {
  "bartender": "Bartender heller en cocktail i baren hos La Taqueria",
  "tacos-rodlok": "Tacos med syltet rødløk og koriander hos La Taqueria i Bergen",
  "grillrett": "Grillrett med paprika, lime og koriander",
  "bord-tacos": "Bord dekket med tacos, guacamole og chili",
  "nachos-chili": "Nachos med guacamole og grønn chili",
  "delemeny": "Delemeny med tacos, fajitas, enchiladas, tortillas og dessert sett ovenfra",
  "nachos-kjott": "Nachos med kjøtt, ostesaus, syltet rødløk og lime",
  "tacos-kjott": "Tre tacos med kjøtt, koriander og syltet rødløk",
  "tostada": "Tostada med guacamole, lime og paprika",
  "churros-dip": "Churros med dip hos La Taqueria",
  "bartender-bar": "Bartender skjenker cocktail i baren hos La Taqueria",
  "taco-chili": "Taco med grillet chili og lime",
  "rett-guacamole": "Varm rett med guacamole, syltet rødløk og grillet lime",
  "loaded-nachos": "Nachos de la Casa med ostesaus og syltet rødløk",
  "taco-hand": "Al Pastor-taco med fersk lime",
  "shrimp-tostada": "Reker med koriander og lime på sprø maistortilla",
  "churros": "Sprø churros på tallerken",
  "spread-2": "Bord fylt med tacos, nachos og cocktails sett ovenfra",
  "spread-1": "Bord med tacos, tortillas, enchiladas og fajitas til deling",
  "skaal": "Fire venner skåler med sangria hos La Taqueria",
  "spread-3": "Nachos, tacos og cocktails på bordet",
  "spread-avocado": "Reketacos, nachos og cocktails på bordet",
  "clean-tostadas": "To reketostadas med syltet rødløk og koriander",
  "nachos-salsa": "Nachos med fersk pico de gallo og lime",
  "cocktail": "Cocktail blandes i baren hos La Taqueria",
 },
 "en": {
  "bartender": "Bartender pouring a cocktail at the La Taqueria bar",
  "tacos-rodlok": "Tacos with pickled red onion and coriander at La Taqueria in Bergen",
  "grillrett": "Grilled dish with peppers, lime and coriander",
  "bord-tacos": "Table set with tacos, guacamole and chilli",
  "nachos-chili": "Nachos with guacamole and green chilli",
  "delemeny": "Sharing menu with tacos, fajitas, enchiladas, tortillas and dessert seen from above",
  "nachos-kjott": "Nachos with meat, cheese sauce, pickled red onion and lime",
  "tacos-kjott": "Three tacos with meat, coriander and pickled red onion",
  "tostada": "Tostada with guacamole, lime and peppers",
  "churros-dip": "Churros with dip at La Taqueria",
  "bartender-bar": "Bartender pouring a cocktail at the bar at La Taqueria",
  "taco-chili": "Taco with grilled chilli and lime",
  "rett-guacamole": "Hot dish with guacamole, pickled red onion and grilled lime",
  "loaded-nachos": "Nachos de la Casa with cheese sauce and pickled red onion",
  "taco-hand": "Al Pastor taco with fresh lime",
  "shrimp-tostada": "Prawns with coriander and lime on a crispy corn tortilla",
  "churros": "Crispy churros on a plate",
  "spread-2": "Table full of tacos, nachos and cocktails seen from above",
  "spread-1": "Table with tacos, tortillas, enchiladas and fajitas for sharing",
  "skaal": "Four friends toasting with sangria at La Taqueria",
  "spread-3": "Nachos, tacos and cocktails on the table",
  "spread-avocado": "Prawn tacos, nachos and cocktails on the table",
  "clean-tostadas": "Two prawn tostadas with pickled red onion and coriander",
  "nachos-salsa": "Nachos with fresh pico de gallo and lime",
  "cocktail": "Cocktail being mixed at the La Taqueria bar",
 },
}
_dims = {}
def dims(file):
    if file not in _dims:
        with Image.open(os.path.join(ROOT, "assets", "img", file)) as im:
            _dims[file] = im.size
    return _dims[file]

def img(ctx, name, sizes="100vw", eager=False, cls="", alt=None):
    R = ctx["R"]; w, h = dims(name + ".webp")
    a = ALT[ctx["lang"]].get(name, "") if alt is None else alt
    mid = f'{R}assets/img/{name}-800.webp 800w, ' if os.path.exists(os.path.join(ROOT, 'assets', 'img', name + '-800.webp')) else ''
    srcset = f'{R}assets/img/{name}-480.webp 480w, {mid}{R}assets/img/{name}.webp {w}w'
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img src="{R}assets/img/{name}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{E(a)}" {load}{c}>')

# ---------- tekster ----------
T = {
 "no": {
  "nav": [("menu", "Meny"), ("buffet", "Taco buffet"), ("catering", "Catering")],
  "about": "Om oss", "contact": "Kontakt", "gift": "Gavekort",
  "book": "Book bord", "order": "Bestill levering", "call": "Ring oss", "seemenu": "Se menyen",
  "skip": "Hopp til innholdet", "open_menu": "Åpne meny", "close_menu": "Lukk meny",
  "newtab": " (åpnes i ny fane)", "other": "English", "other_short": "EN",
  "days": [("Mandag – torsdag", "14:00 – 21:30"), ("Fredag – lørdag", "14:00 – 22:30"), ("Søndag", "14:00 – 21:30")],
  "address": "Adresse", "phone": "Telefon", "email": "E-post", "social": "Følg oss", "hours": "Åpningstider",
  "credit": "Nettside levert av", "rights": "Mamacita Restaurant og Bar AS",
 },
 "en": {
  "nav": [("menu", "Menu"), ("buffet", "Taco buffet"), ("catering", "Catering")],
  "about": "About", "contact": "Contact", "gift": "Gift cards",
  "book": "Book a table", "order": "Order delivery", "call": "Call us", "seemenu": "See the menu",
  "skip": "Skip to content", "open_menu": "Open menu", "close_menu": "Close menu",
  "newtab": " (opens in a new tab)", "other": "Norsk", "other_short": "NO",
  "days": [("Monday – Thursday", "14:00 – 21:30"), ("Friday – Saturday", "14:00 – 22:30"), ("Sunday", "14:00 – 21:30")],
  "address": "Address", "phone": "Phone", "email": "Email", "social": "Follow us", "hours": "Opening hours",
  "credit": "Website by", "rights": "Mamacita Restaurant og Bar AS",
 },
}

def href(ctx, key, anchor=""):
    return ctx["R"] + PATHS[key][ctx["lang"]] + anchor

def ext(url, label, ctx, cls="btn btn-primary", icon="out"):
    return (f'<a class="{cls}" href="{url}" target="_blank" rel="noopener">{label}'
            f'<span class="visually-hidden">{T[ctx["lang"]]["newtab"]}</span>{I[icon]}</a>')

# ---------- felles deler ----------
def head(ctx, title, desc, schema=None, image="assets/img/delemeny.webp"):
    lang, key = ctx["lang"], ctx["key"]
    if key == "404":
        can, alts = None, ""
    else:
        can = SITE + PATHS[key][lang]
        alts = "".join(f'<link rel="alternate" hreflang="{"nb" if l=="no" else "en"}" href="{SITE + PATHS[key][l]}">' for l in ("no", "en"))
        alts += f'<link rel="alternate" hreflang="x-default" href="{SITE + PATHS[key]["no"]}">'
    R = ctx["R"]
    sch = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in (schema or []))
    preload = ""
    if ctx.get("preload"):
        n = ctx["preload"]; w, _ = dims(n + ".webp")
        preload = (f'<link rel="preload" as="image" href="{R}assets/img/{n}.webp" '
                   f'imagesrcset="{R}assets/img/{n}-480.webp 480w, {R}assets/img/{n}.webp {w}w" imagesizes="100vw" fetchpriority="high">')
    return f'''<!doctype html>
<html lang="{"nb" if lang=="no" else "en"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{'<meta name="robots" content="noindex">' if key=="404" else f'<link rel="canonical" href="{can}">'}
{alts}
<meta name="theme-color" content="#1b1918">
<link rel="icon" href="{R}assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{R}assets/img/favicon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="La Taqueria">
<meta property="og:locale" content="{"nb_NO" if lang=="no" else "en_GB"}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
{f'<meta property="og:url" content="{can}">' if can else ''}
<meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{R}assets/fonts/akrobat-extrabold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{R}assets/fonts/akrobat-regular.woff2" as="font" type="font/woff2" crossorigin>
{preload}
<link rel="stylesheet" href="{R}assets/site.css">
<script src="{R}assets/samtykke.js"></script>
{sch}
</head>
<body>
<a class="skip" href="#main">{T[lang]["skip"]}</a>'''

MEGA_IMG = {"forretter": "shrimp-tostada", "starters": "shrimp-tostada", "tacos": "tacos-kjott", "taco-buffet": "bord-tacos",
            "party-mix": "delemeny", "burritos": "rett-guacamole", "quesadillas": "grillrett", "husets-spesialretter": "nachos-kjott",
            "house-specials": "nachos-kjott", "dessert": "churros"}
def mega(ctx, label):
    """Mega-meny under MENY i hovednavigasjonen (kun desktop). Alle lenker er ekte lenker til /meny/#kategori."""
    lang, R = ctx["lang"], ctx["R"]; no = lang == "no"
    menu = load_menu(lang); mp = href(ctx, "menu")
    drink_group = "Drikke" if no else "Drinks"
    cols = {"food": "", "drink": ""}; panes = ""
    for i, s in enumerate(menu):
        sid = slug(s["title"]); col = "drink" if s["group"] == drink_group else "food"
        cols[col] += f'<li><a href="{mp}#{sid}" data-cat="{sid}"{" class=active" if i == 0 else ""}>{E(s["title"])}<span aria-hidden="true">›</span></a></li>'
        if s["title"] == "Taco Buffet":
            rows = f'<li><span>Taco buffet</span><i></i><b>449,-</b></li>'
            more = (href(ctx, "buffet"), "Les om taco buffet" if no else "About the taco buffet")
        elif s["title"] == "Party Mix":
            rows = "".join(f'<li><span>{E(n)}</span><i></i><b>{E(pz)}</b></li>' for n, pz, _, _ in PACKS[lang])
            more = (mp + "#party-mix", "Se Party Mix" if no else "See Party Mix")
        else:
            rows = "".join(f'<li><span>{E(it["name"])}</span><i></i><b>{E(it["price"])}</b></li>' for it in s["items"][:7])
            more = (mp + "#" + sid, ("Se alle i " if no else "See all in ") + s["title"].lower())
        im = MEGA_IMG.get(sid, "cocktail" if col == "drink" else "bord-tacos")
        panes += (f'<div class="mega-pane{" active" if i == 0 else ""}" data-pane="{sid}">'
                  f'<div class="mega-banner"><img src="{R}assets/img/{im}-480.webp" alt="" loading="lazy" width="480" height="300"><span>{E(s["title"])}</span></div>'
                  f'<ul class="mega-rows">{rows}</ul><a class="mega-more" href="{more[0]}">{more[1]} →</a></div>')
    offers = (f'<a class="mega-offer" href="{href(ctx,"buffet")}"><img src="{R}assets/img/bord-tacos-480.webp" alt="" loading="lazy" width="80" height="80"><span><strong>Taco buffet <b>449,-</b></strong><small>{"Mandag til torsdag" if no else "Monday to Thursday"}</small></span></a>'
              f'<a class="mega-offer" href="{mp}#party-mix"><img src="{R}assets/img/delemeny-480.webp" alt="" loading="lazy" width="80" height="80"><span><strong>{"5-retters delemeny" if no else "5-course sharing menu"} <b>550,-</b></strong><small>{"Til deling, per person" if no else "For sharing, per person"}</small></span></a>'
              f'<a class="mega-offer" href="{GIFT}" target="_blank" rel="noopener"><img src="{R}assets/img/skaal-480.webp" alt="" loading="lazy" width="80" height="80"><span><strong>{"Gavekort" if no else "Gift cards"}</strong><small>{"Gi bort en smakebit av Mexico" if no else "Give a taste of Mexico"}</small></span></a>')
    cur = ' aria-current="page"' if ctx["key"] == "menu" else ""
    return (f'<div class="mega-wrap"><a class="mega-trigger" href="{mp}"{cur} aria-haspopup="true">{label}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg></a>'
            f'<div class="mega"><div class="mega-col"><p class="mega-h">{"Mat" if no else "Food"}</p><ul class="mega-cats">{cols["food"]}</ul>'
            f'<a class="btn btn-primary mega-all" href="{mp}">{"Se hele menyen" if no else "See the full menu"}{I["arrow"]}</a></div>'
            f'<div class="mega-col"><p class="mega-h">{"Drikke" if no else "Drinks"}</p><ul class="mega-cats">{cols["drink"]}</ul></div>'
            f'<div class="mega-preview">{panes}</div>'
            f'<div class="mega-col"><p class="mega-h">{"Tilbud" if no else "Offers"}</p>{offers}</div></div></div>')

def header(ctx):
    lang, key, R = ctx["lang"], ctx["key"], ctx["R"]; t = T[lang]
    other = "en" if lang == "no" else "no"
    other_url = R + PATHS.get(key, PATHS["home"])[other]
    links = "".join(mega(ctx, l) if k == "menu" else f'<a href="{href(ctx,k)}"{" aria-current=page" if k==key else ""}>{l}</a>' for k, l in t["nav"])
    links += f'<a href="{href(ctx,"home","#om-oss" if lang=="no" else "#about")}">{t["about"]}</a>'
    links += f'<a href="#kontakt">{t["contact"]}</a>'
    dlinks = f'<a href="{href(ctx,"home")}">{"Forside" if lang=="no" else "Home"}</a>' + "".join(
        f'<a href="{href(ctx,k)}">{l}</a>' for k, l in t["nav"])
    dlinks += f'<a href="{href(ctx,"home","#om-oss" if lang=="no" else "#about")}">{t["about"]}</a>'
    dlinks += f'<a href="{GIFT}" target="_blank" rel="noopener">{t["gift"]}</a>'
    dlinks += f'<a href="#kontakt">{t["contact"]}</a>'
    dlinks += f'<a href="{other_url}" lang="{"en" if other=="en" else "nb"}">{t["other"]}</a>'
    brand = (f'<a class="brand" href="{href(ctx,"home")}" aria-label="La Taqueria – {"forsiden" if lang=="no" else "home"}">'
             f'<img class="skull" src="{R}assets/img/skull-96.webp" width="44" height="44" alt="">'
             f'<img src="{R}assets/img/logo-wordmark.webp" width="240" height="82" alt="La Taqueria"></a>')
    return f'''
<header class="site-header">
 <div class="wrap bar">
  {brand}
  <nav class="main-nav" aria-label="{"Hovedmeny" if lang=="no" else "Main menu"}">{links}</nav>
  <a class="lang" href="{other_url}" lang="{"en" if other=="en" else "nb"}" aria-label="{t["other"]}">{t["other_short"]}</a>
  {ext(BOOK, t["book"], ctx, "btn btn-primary header-cta")}
  <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="drawer" aria-label="{t["open_menu"]}">{I["menu"]}</button>
 </div>
</header>
<div class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="{"Meny" if lang=="no" else "Menu"}">
 <div class="drawer-top">{brand}<button class="menu-toggle drawer-close" style="display:inline-flex" type="button" aria-label="{t["close_menu"]}">{I["close"]}</button></div>
 <nav aria-label="{"Mobilmeny" if lang=="no" else "Mobile menu"}">{dlinks}</nav>
 <div class="btn-row">{ext(BOOK, t["book"], ctx)}<a class="btn btn-ghost" href="{TEL}">{t["call"]}</a></div>
</div>'''

def footer(ctx):
    lang, R = ctx["lang"], ctx["R"]; t = T[lang]
    hrs = "".join(f"<li><span>{d}</span><span>{h}</span></li>" for d, h in t["days"])
    return f'''
<footer class="site-footer" id="kontakt">
 <div class="wrap">
  <div class="footer-grid">
   <div>
    <img class="footer-logo" src="{R}assets/img/logo-badge.webp" width="340" height="230" alt="La Taqueria logo, Taco to the people" loading="lazy">
   </div>
   <div>
    <p><strong class="label">{t["address"]}</strong></p>
    <p><a href="{MAPS_DIR}" target="_blank" rel="noopener">Engen 8<br>5011 Bergen</a></p>
    <p style="margin-top:18px"><strong class="label">{t["phone"]}</strong></p>
    <p><a href="{TEL}">{TEL_SHOW}</a></p>
    <p style="margin-top:18px"><strong class="label">{t["email"]}</strong></p>
    <p><a href="mailto:{MAIL}">{MAIL}</a></p>
   </div>
   <div>
    <p><strong class="label">{t["hours"]}</strong></p>
    <ul class="hours-small">{hrs}</ul>
   </div>
   <div>
    <p><strong class="label">{t["social"]}</strong></p>
    <p><a href="{IG}" target="_blank" rel="noopener">Instagram</a></p>
    <p><a href="{FB}" target="_blank" rel="noopener">Facebook</a></p>
    <p style="margin-top:18px"><a href="{GIFT}" target="_blank" rel="noopener">{t["gift"]}</a></p>
    <p><a href="{WOLT}" target="_blank" rel="noopener">{t["order"]} (Wolt)</a></p>
   </div>
  </div>
  <div class="footer-bottom">
   <span>© {date.today().year} La Taqueria · {t["rights"]}</span>
   <span><a href="{href(ctx, "privacy")}">{"Personvern" if lang=="no" else "Privacy"}</a></span>
   <span>{t["credit"]} <a href="https://etdconsulting.no" target="_blank" rel="noopener">ETD Consulting</a></span>
  </div>
 </div>
</footer>
<script src="{R}assets/site.js" defer></script>
</body>
</html>
'''

def hours_table(ctx):
    return '<table class="hours">' + "".join(f'<tr><th scope="row">{d}</th><td>{h}</td></tr>' for d, h in T[ctx["lang"]]["days"]) + "</table>"

def stars():
    return '<div class="stars" aria-hidden="true">' + I["star"]*4 + I["star_part"] + "</div>"

def visit(ctx):
    no = ctx["lang"] == "no"
    return f'''
<section class="section" aria-labelledby="finn-oss" style="padding-top:0">
 <div class="wrap visit">
  <div class="info-block">
   <span class="eyebrow">Engen 8, 5011 Bergen</span>
   <h2 id="finn-oss">{"Finn oss" if no else "Find us"}</h2>
   <p class="muted">{"Midt i Bergen sentrum, rett ved Den Nationale Scene." if no else "In the centre of Bergen, right by Den Nationale Scene."}</p>
   {hours_table(ctx)}
   <div class="btn-row">{ext(MAPS_DIR, "Veibeskrivelse" if no else "Get directions", ctx, "btn btn-ghost")}<a class="btn btn-ghost" href="{TEL}">{TEL_SHOW}</a></div>
  </div>
  <iframe class="map" title="{"Kart som viser La Taqueria i Engen 8, Bergen" if no else "Map showing La Taqueria at Engen 8, Bergen"}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
   data-kart="https://www.google.com/maps?q=La%20Taqueria%2C%20Engen%208%2C%205011%20Bergen&amp;output=embed"></iframe>
 </div>
</section>'''

def reviews(ctx):
    no = ctx["lang"] == "no"
    return f'''
<section class="section" aria-labelledby="anmeldelser" style="padding-top:0">
 <div class="wrap">
  <div class="rating">
   <div><div class="score">4,3<small>/5</small></div>{stars()}<span class="visually-hidden">{"4,3 av 5 stjerner" if no else "4.3 out of 5 stars"}</span></div>
   <div>
    <span class="eyebrow">Google</span>
    <h2 id="anmeldelser">{"Hva gjestene sier" if no else "What our guests say"}</h2>
    <p class="lead">{"Gjestene våre gir oss 4,3 av 5 på Google, basert på over 750 anmeldelser." if no else "Our guests give us 4.3 out of 5 on Google, based on more than 750 reviews."}</p>
    {ext(MAPS_REVIEWS, "Les anmeldelsene" if no else "Read the reviews", ctx, "btn btn-ghost")}
   </div>
  </div>
 </div>
</section>'''

def cta(ctx, title=None, text=None):
    no = ctx["lang"] == "no"
    title = title or ("Klar for en smakebit av Mexico?" if no else "Ready for a taste of Mexico?")
    text = text or ("Book bord, eller få maten rett hjem med Wolt." if no else "Book a table, or get the food delivered with Wolt.")
    return f'''
<section class="section" style="padding-bottom:0"><div class="wrap"><div class="cta-band">
 <h2>{title}</h2><p>{text}</p>
 <div class="btn-row">{ext(BOOK, T[ctx["lang"]]["book"], ctx)}{ext(WOLT, T[ctx["lang"]]["order"], ctx, "btn btn-ghost")}</div>
</div></div></section>'''

def page_hero(ctx, h1, lead, image, buttons):
    return f'''
<section class="page-hero">
 {img(ctx, image, eager=True)}
 <div class="wrap">
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
  <div class="btn-row">{buttons}</div>
 </div>
</section>'''

# ---------- strukturert data ----------
def restaurant_schema():
    return {
     "@context": "https://schema.org", "@type": "Restaurant", "@id": SITE + "#restaurant",
     "name": "La Taqueria", "legalName": "Mamacita Restaurant og Bar AS", "slogan": "Taco to the people",
     "url": SITE,
     "image": [SITE + "assets/img/tostada.webp", SITE + "assets/img/tacos-kjott.webp", SITE + "assets/img/loaded-nachos.webp"],
     "logo": SITE + "assets/img/logo-badge.webp",
     "telephone": "+4740318407", "email": MAIL,
     "servesCuisine": ["Mexican", "Tacos"], "priceRange": "$$",
     "acceptsReservations": BOOK, "hasMenu": SITE + "meny/", "availableLanguage": ["nb", "en"],
     "address": {"@type": "PostalAddress", "streetAddress": "Engen 8", "postalCode": "5011", "addressLocality": "Bergen", "addressCountry": "NO"},
     "geo": {"@type": "GeoCoordinates", "latitude": 60.39181, "longitude": 5.32081},
     "openingHoursSpecification": [
       {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Sunday"], "opens": "14:00", "closes": "21:30"},
       {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Friday", "Saturday"], "opens": "14:00", "closes": "22:30"}],
     "sameAs": [FB, IG, WOLT],
    }

def faq_schema(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qas]}

def faq_html(qas):
    return '<div class="faq">' + "".join(f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in qas) + "</div>"

# ---------- meny ----------
SECTION_FIX = {"Taco´s": "Tacos", "Burrito´s": "Burritos", "Quesedilla´s": "Quesadillas", "ØL": "Øl",
               "COCKTAILS": "Cocktails", "BEER": "Beer"}
def slug(s):
    s = s.lower().replace("ø", "o").replace("æ", "ae").replace("å", "a")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def load_menu(lang):
    d = json.load(open(os.path.join(ROOT, "_src", f"menu-{lang}.json"), encoding="utf-8"))
    for s in d:
        s["title"] = SECTION_FIX.get(s["title"], s["title"])
    return d

def split_allergens(desc):
    m = re.search(r"(Allergen(?:er|s)?\s*:.*)$", desc, re.S | re.I)
    if not m: return desc.replace("\n", " ").strip(), ""
    a = re.sub(r"\s*:\s*", ": ", m.group(1).replace("\n", " ").strip(), count=1)
    return desc[:m.start()].replace("\n", " ").strip(), a

PACKS = {
 "no": [
  ("12 stk tacos", "1199,-", "En smakfull kombinasjon av våre beste tacos.", ["2 × Al Pastor", "2 × Pollo Loco", "2 × Chorizo", "2 × Cochinita de Pibil", "2 × Carnitas", "2 × Gambas"]),
  ("8 stk quesadillas", "999,-", "En smakfull kombinasjon av våre beste quesadillas.", ["2 × Pollo Loco", "2 × Cochinita de Pibil", "2 × Carnitas", "2 × Al Pastor"]),
  ("5-retters delemeny", "550,- p.p.", "Minimum 2 personer.", ["Nachos de la casa med salsa, guacamole, cheddar-dip og pico de gallo", "To typer taco per person", "Fajitas-plate for to", "Enchiladas for to", "Crema Catalana"]),
 ],
 "en": [
  ("12 tacos", "1199,-", "A tasty combination of our best tacos.", ["2 × Al Pastor", "2 × Pollo Loco", "2 × Chorizo", "2 × Cochinita de Pibil", "2 × Carnitas", "2 × Gambas"]),
  ("8 quesadillas", "999,-", "A tasty combination of our best quesadillas.", ["2 × Pollo Loco", "2 × Cochinita de Pibil", "2 × Carnitas", "2 × Al Pastor"]),
  ("5-course sharing menu", "550,- p.p.", "Minimum 2 people.", ["Nachos de la casa with salsa, guacamole, cheddar dip and pico de gallo", "Two kinds of taco per person", "Fajitas platter for two", "Enchiladas for two", "Crema Catalana"]),
 ],
}
def packs_html(ctx):
    out = ""
    for name, price, text, items in PACKS[ctx["lang"]]:
        out += f'<div class="card"><h3>{name} <span>{price}</span></h3><p>{text}</p><ul>' + "".join(f"<li>{i}</li>" for i in items) + "</ul></div>"
    return f'<div class="pack">{out}</div>'

def menu_schema(lang, menu):
    secs = []
    for s in menu:
        items = []
        for it in s["items"]:
            m = re.fullmatch(r"(\d+),-", it["price"].strip())
            o = {"@type": "MenuItem", "name": it["name"]}
            d, _ = split_allergens(it["desc"])
            if d: o["description"] = d
            if m: o["offers"] = {"@type": "Offer", "price": m.group(1), "priceCurrency": "NOK"}
            items.append(o)
        secs.append({"@type": "MenuSection", "name": s["title"], "hasMenuItem": items})
    return {"@context": "https://schema.org", "@type": "Menu", "name": "La Taqueria – " + ("Meny" if lang == "no" else "Menu"),
            "inLanguage": "nb" if lang == "no" else "en", "url": SITE + PATHS["menu"][lang], "hasMenuSection": secs}

# ---------- sider ----------
def page_home(ctx):
    no = ctx["lang"] == "no"; t = T[ctx["lang"]]; R = ctx["R"]
    ctx["preload"] = "tostada"
    title = "La Taqueria | Meksikansk restaurant i Bergen" if no else "La Taqueria | Mexican restaurant in Bergen"
    desc = ("Autentisk meksikansk restaurant i Engen 8, Bergen. Tacos, burritos, fajitas og taco buffet mandag til torsdag. Book bord, eller bestill levering med Wolt."
            if no else "Authentic Mexican restaurant at Engen 8 in Bergen. Tacos, burritos, fajitas and an all-you-can-eat taco buffet Monday to Thursday. Book a table or order on Wolt.")
    dishes = [("Nachos de la Casa", "155,-"), ("Al Pastor", "281,-"), ("Ceviche", "265,-"), ("Gambas", "287,-"),
              ("Fajitas", "399,-"), ("Nachos Pico de Gallo", "139,-"), ("Churros med Nutella" if no else "Churros with Nutella", "129,-"),
              ("Margarita / Mezcalita", "160,-"), ("Taco buffet", "449,-")]
    mq = "".join(f'<span class="marquee-item">{n} <b>{p}</b></span>' for n, p in dishes)
    why = [
      ("chili", "Autentiske oppskrifter" if no else "Authentic recipes", "Ekte meksikanske smaker, ikke Tex-Mex. Samme krydder og tilberedning som i Mexico." if no else "Real Mexican flavours, not Tex-Mex. The same spices and cooking methods as in Mexico."),
      ("leaf", "Ferskt hver dag" if no else "Fresh every day", "Guacamole og salsa lages for hånd, samme dag som du spiser det." if no else "Guacamole and salsa are made by hand, the same day you eat them."),
      ("heart", "Elsket i Bergen" if no else "Loved in Bergen", "4,3 av 5 på Google, basert på over 750 anmeldelser fra ekte gjester." if no else "4.3 out of 5 on Google, based on more than 750 reviews from real guests."),
      ("bike", "Rask levering" if no else "Fast delivery", "Bestill via Wolt og få maten rett hjem, eller kom innom og hent selv." if no else "Order on Wolt and get the food delivered, or drop by and pick it up."),
    ]
    whyh = "".join(f'<div class="card">{I[i]}<h3>{h}</h3><p>{p}</p></div>' for i, h, p in why)
    sm = [("loaded-nachos", "Nachos de la Casa", "155,-", "Cheddarsaus, guacamole, syltet rødløk og salsa." if no else "Cheddar sauce, guacamole, pickled red onion and salsa."),
          ("tacos-kjott", "Al Pastor", "281,-", "Marinert svinekjøtt, ananas, hvitløk og guacamole." if no else "Marinated pork, pineapple, garlic and guacamole."),
          ("shrimp-tostada", "Ceviche", "265,-", "Argentinske reker, avokado, lime og ají, med nachos." if no else "Argentinian prawns, avocado, lime and ají, with nachos.")]
    smh = "".join(f'<article class="dish">{img(ctx, n, "(max-width:560px) 100vw, (max-width:900px) 50vw, 400px")}<div><h3>{h} <span>{p}</span></h3><p>{d}</p></div></article>' for n, h, p, d in sm)
    offers = [
      (href(ctx, "catering"), "spread-2", "Catering" , "Tacobokser og delemenyer til bedriftsfest, bursdag og bryllup. Hent selv eller få det levert." if no else "Taco boxes and sharing menus for office parties, birthdays and weddings. Pick up or have it delivered.", "Se cateringmenyen" if no else "See catering", False),
      (href(ctx, "menu", "#party-mix"), "delemeny", "5-retters delemeny" if no else "5-course sharing menu", "Nachos, to typer taco, fajitas, enchiladas og Crema Catalana. 550,- per person." if no else "Nachos, two kinds of taco, fajitas, enchiladas and Crema Catalana. 550,- per person.", "Se menyen" if no else "See the menu", False),
      (GIFT, "skaal", "Gavekort" if no else "Gift cards", "En smakebit av Mexico til noen som fortjener det." if no else "A taste of Mexico for someone who deserves it.", "Kjøp gavekort" if no else "Buy a gift card", True),
    ]
    offh = ""
    for u, im, h, p, more, external in offers:
        tgt = f' target="_blank" rel="noopener"' if external else ""
        nt = f'<span class="visually-hidden">{t["newtab"]}</span>' if external else ""
        offh += f'<a class="offer" href="{u}"{tgt}>{img(ctx, im, "(max-width:900px) 100vw, 400px")}<div><h3>{h}</h3><p>{p}</p><span class="more">{more} →{nt}</span></div></a>'
    gal = ["tacos-rodlok", "grillrett", "bord-tacos", "nachos-chili", "delemeny", "nachos-kjott", "tacos-kjott", "clean-tostadas"]
    galh = "".join(img(ctx, g, "(max-width:900px) 50vw, 300px") for g in gal)
    about_id = "om-oss" if no else "about"
    body = f'''
<main id="main">
<section class="hero">
 <div class="hero-media" data-video="{R}assets/img/hero.mp4">{img(ctx, "tostada", eager=True, alt="")}</div>
 <div class="wrap hero-grid">
  <div>
   <h1>{"Meksikansk restaurant i Bergen" if no else "Mexican restaurant in Bergen"}</h1>
   <p class="tagline">{"Ekte tacos, burritos og cocktails i Engen 8. Book bord, eller få maten rett hjem." if no else "Real tacos, burritos and cocktails at Engen 8. Book a table, or get the food delivered."}</p>
   <div class="btn-row">{ext(BOOK, t["book"], ctx)}<a class="btn btn-ghost" href="{href(ctx,"menu")}">{t["seemenu"]}{I["arrow"]}</a></div>
  </div>
  <div class="hero-cards">
   <a class="hcard" href="{href(ctx,"buffet")}">{img(ctx, "bord-tacos", "(max-width:900px) 45vw, 220px", alt="")}<strong>Taco buffet</strong><span>{"Man–tor, 449,-" if no else "Mon–Thu, 449,-"}</span></a>
   <a class="hcard" href="{href(ctx,"catering")}">{img(ctx, "spread-1", "(max-width:900px) 45vw, 220px", alt="")}<strong>Catering</strong><span>{"Til ditt selskap" if no else "For your event"}</span></a>
   <a class="hcard wide" href="{WOLT}" target="_blank" rel="noopener">{img(ctx, "spread-avocado", "(max-width:900px) 70vw, 440px", alt="")}<strong>{t["order"]}</strong><span>{"Rett hjem med Wolt" if no else "Delivered by Wolt"}<span class="visually-hidden">{t["newtab"]}</span></span></a>
  </div>
 </div>
</section>


<section class="section" id="{about_id}" aria-labelledby="om-h">
 <div class="wrap split">
  <div>
   <span class="eyebrow">{t["about"]}</span>
   <h2 id="om-h">{"Ekte meksikansk mat i Bergen" if no else "Real Mexican food in Bergen"}</h2>
   <p class="lead">{"Velkommen til La Taqueria, en ekte meksikansk restaurant i Bergen. Vi serverer meksikanske retter laget fra bunnen og gir deg en smakebit av Mexico midt i byen." if no else "Welcome to La Taqueria, a genuine Mexican restaurant in Bergen. We cook Mexican dishes from scratch and bring a taste of Mexico to the middle of the city."}</p>
   <p>{"Kokkene våre bruker ferske, nøye utvalgte råvarer i alt fra tacos og burritos til fajitas. I baren blander vi margaritas, mezcalitas og mojitos." if no else "Our chefs use fresh, carefully chosen ingredients in everything from tacos and burritos to fajitas. At the bar we mix margaritas, mezcalitas and mojitos."}</p>
   <p class="badge-line">{I["award"]}{"Kåret til Bergens beste taco-restaurant" if no else "Named the best taco restaurant in Bergen"}</p>
   <div class="btn-row">{ext(BOOK, t["book"], ctx)}<a class="btn btn-ghost" href="{TEL}">{t["call"]}: {TEL_SHOW}</a></div>
  </div>
  <div class="photo-pair">{img(ctx, "nachos-salsa", "(max-width:860px) 50vw, 300px")}{img(ctx, "bartender-bar", "(max-width:860px) 50vw, 300px")}</div>
 </div>
</section>

<section class="section" aria-labelledby="hvorfor" style="padding-top:0">
 <div class="wrap">
  <div class="section-head"><h2 id="hvorfor">{"Hvorfor La Taqueria" if no else "Why La Taqueria"}</h2></div>
  <div class="cards">{whyh}</div>
 </div>
</section>

<div class="marquee" aria-label="{"Utvalg fra menyen" if no else "From the menu"}">
 <div class="marquee-track"><div style="display:flex;gap:44px">{mq}</div><div style="display:flex;gap:44px" aria-hidden="true">{mq}</div></div>
</div>

<section class="section" aria-labelledby="meny-h">
 <div class="wrap">
  <div class="section-head"><div><span class="eyebrow">{"Smakebit" if no else "A taste"}</span><h2 id="meny-h">{"Vår meny" if no else "Our menu"}</h2></div>
   <a class="btn btn-ghost" href="{href(ctx,"menu")}">{"Se hele menyen" if no else "See the full menu"}{I["arrow"]}</a></div>
  <div class="dishes">{smh}</div>
 </div>
</section>

<section class="buffet-hero" aria-labelledby="buffet-h">
 <div class="wrap buffet-grid">
  <div>
   <h2 id="buffet-h" class="buffet-title"><span class="big">{"Taco-buffé" if no else "Taco buffet"}</span><span class="row"><small>{"fra" if no else "from"}</small> <span class="big">{"mandag" if no else "Monday"}</span></span><span class="row"><small>{"til" if no else "to"}</small> <span class="big">{"torsdag" if no else "Thursday"}</span></span></h2>
   <p class="lead">{"Spis så mye du vil i hele to timer, for kun 449,- per person. Kjøtt- og vegetartacos, ferske salsas, guacamole og nachos. Perfekt for venner og familie." if no else "Eat as much as you like for two full hours, for just 449,- per person. Meat and veggie tacos, fresh salsas, guacamole and nachos. Perfect for friends and family."}</p>
   <div class="btn-row">{ext(BOOK, "Book bord til taco buffet" if no else "Book a table for the taco buffet", ctx)}<a class="btn btn-ghost" href="{href(ctx,"buffet")}">Taco buffet{I["arrow"]}</a></div>
  </div>
  <svg class="cactus" viewBox="0 0 200 320" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
   <circle cx="150" cy="44" r="18"/><path d="M150 14v-8M150 82v-8M120 44h-8M188 44h-8M129 23l-6-6M177 71l-6-6M129 65l-6 6M177 17l-6 6"/>
   <path d="M88 300V120a16 16 0 0 1 32 0v180M88 210H66a14 14 0 0 1-14-14v-46a10 10 0 0 1 20 0v40h16M120 180h18v-50a10 10 0 0 1 20 0v56a14 14 0 0 1-14 14h-24"/>
   <path d="M98 130v160M110 130v160" stroke-dasharray="2 9"/>
   <path d="M20 300h170M40 300c4-16 10-24 18-30M58 300c-2-12 0-22 6-30M150 300c3-14 9-22 17-27M168 300c-1-10 1-18 6-24"/>
  </svg>
 </div>
</section>

<section class="section" aria-labelledby="mer-h">
 <div class="wrap">
  <div class="section-head"><div><span class="eyebrow">{"Mer enn tacos" if no else "More than tacos"}</span><h2 id="mer-h">{"Til selskap og gaver" if no else "For events and gifts"}</h2></div></div>
  <div class="offers">{offh}</div>
 </div>
</section>

<section class="section" aria-labelledby="galleri-h" style="padding-top:0">
 <div class="wrap">
  <div class="section-head"><h2 id="galleri-h">{"Fra kjøkkenet" if no else "From the kitchen"}</h2></div>
  <div class="gallery">{galh}</div>
 </div>
</section>
{reviews(ctx)}
{visit(ctx)}
{cta(ctx)}
</main>
<aside class="promo" id="promo" hidden aria-label="{"Ukens tilbud" if no else "This week's offer"}">
 <button class="promo-close" type="button" aria-label="{"Lukk" if no else "Close"}">×</button>
 <a class="promo-in" href="{href(ctx,"buffet")}">{img(ctx, "bord-tacos", "96px", alt="")}<div>
  <strong>Taco buffet 449,-</strong>
  <p>{"Spis så mye du vil i 2 timer, mandag til torsdag." if no else "All you can eat for 2 hours, Monday to Thursday."}</p>
  <span class="link">{"Les mer" if no else "Read more"} →</span>
 </div></a>
</aside>'''
    return title, desc, [restaurant_schema()], body

def page_menu(ctx):
    lang = ctx["lang"]; no = lang == "no"; t = T[lang]
    menu = load_menu(lang)
    title = "Meny | Tacos, burritos og fajitas | La Taqueria" if no else "Menu | Tacos, burritos and fajitas | La Taqueria"
    desc = ("Se hele menyen til La Taqueria i Bergen: tacos, burritos, quesadillas, fajitas, desserter, cocktails og meksikansk øl, med priser og allergener."
            if no else "The full menu at La Taqueria in Bergen: tacos, burritos, quesadillas, fajitas, desserts, cocktails and Mexican beer, with prices and allergens.")
    nav = "".join(f'<li><a href="#{slug(s["title"])}">{E(s["title"])}</a></li>' for s in menu)
    out, group = "", None
    for s in menu:
        if s["group"] != group:
            if group is not None: out += "</div>"
            group = s["group"]; out += f'<div class="menu-group"><h2>{E(group)}</h2>'
        sid = slug(s["title"])
        h3 = "" if s["title"] == s["group"] else f'<h3>{E(s["title"])}</h3>'
        if s["title"] == "Taco Buffet":
            out += (f'<section class="menu-section" id="{sid}"><h3><a href="{href(ctx,"buffet")}" style="color:inherit">Taco Buffet</a></h3>'
                    f'<p>{"Spis så mye du vil i 2 timer, mandag til torsdag. Kjøtt- og vegetartacos, ferske salsas, guacamole og nachos." if no else "All you can eat for 2 hours, Monday to Thursday. Meat and veggie tacos, fresh salsas, guacamole and nachos."}</p>'
                    f'<ul class="menu-list"><li class="menu-item"><div class="row"><h4>Taco buffet</h4><span class="price">449,- {"per person" if no else "per person"}</span></div>'
                    f'<p><a href="{href(ctx,"buffet")}">{"Les mer om taco buffet" if no else "More about the taco buffet"} →</a></p></li></ul></section>')
            continue
        if s["title"] == "Party Mix":
            out += f'<section class="menu-section" id="{sid}"><h3>Party Mix</h3><p>{"Til deling, eller som catering." if no else "For sharing, or as catering."} <a href="{href(ctx,"catering")}">{"Les om catering" if no else "About catering"} →</a></p>{packs_html(ctx)}</section>'
            continue
        lis = ""
        for it in s["items"]:
            d, a = split_allergens(it["desc"])
            hl = "h4" if h3 else "h3"
            lis += (f'<li class="menu-item"><div class="row"><{hl}>{E(it["name"])}</{hl}><span class="price">{E(it["price"])}</span></div>'
                    + (f"<p>{E(d)}</p>" if d else "") + (f'<p class="allergens">{E(a)}</p>' if a else "") + "</li>")
        out += f'<section class="menu-section" id="{sid}">{h3}<ul class="menu-list">{lis}</ul></section>'
    out += "</div>"
    body = f'''
<main id="main">
{page_hero(ctx, "Vår meny" if no else "Our menu",
   "Tacos, burritos, quesadillas og husets spesialretter, laget fra bunnen hver dag. Allergener står under hver rett, spør oss gjerne." if no else "Tacos, burritos, quesadillas and house specials, made from scratch every day. Allergens are listed under each dish, just ask us.",
   "tacos-kjott", ext(BOOK, t["book"], ctx) + ext(WOLT, t["order"], ctx, "btn btn-ghost"))}
<nav class="menu-nav" aria-label="{"Menykategorier" if no else "Menu categories"}"><ul class="wrap">{nav}</ul></nav>
<div class="wrap">{out}</div>
{cta(ctx)}
</main>'''
    return title, desc, [menu_schema(lang, menu)], body

def page_buffet(ctx):
    lang = ctx["lang"]; no = lang == "no"; t = T[lang]
    title = "Taco buffet i Bergen | Spis så mye du vil | La Taqueria" if no else "Taco buffet in Bergen | All you can eat | La Taqueria"
    desc = ("Taco buffet hos La Taqueria i Bergen: spis så mye du vil i 2 timer for 449 kroner per person, mandag til torsdag. Book bord i dag."
            if no else "Taco buffet at La Taqueria in Bergen: all you can eat for 2 hours for NOK 449 per person, Monday to Thursday. Book a table today.")
    qas = ([("Hva koster taco buffet hos La Taqueria?", "Taco buffet koster 449 kroner per person og varer i 2 timer."),
            ("Når kan jeg spise taco buffet?", "Taco buffet serveres mandag til torsdag, i hele åpningstiden fra 14:00 til 21:30."),
            ("Hva er inkludert i buffeten?", "Kjøtt- og vegetartacos, ferske salsas, guacamole og nachos. Du spiser så mye du vil i 2 timer."),
            ("Finnes det vegetaralternativer?", "Ja. Buffeten har vegetartacos, og guacamole, salsas og nachos er også vegetar."),
            ("Hvordan booker jeg bord til taco buffet?", f'Book bord på nett via <a href="{BOOK}">Gastroplanner</a>, eller ring oss på {TEL_SHOW}. Er dere en større gruppe, ring oss gjerne først.')]
           if no else
           [("How much is the taco buffet at La Taqueria?", "The taco buffet costs NOK 449 per person and lasts 2 hours."),
            ("When is the taco buffet served?", "The taco buffet is served Monday to Thursday, during opening hours from 14:00 to 21:30."),
            ("What is included?", "Meat and veggie tacos, fresh salsas, guacamole and nachos. Eat as much as you like for 2 hours."),
            ("Are there vegetarian options?", "Yes. The buffet has veggie tacos, and the guacamole, salsas and nachos are vegetarian too."),
            ("How do I book a table for the taco buffet?", f'Book online via <a href="{BOOK}">Gastroplanner</a>, or call us on {TEL_SHOW}. For larger groups, please call us first.')])
    body = f'''
<main id="main">
{page_hero(ctx, "Taco buffet i Bergen" if no else "Taco buffet in Bergen",
   "449,- per person. Spis så mye du vil i 2 timer, mandag til torsdag hos La Taqueria i Engen 8." if no else "449,- per person. All you can eat for 2 hours, Monday to Thursday at La Taqueria, Engen 8.",
   "bord-tacos", ext(BOOK, t["book"], ctx) + f'<a class="btn btn-ghost" href="#inkludert">{"Se hva som er inkludert" if no else "What is included"}{I["arrow"]}</a>')}
<section class="section" id="inkludert"><div class="wrap split">
 <div class="prose">
  <h2 style="margin-top:0">{"Spis så mye du vil i 2 timer" if no else "All you can eat for 2 hours"}</h2>
  <p class="lead">{"Taco buffeten er den enkleste måten å smake seg gjennom menyen på. Du forsyner deg så mange ganger du vil i to timer." if no else "The taco buffet is the easiest way to taste your way through the menu. Help yourself as many times as you like for two hours."}</p>
  <ul>
   <li>{"Saftige kjøtt-tacos og vegetar-tacos" if no else "Juicy meat tacos and veggie tacos"}</li>
   <li>{"Ferske salsas og guacamole, laget for hånd samme dag" if no else "Fresh salsas and guacamole, made by hand the same day"}</li>
   <li>{"Smakfulle nachos" if no else "Flavourful nachos"}</li>
  </ul>
 </div>
 <div class="photo-pair">{img(ctx, "spread-avocado", "(max-width:860px) 50vw, 300px")}{img(ctx, "loaded-nachos", "(max-width:860px) 50vw, 300px")}</div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap">
 <div class="cards">
  <div class="card">{I["chili"]}<h3>449,-</h3><p>{"Per person, i 2 timer." if no else "Per person, for 2 hours."}</p></div>
  <div class="card">{I["heart"]}<h3>{"Man – tor" if no else "Mon – Thu"}</h3><p>{"Hele åpningstiden, 14:00 – 21:30." if no else "All opening hours, 14:00 – 21:30."}</p></div>
  <div class="card">{I["leaf"]}<h3>{"Vegetar" if no else "Veggie"}</h3><p>{"Vegetartacos står alltid på buffeten." if no else "Veggie tacos are always on the buffet."}</p></div>
  <div class="card">{I["award"]}<h3>{"Grupper" if no else "Groups"}</h3><p>{"Ta med venner eller jobben. Ring oss for større grupper." if no else "Bring friends or colleagues. Call us for larger groups."}</p></div>
 </div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap prose">
 <h2 style="margin-top:0">{"Taco buffet for grupper og bedrifter" if no else "Taco buffet for groups and companies"}</h2>
 <p>{"Taco buffet passer godt for bursdager, venneturer og teamkvelder. Book bord på nett, eller ring oss på " if no else "The taco buffet works well for birthdays, nights out and team dinners. Book online, or call us on "}<a href="{TEL}">{TEL_SHOW}</a>{" hvis dere er mange, så finner vi plass." if no else " if you are a big group and we will find room."}</p>
 <h2>{"Allergener, vegetar og glutenfritt" if no else "Allergens, vegetarian and gluten-free"}</h2>
 <p>{"Si fra om allergier når du kommer, så hjelper vi deg. Allergenene for hver rett står i " if no else "Let us know about allergies when you arrive and we will help you. The allergens for each dish are listed on "}<a href="{href(ctx,"menu")}">{"menyen" if no else "the menu"}</a>.</p>
 <h2>{"Vanlige spørsmål" if no else "Frequently asked questions"}</h2>
 {faq_html(qas)}
</div></section>
{reviews(ctx)}
{visit(ctx)}
{cta(ctx, "Book bord til taco buffet" if no else "Book a table for the taco buffet")}
</main>'''
    return title, desc, [faq_schema(qas)], body

def page_catering(ctx):
    lang = ctx["lang"]; no = lang == "no"; t = T[lang]
    title = "Catering i Bergen | Tacobokser og delemenyer | La Taqueria" if no else "Catering in Bergen | Taco boxes | La Taqueria"
    desc = ("Meksikansk catering fra La Taqueria i Bergen: tacobokser, quesadillas og delemenyer til bedriftsfest, bursdag og bryllup. Hent selv eller få det levert."
            if no else "Mexican catering from La Taqueria in Bergen: taco boxes, quesadillas and sharing menus for office parties, birthdays and weddings. Pick up or delivery.")
    schema = {"@context": "https://schema.org", "@type": "Service", "name": "Catering fra La Taqueria" if no else "Catering from La Taqueria",
              "serviceType": "Catering", "description": desc, "provider": {"@id": SITE + "#restaurant"},
              "areaServed": {"@type": "City", "name": "Bergen"}, "url": SITE + PATHS["catering"][lang]}
    qas = ([("Hvordan bestiller jeg catering?", f'Ring oss på <a href="{TEL}">{TEL_SHOW}</a> eller send e-post til <a href="mailto:{MAIL}">{MAIL}</a>. Fortell hvor mange dere er og hvilken dato, så setter vi sammen bestillingen.'),
            ("Kan vi få en meny tilpasset vårt arrangement?", "Ja. Til større bestillinger eller egne ønsker setter vi sammen en meny tilpasset arrangementet deres."),
            ("Kan jeg hente selv?", "Ja, du kan hente bestillingen hos oss i Engen 8, eller få den levert.")]
           if no else
           [("How do I order catering?", f'Call us on <a href="{TEL}">{TEL_SHOW}</a> or email <a href="mailto:{MAIL}">{MAIL}</a>. Tell us how many guests and the date, and we will put the order together.'),
            ("Can we get a menu tailored to our event?", "Yes. For larger orders or special requests we put together a menu tailored to your event."),
            ("Can I pick it up myself?", "Yes, you can collect the order from us at Engen 8, or have it delivered.")])
    body = f'''
<main id="main">
{page_hero(ctx, "Catering fra La Taqueria" if no else "Catering from La Taqueria",
   "Bedriftsfest, bursdag eller bryllup? Vi pakker tacobokser og delemenyer som du kan hente selv eller få levert." if no else "Office party, birthday or wedding? We pack taco boxes and sharing menus you can pick up or have delivered.",
   "spread-2", f'<a class="btn btn-primary" href="{TEL}">{t["call"]}: {TEL_SHOW}</a><a class="btn btn-ghost" href="mailto:{MAIL}">{"Send e-post" if no else "Send an email"}</a>')}
<section class="section"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{"Cateringmeny" if no else "Catering menu"}</span><h2>{"Tacobokser og delemenyer" if no else "Taco boxes and sharing menus"}</h2></div></div>
 {packs_html(ctx)}
 <p class="muted" style="margin-top:20px">{"Større bestilling eller egne ønsker? Ta kontakt, så setter vi sammen en meny som passer arrangementet ditt." if no else "Larger order or special requests? Get in touch and we will put together a menu for your event."}</p>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap split">
 <div class="prose">
  <h2 style="margin-top:0">{"Delemenyer til selskap" if no else "Sharing menus for events"}</h2>
  <p>{"Meksikansk mat er laget for å deles. Til bedriftsfest, bursdag eller bryllup kan du kombinere tacobokser, quesadillas og delemenyen, så har alle noe å forsyne seg av." if no else "Mexican food is made for sharing. For office parties, birthdays or weddings you can combine taco boxes, quesadillas and the sharing menu so everyone has something to dig into."}</p>
  <h2>{"Henting og levering i Bergen" if no else "Pick-up and delivery in Bergen"}</h2>
  <p>{"Hent bestillingen hos oss i Engen 8 midt i sentrum, eller få den levert rett på døra." if no else "Collect your order from us at Engen 8 in the city centre, or have it delivered to your door."}</p>
  <h2>{"Allergener og tilpasninger" if no else "Allergens and adjustments"}</h2>
  <p>{"Vi har vegetaralternativer, og enchiladas kan lages glutenfrie med 100 % maistortilla. Si fra om allergier når du bestiller. Allergenene står under hver rett i " if no else "We have vegetarian options, and enchiladas can be made gluten-free with 100% corn tortillas. Let us know about allergies when you order. Allergens are listed under each dish on "}<a href="{href(ctx,"menu")}">{"menyen" if no else "the menu"}</a>.</p>
 </div>
 <div class="photo-pair">{img(ctx, "spread-3", "(max-width:860px) 50vw, 300px")}{img(ctx, "clean-tostadas", "(max-width:860px) 50vw, 300px")}</div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap prose">
 <h2 style="margin-top:0">{"Slik bestiller du" if no else "How to order"}</h2>
 <ul>
  <li>{"Ring " if no else "Call "}<a href="{TEL}">{TEL_SHOW}</a>{" eller send e-post til " if no else " or email "}<a href="mailto:{MAIL}">{MAIL}</a>.</li>
  <li>{"Fortell oss dato, antall personer og hva dere ønsker fra cateringmenyen." if no else "Tell us the date, the number of guests and what you would like from the catering menu."}</li>
  <li>{"Avtal om dere henter selv eller vil ha det levert." if no else "Agree whether you pick it up or want it delivered."}</li>
 </ul>
 <h2>{"Vanlige spørsmål" if no else "Frequently asked questions"}</h2>
 {faq_html(qas)}
</div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="gallery">{"".join(img(ctx, g, "(max-width:900px) 50vw, 300px") for g in ["spread-1","loaded-nachos","shrimp-tostada","nachos-salsa","spread-avocado","tacos-rodlok","cocktail","churros"])}</div></div></section>
{visit(ctx)}
{cta(ctx, "Planlegger du et arrangement?" if no else "Planning an event?", "Ring oss eller send en e-post, så setter vi sammen maten." if no else "Call or email us and we will put the food together.")}
</main>'''
    return title, desc, [schema, faq_schema(qas)], body

def page_privacy(ctx):
    # Teksten ligger i website-mirrors/_samtykke/tekst.py og er felles for alle restaurantene
    sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "_samtykke"))
    import bygg
    no = ctx["lang"] == "no"
    title = "Personvern og informasjonskapsler" if no else "Privacy and cookies"
    desc = "Slik bruker La Taqueria personopplysninger og informasjonskapsler." if no else "How La Taqueria uses personal data and cookies."
    body = f'''
{bygg.PV_CSS.replace("__R__", "999px")}
<main id="main">
<div class="pv-topp"><div class="wrap"><h1>{title}</h1></div></div>
<div class="pv"><div class="wrap"><div class="pv-t">{bygg.artikkel(bygg.for_sprak(bygg.klar("lataqueria"), not no), not no)}
</div></div></div>
</main>'''
    return title + " | La Taqueria", desc, [], body

def page_404(ctx):
    no = True; t = T["no"]
    body = f'''
<main id="main">
<section class="page-hero">{img(ctx, "nachos-chili", eager=True, alt="")}<div class="wrap">
 <h1>Denne siden finnes ikke</h1>
 <p class="lead">Kanskje du lette etter en av disse?</p>
 <div class="btn-row"><a class="btn btn-primary" href="/meny/">Se menyen</a>{ext(BOOK, "Book bord", ctx, "btn btn-ghost")}<a class="btn btn-ghost" href="/catering/">Catering</a><a class="btn btn-ghost" href="/">Til forsiden</a></div>
</div></section>
</main>'''
    return "Siden finnes ikke | La Taqueria", "Siden du lette etter finnes ikke.", [], body

# ---------- skriv ----------
def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8", newline="\n").write(text)
    print("skrev", path)

def build():
    pages = {"home": page_home, "menu": page_menu, "buffet": page_buffet, "catering": page_catering, "privacy": page_privacy}
    for key, fn in pages.items():
        for lang in ("no", "en"):
            p = PATHS[key][lang]
            ctx = {"lang": lang, "key": key, "R": "../" * p.count("/")}
            title, desc, schema, body = fn(ctx)
            write(p + "index.html", head(ctx, title, desc, schema) + header(ctx) + body + footer(ctx))
    # 404 bruker rot-absolutte stier, fordi den vises på vilkårlige adresser
    ctx = {"lang": "no", "key": "404", "R": "/"}
    title, desc, schema, body = page_404(ctx)
    write("404.html", head(ctx, title, desc) + header(ctx) + body + footer(ctx))
    urls = "".join(f"  <url><loc>{SITE + PATHS[k][l]}</loc><lastmod>{TODAY}</lastmod></url>\n" for k in pages for l in ("no", "en"))
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')

if __name__ == "__main__":
    build()
