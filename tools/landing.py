#!/usr/bin/env python3
"""
Seren Med Lounge - landing / guide page builder.

Page content lives in tools/pages/*.py (one module per page, each exposing PAGE).
Run:  python3 tools/landing.py     (then python3 tools/sitegen.py is called
automatically so the shared nav/footer stay in sync)

Block types usable inside a section's "blocks" list:
  ("p", html)                       paragraph
  ("lead", html)                    highlighted intro paragraph
  ("h3", text)                      sub-heading
  ("list", [html, ...])             tick list (symptoms etc.)
  ("deflist", [(term, html), ...])  term + explanation list
  ("cards", [(title, html, href_or_None, icon_or_None), ...])
  ("table", [col1, col2], [[a, b], ...], note_or_None)
  ("alert", title, html_or_list)    urgent-care box with call button
  ("callout", text)                 large centred statement
  ("steps", [(title, text), ...])   numbered approach steps
  ("doctor", key)                   doctor card (anil / prashanth / sankari / shivakumar)
  ("faq", [(q, a), ...])            accordion (also added to FAQPage schema)
  ("cta", title, text)              inline booking strip
"""
import html as H
import importlib.util
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from icons import icon  # noqa: E402
from sitegen import (render_nav, render_mobile, render_footer, WA, PHONE_TEL,  # noqa: E402
                     PHONE_TXT, ADDRESS, EMAIL)

SITE = "https://serenmedlounge.in"

DOCTORS = {
    "anil": ("dr-anil-mehta.webp", "Dr. Anil S Mehta", "MBBS, MS (Mumbai), FRCS (Edinburgh, UK) · KMC Reg. No. 36167",
             "Founder and Chairman of Seren Med Lounge, with more than 35 years of surgical experience in laparoscopic, "
             "single-incision and advanced laparoscopic, gastrointestinal, bariatric and metabolic surgery. He is also a "
             "visiting consultant surgeon at corporate hospitals in Bengaluru."),
    "prashanth": ("dr-prashanth-jv.webp", "Dr. Prashanth J V", "FMAS, FISCP · KMC Reg. No. 41048",
                  "A specialist in laser surgery for varicose veins, and a laparoscopic and colorectal surgeon with "
                  "fellowships in Minimal Access Surgery and proctology."),
    "sankari": ("dr-sankari.webp", "Dr. Sankari M", "DNB (Obstetrics &amp; Gynaecology), ICOG · KMC Reg. No. TMN 2012 0001099 KTK",
                "Our gynaecologist, specialising in laparoscopic gynaecology and infertility care."),
    "shivakumar": ("dr-shivakumar.webp", "Dr. Shivakumar S", "DNB, FNB (Minimal Access Surgery) · KMC Reg. No. 80847",
                   "A general and laparoscopic surgeon focused on minimally invasive techniques and recovery."),
}


# Doctors with their own website: photo and name link there (backlink, no visible URL).
DOCTOR_SITES = {"prashanth": "https://drprashanthjv.com"}


def esc_attr(s):
    return H.escape(H.unescape(s), quote=True)


def plain(s):
    import re
    return H.unescape(re.sub(r"<[^>]+>", "", s))


def render_block(b, p):
    t = b[0]
    if t == "p":
        return f"        <p>{b[1]}</p>"
    if t == "lead":
        return f'        <div class="lp-lead">{b[1]}</div>'
    if t == "h3":
        return f"        <h3>{b[1]}</h3>"
    if t == "list":
        return '        <ul class="lp-symptoms">' + "".join(f"<li>{x}</li>" for x in b[1]) + "</ul>"
    if t == "deflist":
        return ('        <ul class="svc-def-list">' +
                "".join(f"<li><span><strong>{k}</strong> {v}</span></li>" for k, v in b[1]) + "</ul>")
    if t == "cards":
        out = ['        <div class="lp-cards">']
        for title, text, href, card_icon in b[1]:
            tag = "a" if href else "div"
            hattr = f' href="{href}"' if href else ""
            ic = f'<img class="lp-card-icon" src="{p}images/tx-icons/{card_icon}" alt="" loading="lazy">' if card_icon else ""
            link = '<span class="lp-card-link">Read more &#8594;</span>' if href else ""
            out.append(f'          <{tag} class="lp-card"{hattr}>{ic}<h3>{title}</h3><p>{text}</p>{link}</{tag}>')
        out.append("        </div>")
        return "\n".join(out)
    if t == "table":
        cols, rows, note = b[1], b[2], b[3] if len(b) > 3 else None
        head = "".join(f'<th scope="col">{c}</th>' for c in cols)
        body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
        n = f'\n        <p class="lp-note">{note}</p>' if note else ""
        return (f'        <div class="lp-table-wrap" tabindex="0" role="region" aria-label="Comparison table"><table class="lp-table"><thead><tr>{head}</tr></thead>'
                f'<tbody>{body}</tbody></table></div>{n}')
    if t == "alert":
        content = b[2]
        if isinstance(content, list):
            content = "<ul>" + "".join(f"<li>{x}</li>" for x in content) + "</ul>"
        else:
            content = f"<p>{content}</p>"
        return (f'        <div class="lp-alert" role="note"><div class="lp-alert-icon" aria-hidden="true">!</div><div>'
                f'<h3>{b[1]}</h3>{content}<div class="lp-alert-actions">'
                f'<a href="tel:{PHONE_TEL}" class="btn btn-navy btn-sm">{icon("phone")}Call {PHONE_TXT}</a></div>'
                f'<p class="lp-note" style="font-style:normal;margin-top:10px;">In a life-threatening emergency, go to the nearest hospital emergency department.</p>'
                f'</div></div>')
    if t == "callout":
        return f'        <p class="lp-callout">{b[1]}</p>'
    if t == "steps":
        return ('        <ol class="lp-steps">' +
                "".join(f"<li><strong>{a}</strong><span>{c}</span></li>" for a, c in b[1]) + "</ol>")
    if t == "doctor":
        img, name, creds, bio = DOCTORS[b[1]]
        site = DOCTOR_SITES.get(b[1])
        if site:
            pic = (f'<a href="{site}" target="_blank" rel="noopener" class="lp-doctor-link" aria-label="{name} (opens his website)">'
                   f'<span class="lp-doctor-photo lp-doctor-{b[1]}"><img src="{p}images/{img}" alt="{name}" loading="lazy"></span></a>')
            nm = f'<a href="{site}" target="_blank" rel="noopener" class="lp-doctor-link">{name}</a>'
        else:
            pic, nm = f'<span class="lp-doctor-photo lp-doctor-{b[1]}"><img src="{p}images/{img}" alt="{name}" loading="lazy"></span>', name
        return (f'        <div class="lp-doctor">{pic}'
                f'<div><h3>{nm}</h3><div class="lp-doctor-creds">{creds}</div><p>{bio}</p>'
                f'<a href="/about#our-team" class="btn btn-ghost btn-sm">Meet the team &#8594;</a></div></div>')
    if t == "faq":
        items = []
        for q, a in b[1]:
            items.append(f'''          <div class="faq2-item" role="listitem">
            <button class="faq2-question" aria-expanded="false"><span>{q}</span><span class="faq2-icon" aria-hidden="true">+</span></button>
            <div class="faq2-answer-wrap"><div class="faq2-answer"><p>{a}</p></div></div>
          </div>''')
        return '        <div class="lp-faq"><div class="faq2-list" role="list">\n' + "\n".join(items) + "\n        </div></div>"
    if t == "cta":
        return (f'      <div class="svc-inline-cta"><div class="svc-inline-cta-text"><h3>{b[1]}</h3><p>{b[2]}</p></div>'
                f'<a href="/contact" class="btn btn-primary">Book Consultation</a></div>')
    raise ValueError(f"unknown block {t}")


def book_box(page):
    title = page.get("book_title", "Book an Appointment")
    text = page.get("book_text", "You don't need to know exactly what is wrong before you come in. Start with a conversation, "
                                 "and let your symptoms guide the next step. Call, WhatsApp or book online, and our team will "
                                 "confirm a time with you. Video consultation can be arranged after booking where suitable.")
    return f'''      <section class="svc-section reveal" id="book">
        <div class="book-box">
          <span class="section-label">Take the first step</span>
          <h2>{title}</h2>
          <p>{text}</p>
          <div class="book-box-actions">
            <a href="/contact" class="btn btn-primary">Book a Consultation</a>
            <a href="tel:{PHONE_TEL}" class="btn btn-outline">{icon("phone")}Call {PHONE_TXT}</a>
            <a href="{WA}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp">{icon("chat")}WhatsApp Us</a>
          </div>
        </div>
      </section>'''


def build(page):
    slug = page["slug"]                    # e.g. "hernia-treatment-types-surgery" or "services/x"
    p = "../" if slug.startswith("services/") else ""
    url = f"{SITE}/{slug}"
    faqs = [qa for s in page["sections"] for b in s["blocks"] if b[0] == "faq" for qa in b[1]]

    crumbs = [("Home", "/")] if page.get("top_level") else [("Home", "/"), ("Services", "/services")]
    if page.get("crumb_parent"):
        crumbs.append(page["crumb_parent"])
    crumbs.append((page["crumb"], None))
    crumb_html = '\n      <span class="breadcrumb-sep" aria-hidden="true">&#8250;</span>\n'.join(
        f'      <a href="{h}">{t}</a>' if h else f"      <span>{t}</span>" for t, h in crumbs)

    schema = [
        {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": plain(page["h1"]),
         "description": plain(page["description"]), "url": url, "inLanguage": "en-IN",
         "lastReviewed": "2026-10-16",
         "about": [{"@type": "MedicalCondition", "name": c} for c in page.get("conditions", [])] or None,
         "publisher": {"@type": "MedicalClinic", "name": "Seren Med Lounge", "url": SITE, "telephone": PHONE_TEL,
                       "address": {"@type": "PostalAddress", "streetAddress": "Ground Floor, No.73, Railway Parallel Rd, 4th Block, Kumara Park West",
                                   "addressLocality": "Bengaluru", "addressRegion": "Karnataka", "postalCode": "560020", "addressCountry": "IN"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": plain(t), "item": (SITE + h) if h else url}
            for i, (t, h) in enumerate(crumbs)]},
    ]
    if schema[0]["about"] is None:
        del schema[0]["about"]
    if faqs:
        schema.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faqs]})
    schema_html = "\n".join(f'  <script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)

    chips = "".join(f'<span class="lp-hero-chip">{c}</span>' for c in page.get("chips", []))
    toc = "\n".join(f'        <a href="#{s["id"]}">{s.get("toc", s["title"])}</a>' for s in page["sections"])
    sections = []
    for s in page["sections"]:
        body = "\n".join(render_block(b, p) for b in s["blocks"])
        if s.get("plain"):
            sections.append(f'      <section class="svc-section reveal" id="{s["id"]}">\n{body}\n      </section>')
            continue
        label = f'<span class="section-label">{s["label"]}</span>' if s.get("label") else ""
        sections.append(f'''      <section class="svc-section reveal" id="{s["id"]}">
        <div class="svc-section-head">
          {label}<h2>{s["title"]}</h2>
          <div class="svc-section-rule" aria-hidden="true"></div>
        </div>
{body}
      </section>''')
    related = ""
    if page.get("related"):
        cards = "\n".join(
            f'''      <a href="{h}" class="specialty-card">
        <div class="specialty-icon"><img src="{p}images/tx-icons/{i}" alt="" width="56" height="56" loading="lazy" decoding="async"></div>
        <div class="specialty-name">{t}</div>
        <p class="specialty-desc">{d}</p>
        <span class="specialty-tag">Know more &#8594;</span>
      </a>''' for t, h, i, d in page["related"])
        related = f'''
    <div class="svc-related">
      <span class="section-label">Explore More</span>
      <h2 style="font-family:var(--font-display);color:var(--navy);margin:8px 0 20px;">{page.get("related_title", "Related Guides &amp; Treatments")}</h2>
      <div class="specialties-grid" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr));">
{cards}
      </div>
    </div>'''

    title = page["title"]
    desc = page["description"]
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <!-- ===== SEO META TAGS ===== -->
  <title>{title}</title>
  <meta name="description" content="{esc_attr(desc)}">
  <meta name="robots" content="index, follow">
  <meta name="author" content="Seren Med Lounge">
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#063024">
  <meta name="geo.region" content="IN-KA">
  <meta name="geo.placename" content="Bengaluru, Karnataka, India">

  <!-- ===== OPEN GRAPH ===== -->
  <meta property="og:type" content="website">
  <meta property="og:locale" content="en_IN">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{esc_attr(title)}">
  <meta property="og:description" content="{esc_attr(desc)}">
  <meta property="og:image" content="{SITE}/images/og-image.jpg">
  <meta property="og:site_name" content="Seren Med Lounge">

  <!-- ===== TWITTER CARD ===== -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc_attr(title)}">
  <meta name="twitter:description" content="{esc_attr(desc)}">
  <meta name="twitter:image" content="{SITE}/images/og-image.jpg">

  <!-- ===== FAVICON ===== -->
  <link rel="icon" href="{p}favicon.ico" sizes="48x48">
  <link rel="icon" type="image/png" sizes="192x192" href="{p}images/favicon-192.png">
  <link rel="apple-touch-icon" href="{p}images/apple-touch-icon.png">

  <!-- ===== FONTS ===== -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400;1,500;1,600&family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">

  <!-- ===== STYLESHEET ===== -->
  <link rel="stylesheet" href="{p}css/style.css?v=8">
{schema_html}
</head>
<body>
<!-- ===================== NAVBAR ===================== -->
{render_nav(p, page.get("active", "/services"))}
<!-- Mobile Nav -->
{render_mobile(p)}

<section class="page-hero" aria-label="Page header">
  <div class="container">
    <nav class="breadcrumb" aria-label="Breadcrumb">
{crumb_html}
    </nav>
    <span class="section-label">{page["label"]}</span>
    <h1>{page["h1"]}</h1>
    <p class="page-hero-desc">{page["intro"]}</p>
    <div class="lp-hero-chips">{chips}</div>
    <div class="lp-hero-actions">
      <a href="/contact" class="btn btn-primary">Book a Consultation</a>
      <a href="tel:{PHONE_TEL}" class="btn btn-outline btn-light">{icon("phone")}Call {PHONE_TXT}</a>
      <a href="{WA}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp">{icon("chat")}WhatsApp</a>
    </div>
  </div>
</section>

<!-- CENTER CREDENTIALS BAR -->
<div class="tp-doctor-bar">
  <div class="container">
    <div class="tp-doctor-bar-inner">
      <div class="tp-doctor-bar-left">
        <div class="tp-doctor-bar-avatar"><img src="{p}images/favicon-192.png" alt="Seren Med Lounge" style="width:100%;height:100%;border-radius:50%;object-fit:cover;"></div>
        <div>
          <div class="tp-doctor-bar-name">Seren Med Lounge</div>
          <div class="tp-doctor-bar-creds">{page.get("bar", "Founded by Dr. Anil S Mehta · MBBS, MS (Mumbai) · FRCS (Edinburgh, UK)")}</div>
        </div>
      </div>
      <div class="tp-doctor-bar-badges">
        <div class="tp-doctor-bar-badge">{icon("clock")} Available 24/7</div>
        <div class="tp-doctor-bar-badge">{icon("award")} <strong>35+ Years</strong> Experience</div>
      </div>
    </div>
  </div>
</div>

<section class="section-cream" aria-label="{esc_attr(plain(page["crumb"]))} guide">
  <div class="container">
    <div class="svc-layout">
      <aside class="svc-rail">
        <nav class="svc-toc" aria-label="On this page">
          <div class="svc-toc-title">On this page</div>
{toc}
        <a href="#book">Book an Appointment</a>
        </nav>
        <div class="svc-rail-cta">
          <p>Not sure what is causing your symptoms? Talk to our team.</p>
          <a href="/contact" class="btn btn-primary">Book Consultation</a>
          <a href="tel:{PHONE_TEL}" class="svc-rail-phone">{icon("phone")}{PHONE_TXT}</a>
        </div>
      </aside>

      <div class="svc-article">

{chr(10).join(sections)}
{book_box(page)}
      </div>
    </div>
{related}
  </div>
</section>

<!-- ===================== FOOTER ===================== -->
{render_footer(p)}

<!-- ===================== FLOATING ACTIONS ===================== -->
<div class="float-actions" aria-label="Quick Contact">
  <a href="{WA}" class="float-btn float-btn-whatsapp" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp Seren Med Lounge">
    <span class="float-btn-icon" aria-hidden="true">{icon("chat")}</span>
    <span class="btn-label">WhatsApp</span>
  </a>
  <a href="tel:{PHONE_TEL}" class="float-btn float-btn-call" aria-label="Call Seren Med Lounge">
    <span class="float-btn-icon" aria-hidden="true">{icon("phone")}</span>
    <span class="btn-label">Call Now</span>
  </a>
</div>

<button class="back-to-top" aria-label="Back to top">↑</button>

<!-- ===================== COOKIE CONSENT ===================== -->
<div class="cookie-box" id="cookieBox" role="dialog" aria-live="polite" aria-label="Cookie consent">
  <h2>We value your privacy</h2>
  <p>We use cookies to run this site, remember your preferences, and load embedded content like maps and reviews. See our <a href="/privacy">Privacy Policy</a>.</p>
  <div class="cookie-actions">
    <button class="btn btn-primary" id="cookieAccept">Accept all</button>
    <button class="cookie-btn-essential" id="cookieEssential">Essential only</button>
  </div>
</div>

<script src="{p}js/main.js?v=8"></script>
</body>
</html>
'''
    out = ROOT / f"{slug}.html"
    out.write_text(doc, encoding="utf-8")
    return out


def load_pages():
    pages = []
    for f in sorted((ROOT / "tools" / "pages").glob("*.py")):
        spec = importlib.util.spec_from_file_location(f.stem, f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        pages.append(mod.PAGE)
    return pages


if __name__ == "__main__":
    only = sys.argv[1:]
    for page in load_pages():
        if only and page["slug"] not in only:
            continue
        print("built", build(page).relative_to(ROOT))
    subprocess.run([sys.executable, str(ROOT / "tools" / "sitegen.py")], check=True)
