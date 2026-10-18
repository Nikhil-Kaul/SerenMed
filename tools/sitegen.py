#!/usr/bin/env python3
"""
Seren Med Lounge - shared layout generator.

The site is plain static HTML (no build step on Netlify). This script keeps the
parts that repeat on every page in sync: the desktop mega-menu, the mobile menu
and the footer. Edit CATALOG / the templates below, then run:

    python3 tools/sitegen.py

It rewrites those blocks in every *.html file in the repo root and /services.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from icons import icon  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS_VERSION = 14   # bump after editing css/style.css
JS_VERSION = 12    # bump after editing js/main.js

PHONE_TEL = "+919036354361"
PHONE_TXT = "+91 90363 54361"
EMAIL = "serenmedlounge@gmail.com"
WA = ("https://wa.me/919036354361?text=Hello%20Seren%20Med%20Lounge%2C%20"
      "I%20would%20like%20to%20book%20an%20appointment.")
GOOGLE_REVIEWS = "https://www.google.com/maps?cid=7119771917772601170"   # Seren Med Lounge Google Business Profile
BODY_WHISPERS = "https://bodywhispers.netlify.app"  # switch to https://bodywhispers.serenmedlounge.com once that subdomain is live
ADDRESS = ("Ground Floor, No.73, Railway Parallel Rd, 4th Block, Kumara Park West, "
           "Seshadripuram, Bengaluru, Karnataka 560020")

# ---------------------------------------------------------------------------
# Service catalogue, grouped as in "Seren Services - classification.docx".
# Each item: (label, href, icon file in images/tx-icons, short description)
# ---------------------------------------------------------------------------
CATALOG = [
    {
        "key": "weight",
        "title": "Weight &amp; Metabolic Health",
        "sub": "Weight, diabetes, fatty liver, hormones",
        "hub": "/weight-loss-bariatric-surgery",
        "items": [
            ("Weight Loss &amp; Bariatric Surgery", "/weight-loss-bariatric-surgery", "weight_loss.svg",
             "Sleeve and bypass surgery, intragastric balloon and medically supervised weight management."),
            ("Medical Weight Management", "/services/weight-loss-treatments", "weight-medical.svg",
             "Doctor-led, non-surgical weight management with diet, activity and medical review."),
            ("Bariatric Surgery: Sleeve &amp; Bypass", "/weight-loss-bariatric-surgery#bariatric-surgery", "bariatric-sleeve.svg",
             "Laparoscopic sleeve gastrectomy and gastric bypass for suitable patients."),
            ("Intragastric Balloon", "/weight-loss-bariatric-surgery#intragastric-balloon", "gastric-balloon.svg",
             "A temporary, non-surgical balloon placed by endoscopy, with a supervised programme."),
            ("Endoscopic Sleeve (ESG)", "/weight-loss-bariatric-surgery#esg", "esg.svg",
             "Endoscopic sleeve gastroplasty: stomach reduction without external incisions."),
            ("Diabetes, Fatty Liver &amp; PCOS", "/weight-loss-bariatric-surgery#metabolic-health", "metabolic.svg",
             "Weight-related metabolic conditions assessed and managed together."),
        ],
    },
    {
        "key": "surgery",
        "title": "General &amp; Laparoscopic Surgery",
        "sub": "Stomach, abdomen and neck",
        "hub": "/laparoscopic-surgery",
        "items": [
            ("Laparoscopic Surgery", "/laparoscopic-surgery", "appendicectomy.png",
             "Keyhole surgery, including single-incision and advanced laparoscopic procedures."),
            ("Hernia (All Types)", "/hernia-treatment-types-surgery", "hernia.png",
             "Inguinal, umbilical, incisional, hiatus and recurrent hernia: assessment and repair."),
            ("Gallstones", "/gallstones-gallbladder-treatment", "gallbladder.png",
             "Gallstones, gallbladder pain and bile duct stones, and when surgery is advised."),
            ("Appendix (Appendicitis)", "/services/appendix-appendicitis-surgery", "appendicectomy.png",
             "Appendicitis symptoms and laparoscopic appendix removal."),
            ("Hiatus Hernia &amp; Acid Reflux", "/services/hiatus-hernia-repair-surgery-everything-you-need-to-know", "hernia.png",
             "Reflux, heartburn and hiatus hernia, from medical treatment to laparoscopic repair."),
            ("Acidity, Bloating &amp; Indigestion", "/digestive-health-acidity-bloating-indigestion", "gallbladder.png",
             "A symptom-led guide to acidity, gastritis, ulcers and other digestive problems."),
            ("Stomach &amp; Bowel Surgery", "/services/gastro-laparoscopic-surgery-advanced-care-for-digestive-health", "appendicectomy.png",
             "Laparoscopic surgery for the stomach, small and large bowel, and appendix."),
            ("Thyroid Surgery", "/services/thyroid-surgery-thyroidectomy", "thyroid.svg",
             "Thyroidectomy for goitre, nodules and other thyroid conditions."),
            ("Circumcision", "/services/circumcision-stapled", "circumcision.svg",
             "Stapler circumcision as a daycare procedure."),
        ],
    },
    {
        "key": "piles",
        "title": "Piles &amp; Anal Care",
        "sub": "Pain, bleeding or swelling near the anus",
        "hub": "/piles-fissure-fistula-abscess-colorectal-conditions",
        "items": [
            ("Piles, Fissure &amp; Fistula Guide", "/piles-fissure-fistula-abscess-colorectal-conditions", "piles.png",
             "Bleeding, pain, a lump or discharge? Understand the possible causes."),
            ("Piles", "/services/piles-hemorrhoids-treatment", "piles.png",
             "From diet and bowel-habit changes to office procedures and surgery."),
            ("Anal Fissure", "/services/anal-fissure", "fissure.png",
             "Medical treatment first, with procedures for chronic fissures."),
            ("Anal Fistula", "/services/anal-fistula", "fistula.png",
             "Treatment planned around the anatomy of the fistula."),
            ("Perianal Abscess", "/services/perianal-abscess", "fistula.png",
             "Prompt assessment and drainage of a painful perianal abscess."),
            ("Pilonidal Sinus", "/services/pilonidal-sinus-treatment", "pilonidal_sinus.png",
             "Painful swelling or discharge near the tailbone, and its treatment."),
        ],
    },
    {
        "key": "women",
        "title": "Women's Health",
        "sub": "Gynaecology and breast care",
        "hub": "/womens-health",
        "items": [
            ("Women's Health &amp; Gynaecology", "/womens-health", "ovarian_cystectomy.png",
             "Gynaecology, laparoscopic gynae surgery and breast care."),
            ("Hysterectomy", "/services/hysterectomy", "hysterectomy.png",
             "Laparoscopic and open hysterectomy, when it is needed."),
            ("Ovarian Cysts &amp; Gynae Laparoscopy", "/services/ovarian-cysts-gynae-laparoscopy", "ovarian_cystectomy.png",
             "Ovarian cysts and other conditions treated by gynaecological laparoscopy."),
            ("Breast Lumps", "/services/breast-lump-excision-early-detection-and-safe-removal", "breast.svg",
             "Assessment of breast lumps and excision when advised."),
            ("Breast Reduction &amp; Reconstruction", "/services/breast-surgery-augmentation-reduction-reconstruction", "breast.svg",
             "Breast reduction, reconstruction and augmentation surgery."),
        ],
    },
    {
        "key": "vein",
        "title": "Leg, Foot &amp; Vein Care",
        "sub": "Veins, wounds and foot problems",
        "hub": "/vein-foot-care",
        "items": [
            ("Vein &amp; Foot Care", "/vein-foot-care", "varicose_vein.png",
             "Varicose veins, diabetic foot, gangrene and foot problems."),
            ("Varicose Veins", "/services/varicose-veins-laser-surgery", "varicose_vein.png",
             "Laser treatment for varicose veins as a daycare procedure."),
            ("Diabetic Foot &amp; Gangrene", "/services/understanding-diabetic-foot-ulcers-and-abscesses", "diabetic-foot.svg",
             "Diabetic foot ulcers, infections, abscesses and gangrene."),
            ("Corns &amp; Calluses", "/services/scarless-corn-callus-excision-walk-pain-free-again", "corn.svg",
             "Excision of painful corns and calluses."),
            ("Nail Infection", "/services/nail-abscess-causes-symptoms-treatments-recovery-guide", "nail.svg",
             "Nail abscess and ingrown nail infection."),
        ],
    },
    {
        "key": "skin",
        "title": "Skin &amp; Minor Procedures",
        "sub": "Quick daycare procedures",
        "hub": "/daycare-surgery",
        "items": [
            ("Lipoma", "/services/lipoma-excision", "sebaceous.svg",
             "Removal of soft fatty lumps under the skin."),
            ("Sebaceous Cyst", "/services/sebaceous-cyst-excision-a-simple-solution-for-skin-bumps", "sebaceous.svg",
             "Excision of sebaceous cysts under local anaesthesia."),
            ("Mole Removal", "/services/mole-removal-surgery-scarless-cosmetic-skin-treatment", "mole.svg",
             "Removal of moles for medical or cosmetic reasons."),
            ("Torn Ear Lobe Repair", "/services/scarless-ear-lobe-repair", "ear-lobe.svg",
             "Repair of torn or stretched ear lobes."),
            ("Tummy Tuck", "/services/tummy-tuck-abdominoplasty", "tummy.svg",
             "Abdominoplasty to remove excess skin and fat."),
        ],
    },
]

# Pages whose nav item should be highlighted.
ACTIVE_BY_FILE = {
    "index.html": "/",
    "about.html": "/about",
    "international-patients.html": "/international-patients",
    "faqs.html": "/faqs",
    "contact.html": "/contact",
    "blog.html": "/blog",
}


def active_for(rel):
    if rel in ACTIVE_BY_FILE:
        return ACTIVE_BY_FILE[rel]
    if rel.startswith("blog-"):
        return "/blog"
    if rel in ("ebook.html", "privacy.html", "terms.html", "404.html",
               "thank-you.html", "patient-stories.html"):
        return None
    return "/services"


def cls(href, active):
    return ' class="active"' if href == active else ""


def render_nav(p, active):
    cols = []
    for cat in CATALOG:
        links = "\n".join(
            f'            <a href="{href}" role="menuitem"><img class="dd-icon" src="{p}images/tx-icons/{ic}" '
            f'alt="" width="28" height="28" loading="lazy" decoding="async">{label}</a>'
            for label, href, ic, _ in cat["items"])
        cols.append(
            f'          <div class="mega-col">\n'
            f'            <a href="{cat["hub"]}" class="dropdown-section-title mega-col-title" role="menuitem">{cat["title"]}</a>\n'
            f'            <div class="mega-col-sub">{cat["sub"]}</div>\n'
            f'{links}\n'
            f'          </div>')
    cols = "\n".join(cols)
    return f'''<nav class="navbar" role="navigation" aria-label="Main Navigation">
  <div class="navbar-inner">
    <a href="/" class="navbar-logo" aria-label="Seren Med Lounge Home">
      <img src="{p}images/seren-logo.png" alt="Seren Med Lounge Logo" class="navbar-logo-img" aria-hidden="true">
    </a>

    <ul class="navbar-nav" role="list">
      <li><a href="/"{cls("/", active)}>Home</a></li>
      <li><a href="/about"{cls("/about", active)}>About</a></li>
      <li class="nav-dropdown">
        <a href="/services"{cls("/services", active)}>Services</a>
        <div class="dropdown-menu mega" role="menu">
          <div class="mega-cols">
{cols}
          </div>
          <div class="mega-foot">
            <a href="/daycare-surgery" class="mega-foot-link" role="menuitem">Daycare Surgery &#8594;</a>
            <a href="/international-patients" class="mega-foot-link" role="menuitem">International Patients &#8594;</a>
            <a href="/services" class="mega-all" role="menuitem">View All Services &#8594;</a>
          </div>
        </div>
      </li>
      <li><a href="/international-patients"{cls("/international-patients", active)}>International Patients</a></li>
      <li><a href="/blog"{cls("/blog", active)}>Blog</a></li>
      <li><a href="/faqs"{cls("/faqs", active)}>FAQs</a></li>
      <li><a href="/contact"{cls("/contact", active)}>Contact</a></li>
    </ul>

    <div class="navbar-actions">
      <a href="tel:{PHONE_TEL}" class="navbar-phone" aria-label="Call {PHONE_TXT}">
        <span class="navbar-phone-icon">{icon("phone")}</span>
        <span>{PHONE_TXT}</span>
      </a>
      <a href="/contact" class="btn btn-primary btn-sm">Book Appointment</a>
      <button class="hamburger" aria-label="Open menu" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</nav>
'''


def render_mobile(p):
    parts = []
    for cat in CATALOG:
        parts.append(f'    <a href="{cat["hub"]}" class="mobile-dd-section-title">{cat["title"]}</a>')
        for label, href, ic, _ in cat["items"]:
            if href == cat["hub"]:
                continue
            parts.append(
                f'    <a href="{href}"><img class="dd-icon" src="{p}images/tx-icons/{ic}" alt="" width="28" '
                f'height="28" loading="lazy" decoding="async">{label}</a>')
    body = "\n".join(parts)
    return f'''<div class="mobile-nav" role="dialog" aria-label="Mobile Navigation">
  <a href="/">Home</a>
  <a href="/about">About</a>
  <div class="mobile-nav-dropdown">
  <button class="mobile-treatments-btn">Services <span class="mobile-dd-arrow">&#9662;</span></button>
  <div class="mobile-treatments-sub">
    <a href="/services" style="font-weight:600;">All Services &#8594;</a>
    <a href="/daycare-surgery" style="font-weight:600;">Daycare Surgery &#8594;</a>
{body}
  </div>
</div>
  <a href="/international-patients">International Patients</a>
  <a href="/blog">Blog</a>
  <a href="/faqs">FAQs</a>
  <a href="/contact">Contact</a>
  <div class="mobile-cta">
    <a href="/contact" class="btn btn-primary">Book Appointment</a>
    <a href="tel:{PHONE_TEL}" class="btn btn-outline">{icon("phone")}Call Us</a>
  </div>
</div>'''


def render_footer(p):
    return f'''<footer class="footer" role="contentinfo">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <div class="footer-logo-name">Seren Med Lounge</div>
        <div class="footer-logo-title">Surgical Center &amp; Day Care Center</div>
        <p class="footer-brand-desc">Your trusted partner for advanced surgical solutions in Bengaluru.</p>
        <div class="footer-reg">
          Founded by Dr. Anil S Mehta<br>
          Laparoscopic · Bariatric · Piles &amp; Anal Care<br>
          Women's Health · Vein &amp; Foot Care · Daycare Surgery
        </div>
      </div>

      <div>
        <div class="footer-heading">Quick Links</div>
        <ul class="footer-links" role="list">
          <li><a href="/">Home</a></li>
          <li><a href="/about">About Seren</a></li>
          <li><a href="/services">All Services</a></li>
          <li><a href="/daycare-surgery">Daycare Surgery</a></li>
          <li><a href="/international-patients">International Patients</a></li>
          <li><a href="/blog">Health Blog</a></li>
          <li><a href="/ebook">Free E-Book</a></li>
          <li><a href="/faqs">FAQs</a></li>
          <li><a href="/contact">Contact &amp; Appointment</a></li>
        </ul>
      </div>

      <div>
        <div class="footer-heading">Conditions We Treat</div>
        <ul class="footer-links" role="list">
          <li><a href="/piles-fissure-fistula-abscess-colorectal-conditions">Piles, Fissure &amp; Fistula</a></li>
          <li><a href="/hernia-treatment-types-surgery">Hernia</a></li>
          <li><a href="/gallstones-gallbladder-treatment">Gallstones</a></li>
          <li><a href="/digestive-health-acidity-bloating-indigestion">Acidity &amp; Indigestion</a></li>
          <li><a href="/weight-loss-bariatric-surgery">Weight Loss &amp; Bariatric Surgery</a></li>
          <li><a href="/vein-foot-care">Varicose Veins &amp; Diabetic Foot</a></li>
          <li><a href="/womens-health">Women's Health</a></li>
        </ul>
      </div>

      <div>
        <div class="footer-heading">Contact</div>
        <div class="footer-contact-item">
          <span class="footer-contact-icon" aria-hidden="true">{icon("pin")}</span>
          <span>{ADDRESS}</span>
        </div>
        <div class="footer-contact-item">
          <span class="footer-contact-icon" aria-hidden="true">{icon("phone")}</span>
          <span><a href="tel:{PHONE_TEL}" style="color:inherit;">{PHONE_TXT}</a></span>
        </div>
        <div class="footer-contact-item">
          <span class="footer-contact-icon" aria-hidden="true">{icon("mail")}</span>
          <span><a href="mailto:{EMAIL}" style="color:inherit;">{EMAIL}</a></span>
        </div>
        <div class="footer-contact-item">
          <span class="footer-contact-icon" aria-hidden="true">{icon("chat")}</span>
          <a href="{WA}" target="_blank" rel="noopener noreferrer" style="color:var(--gold-light);">WhatsApp for Appointment</a>
        </div>
        <div class="footer-contact-item">
          <span class="footer-contact-icon" aria-hidden="true">{icon("star")}</span>
          <a href="{GOOGLE_REVIEWS}" target="_blank" rel="noopener noreferrer" style="color:inherit;">Read our reviews on Google</a>
        </div>
      </div>
    </div>

    <p class="footer-kpme">Registered under the Karnataka Private Medical Establishments Act as a Clinic/Polyclinic with Observation (Allopathy) · KPME Reg. No. BLU09815ALCWO</p>
    <p class="footer-disclaimer">The information on this website is for general awareness only and is not a substitute for a consultation with a qualified doctor. Treatment suitability, risks and recovery differ from person to person and are discussed individually at consultation. In an emergency, please go to the nearest hospital emergency department.</p>

    <div class="footer-bottom">
      <span>© 2026 Seren Med Lounge. All rights reserved.</span>
      <div class="footer-bottom-links">
        <a href="/privacy">Privacy Policy</a>
        <a href="/terms">Terms</a>
        <a href="{p}sitemap.xml">Sitemap</a>
      </div>
    </div>
  </div>
</footer>'''


# ---------------------------------------------------------------------------
# Structured data (schema.org JSON-LD) shared by every page
# ---------------------------------------------------------------------------
import json as _json

SITE_URL = "https://serenmedlounge.in"
CLINIC_ID = SITE_URL + "/#clinic"
SAME_AS = [
    "https://www.facebook.com/profile.php?id=61575682822999",
    "https://www.instagram.com/serenmedlounge",
    "https://www.linkedin.com/company/seren-med-lounge/",
    "https://www.youtube.com/@serenmedlounge",
    GOOGLE_REVIEWS,
]
DOCTORS_LD = [
    {"id": "dr-anil-s-mehta", "name": "Dr. Anil S Mehta", "img": "dr-anil-mehta.webp", "kmc": "36167",
     "title": "Founder & Chairman; Laparoscopic, Gastrointestinal & Bariatric Surgeon",
     "quals": "MBBS, MS (Mumbai), FRCS (Edinburgh, UK)", "spec": ["Surgical", "Gastroenterologic"], "same": []},
    {"id": "dr-shivakumar-s", "name": "Dr. Shivakumar S", "img": "dr-shivakumar.webp", "kmc": "80847",
     "title": "General & Laparoscopic Surgeon", "quals": "DNB, FNB (Minimal Access Surgery)", "spec": ["Surgical"], "same": []},
    {"id": "dr-sankari-m", "name": "Dr. Sankari M", "img": "dr-sankari.webp", "kmc": "TMN 2012 0001099 KTK",
     "title": "Gynaecologist", "quals": "DNB (Obstetrics & Gynaecology), ICOG", "spec": ["Gynecologic", "Obstetric"], "same": []},
    {"id": "dr-prashanth-j-v", "name": "Dr. Prashanth J V", "img": "dr-prashanth-jv.webp", "kmc": "41048",
     "title": "Laser Varicose Vein, Laparoscopic & Colorectal Surgeon", "quals": "FMAS, FISCP",
     "spec": ["Surgical"], "same": ["https://drprashanthjv.com"]},
]
AREAS = ["Seshadripuram", "Kumara Park", "Malleshwaram", "Rajajinagar", "Sadashivanagar", "Gandhinagar",
         "Vasanth Nagar", "Majestic", "Basaveshwaranagar", "Yeshwanthpur", "Bengaluru"]


def clinic_ld():
    services = []
    for c in CATALOG:
        for label, href, _ic, _d in c["items"]:
            name = label.replace("&amp;", "&")
            services.append({"@type": "MedicalProcedure", "name": name, "url": SITE_URL + href.split("#")[0]})
    return {
        "@context": "https://schema.org",
        "@type": ["MedicalClinic", "MedicalBusiness"],
        "@id": CLINIC_ID,
        "name": "Seren Med Lounge",
        "alternateName": ["Seren Med Lounge by Dr Anil S Mehta", "Seren"],
        "description": ("Surgical center and day care center in Seshadripuram, Bengaluru, founded by Dr. Anil S Mehta "
                        "(FRCS Edinburgh): laparoscopic, bariatric and daycare surgery, piles and anal care, hernia, "
                        "gallstones, varicose veins and women's health."),
        "url": SITE_URL + "/",
        "logo": SITE_URL + "/images/favicon-192.png",
        "image": [SITE_URL + "/images/og-image.jpg", SITE_URL + "/images/about-entrance.jpg",
                  SITE_URL + "/images/facility-waiting-lounge.jpg"],
        "telephone": PHONE_TEL,
        "email": EMAIL,
        "address": {"@type": "PostalAddress",
                    "streetAddress": "Ground Floor, No.73, Railway Parallel Road, 4th Block, Kumara Park West, Seshadripuram",
                    "addressLocality": "Bengaluru", "addressRegion": "Karnataka", "postalCode": "560020", "addressCountry": "IN"},
        "geo": {"@type": "GeoCoordinates", "latitude": 12.9915983, "longitude": 77.5797164},
        "hasMap": GOOGLE_REVIEWS,
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                                       "opens": "00:00", "closes": "23:59"}],
        "medicalSpecialty": ["Surgical", "Gastroenterologic", "Gynecologic", "DietNutrition"],
        "isAcceptingNewPatients": True,
        "currenciesAccepted": "INR",
        "areaServed": [{"@type": "Place", "name": a + ", Bengaluru" if a != "Bengaluru" else "Bengaluru, Karnataka"} for a in AREAS],
        "availableService": services,
        "founder": {"@type": "Physician", "@id": SITE_URL + "/about#dr-anil-s-mehta", "name": "Dr. Anil S Mehta"},
        "identifier": {"@type": "PropertyValue", "propertyID": "KPME Registration (Karnataka)", "value": "BLU09815ALCWO"},
        "sameAs": SAME_AS,
    }


def physicians_ld():
    out = []
    for d in DOCTORS_LD:
        x = {"@context": "https://schema.org", "@type": "Physician", "@id": f"{SITE_URL}/about#{d['id']}",
             "name": d["name"], "jobTitle": d["title"], "description": f"{d['name']}, {d['quals']}. {d['title']} at Seren Med Lounge, Bengaluru.",
             "image": f"{SITE_URL}/images/{d['img']}", "medicalSpecialty": d["spec"],
             "identifier": {"@type": "PropertyValue", "propertyID": "Karnataka Medical Council Registration", "value": d["kmc"]},
             "worksFor": {"@id": CLINIC_ID}, "url": f"{SITE_URL}/about#our-team",
             "address": {"@type": "PostalAddress", "addressLocality": "Bengaluru", "addressRegion": "Karnataka", "addressCountry": "IN"}}
        if d["same"]:
            x["sameAs"] = d["same"]
        out.append(x)
    return out


def website_ld():
    return {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/",
            "name": "Seren Med Lounge", "inLanguage": "en-IN", "publisher": {"@id": CLINIC_ID}}


def breadcrumb_ld(html, url):
    m = re.search(r'<nav class="breadcrumb"[^>]*>(.*?)</nav>', html, re.S)
    if not m:
        return None
    items = []
    for a in re.finditer(r'<a href="([^"]+)">(.*?)</a>|<span>([^<]+)</span>', m.group(1)):
        if a.group(1):
            items.append((re.sub("<[^>]+>", "", a.group(2)), SITE_URL + (a.group(1) if a.group(1) != "/" else "/")))
        elif a.group(3) and a.group(3).strip() not in ("›", "&#8250;"):
            items.append((a.group(3), url))
    if len(items) < 2:
        return None
    import html as _h
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": _h.unescape(n).strip(), "item": u} for i, (n, u) in enumerate(items)]}


LD_BLOCK_RE = re.compile(r'\s*<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "MedicalClinic".*?</script>', re.S)
GEN_LD_RE = re.compile(r'\s*<script type="application/ld\+json" data-gen="[a-z]+">.*?</script>', re.S)


def apply_schema(html, rel):
    html = LD_BLOCK_RE.sub("", html)
    html = GEN_LD_RE.sub("", html)
    if rel in ("404.html", "thank-you.html"):
        return html
    path = "" if rel == "index.html" else rel[:-5]
    url = f"{SITE_URL}/{path}"
    blocks = [("clinic", clinic_ld())]
    if rel == "index.html":
        blocks.append(("website", website_ld()))
    if rel == "about.html":
        blocks += [("doctor", d) for d in physicians_ld()]
    if '"BreadcrumbList"' not in html:
        bc = breadcrumb_ld(html, url)
        if bc:
            blocks.append(("breadcrumb", bc))
    tags = "".join(f'\n  <script type="application/ld+json" data-gen="{k}">{_json.dumps(v, ensure_ascii=False)}</script>' for k, v in blocks)
    return html.replace("\n</head>", tags + "\n</head>", 1)


WA_GLYPH = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 3C9.4 3 4 8.4 4 15c0 2.4.7 4.6 2 6.5L4 29l7.7-2C13.5 27.6 14.7 28 16 28c6.6 0 12-5.4 12-13S22.6 3 16 3zm6 16.6c-.3.8-1.6 1.5-2.3 1.6-.6.1-1.3.2-3.7-.8-3.1-1.3-5.1-4.4-5.3-4.6-.2-.2-1.3-1.7-1.3-3.2s.8-2.3 1.1-2.6c.3-.3.6-.4.8-.4h.6c.2 0 .5-.1.7.5l1 2.4c.1.2.1.4 0 .6l-.4.6-.6.6c-.2.2-.4.4-.2.7.2.4 1 1.6 2.1 2.6 1.5 1.3 2.7 1.7 3.1 1.9.4.2.6.2.8-.1l1.2-1.4c.3-.3.5-.2.8-.1l2.5 1.2c.4.2.6.3.7.4.1.3.1.9-.2 1.7z"/></svg>')


def render_float():
    """One round contact button; tapping it reveals Call and WhatsApp."""
    return f"""<!-- ===================== FLOATING ACTIONS ===================== -->
<div class="contact-fab" id="contactFab">
  <div class="contact-fab-menu" id="contactFabMenu" aria-hidden="true">
    <a href="{WA}" class="contact-fab-option contact-fab-wa" target="_blank" rel="noopener noreferrer" tabindex="-1">
      <span class="contact-fab-label">WhatsApp us</span>
      <span class="contact-fab-dot">{WA_GLYPH}</span>
    </a>
    <a href="tel:{PHONE_TEL}" class="contact-fab-option contact-fab-call" tabindex="-1">
      <span class="contact-fab-label">Call {PHONE_TXT}</span>
      <span class="contact-fab-dot">{icon("phone")}</span>
    </a>
  </div>
  <button type="button" class="contact-fab-toggle" aria-expanded="false" aria-controls="contactFabMenu" aria-label="Contact Seren Med Lounge: call or WhatsApp">
    <span class="contact-fab-open">{icon("chat")}</span>
    <span class="contact-fab-close"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></span>
  </button>
</div>
"""


SHORT_TABS = {"weight": "Weight &amp; Metabolic", "surgery": "General &amp; Laparoscopic",
              "piles": "Piles &amp; Anal Care", "women": "Women's Health",
              "vein": "Leg, Foot &amp; Vein", "skin": "Skin &amp; Minor Procedures"}


def _card(p, label, href, ic, desc, extra=""):
    return (f'      <a href="{href}" class="specialty-card"{extra}>\n'
            f'        <div class="specialty-icon"><img src="{p}images/tx-icons/{ic}" alt="" width="56" height="56" loading="lazy" decoding="async"></div>\n'
            f'        <div class="specialty-name">{label}</div>\n'
            f'        <p class="specialty-desc">{desc}</p>\n'
            f'        <span class="specialty-tag">Know more &#8594;</span>\n'
            f'      </a>')


def render_tabbed_grid(p):
    """Homepage: category tabs + filterable cards (between SERVICES-GRID markers)."""
    tabs = "\n".join(
        f'      <button class="spec-tab{" active" if i == 1 else ""}" data-filter="{c["key"]}" '
        f'aria-pressed="{"true" if i == 1 else "false"}">{SHORT_TABS[c["key"]]}</button>'
        for i, c in enumerate(CATALOG))
    cards = "\n".join(_card(p, l, h, i, d, f' data-type="{c["key"]}"')
                      for c in CATALOG for l, h, i, d in c["items"])
    return (f'<!-- SERVICES-GRID:START -->\n    <div class="specialties-tabs" role="group" aria-label="Filter services by category">\n{tabs}\n    </div>\n\n'
            f'    <div class="specialties-grid">\n{cards}\n    </div>\n    <!-- SERVICES-GRID:END -->')


def render_category_sections(p):
    """Services page: one titled section per category (between SERVICES-CATEGORIES markers)."""
    out = []
    for c in CATALOG:
        cards = "\n".join(_card(p, l, h, i, d) for l, h, i, d in c["items"])
        out.append(
            f'    <div class="svc-cat" id="{c["key"]}">\n'
            f'      <div class="svc-cat-head">\n'
            f'        <div>\n'
            f'          <span class="section-label">{c["sub"]}</span>\n'
            f'          <h2>{c["title"]}</h2>\n'
            f'        </div>\n'
            f'        <a href="{c["hub"]}" class="btn btn-ghost btn-sm">Read the guide &#8594;</a>\n'
            f'      </div>\n'
            f'      <div class="specialties-grid">\n{cards}\n      </div>\n'
            f'    </div>')
    return "<!-- SERVICES-CATEGORIES:START -->\n" + "\n".join(out) + "\n    <!-- SERVICES-CATEGORIES:END -->"


_DIM_CACHE = {}


def _intrinsic(path):
    if path in _DIM_CACHE:
        return _DIM_CACHE[path]
    dims = None
    try:
        if path.suffix == ".svg":
            m = re.search(r'viewBox="[\d.\s-]+?\s([\d.]+)\s([\d.]+)"', path.read_text(encoding="utf-8"))
            if m:
                dims = (round(float(m.group(1))), round(float(m.group(2))))
        else:
            from PIL import Image
            with Image.open(path) as im:
                dims = im.size
    except Exception:
        dims = None
    _DIM_CACHE[path] = dims
    return dims


def add_img_dims(html, page_path):
    """Give every <img> intrinsic width/height (prevents layout shift); CSS still sets display size."""
    def fix(m):
        tag = m.group(0)
        if " width=" in tag and " height=" in tag:
            return tag
        src = re.search(r'src="([^"?#]+)', tag)
        if not src or src.group(1).startswith(("http", "data:")):
            return tag
        dims = _intrinsic((page_path.parent / src.group(1)).resolve())
        if not dims:
            return tag
        tag = re.sub(r'\s(width|height)="[^"]*"', "", tag)
        return tag[:-1].rstrip("/").rstrip() + f' width="{dims[0]}" height="{dims[1]}">'
    return re.sub(r"<img\b[^>]*>", fix, html)


FONT_HEAD_RE = re.compile(r'\s*<!-- ===== FONTS(?: \(self-hosted\))? ===== -->.*?(?=\n\s*<!-- ===== STYLESHEET ===== -->)', re.S)
CSS_LINK_RE = re.compile(r'<link rel="stylesheet" href="((?:\.\./)?)css/(?:style|site\.min)\.css\?v=\d+">')


def fix_head(html, p):
    """Local fonts (preloaded) + the minified stylesheet; no Google Fonts requests."""
    fonts = (f'\n\n  <!-- ===== FONTS (self-hosted) ===== -->\n'
             f'  <link rel="preload" href="{p}fonts/outfit-normal-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
             f'  <link rel="preload" href="{p}fonts/cormorant-garamond-normal-latin.woff2" as="font" type="font/woff2" crossorigin>')
    html = FONT_HEAD_RE.sub(lambda m: fonts, html, count=1)
    html = CSS_LINK_RE.sub(lambda m: f'<link rel="stylesheet" href="{m.group(1)}css/site.min.css?v={CSS_VERSION}">', html, count=1)
    return html


GRID_RE = re.compile(r'<!-- SERVICES-GRID:START -->.*?<!-- SERVICES-GRID:END -->', re.S)
CATS_RE = re.compile(r'<!-- SERVICES-CATEGORIES:START -->.*?<!-- SERVICES-CATEGORIES:END -->', re.S)
NAV_RE = re.compile(r'<nav class="navbar".*?</nav>\n', re.S)
MOBILE_RE = re.compile(r'<div class="mobile-nav".*?\n</div>\n  <a href="/(?:patient-stories|international-patients)">.*?<div class="mobile-cta">.*?</div>\n</div>', re.S)
FOOTER_RE = re.compile(r'<footer class="footer".*?</footer>', re.S)
FLOAT_RE = re.compile(r'<!-- =+ FLOATING ACTIONS =+ -->\n<div class="(?:float-actions|contact-fab)".*?\n</div>\n', re.S)
CTA_BANNER_RE = re.compile(r'\n<!-- =+ CTA BANNER =+ -->\n<section class="cta-banner".*?</section>\n', re.S)


def pages():
    return sorted(list(ROOT.glob("*.html")) + list(ROOT.glob("services/*.html")))


def apply(path):
    rel = path.relative_to(ROOT).as_posix()
    p = "../" if rel.startswith("services/") else ""
    html = path.read_text(encoding="utf-8")
    orig = html
    html, n1 = NAV_RE.subn(lambda m: render_nav(p, active_for(rel)), html, count=1)
    html, n2 = MOBILE_RE.subn(lambda m: render_mobile(p), html, count=1)
    html, n3 = FOOTER_RE.subn(lambda m: render_footer(p), html, count=1)
    # The big "Step Into Expert Care" banner is removed sitewide: the floating
    # WhatsApp / Call buttons and in-page booking blocks already cover it.
    html = CTA_BANNER_RE.sub("\n", html)
    html = FLOAT_RE.sub(lambda m: render_float(), html)
    html = GRID_RE.sub(lambda m: render_tabbed_grid(p), html)
    html = CATS_RE.sub(lambda m: render_category_sections(p), html)
    # Broken YouTube handle -> working channel.
    html = html.replace("https://youtube.com/@serenmedloungezhc", "https://www.youtube.com/@serenmedlounge")
    # Cache-bust the shared stylesheet / script after changes.
    html = re.sub(r'js/main\.js\?v=\d+', f'js/main.js?v={JS_VERSION}', html)
    html = fix_head(html, p)
    html = add_img_dims(html, path)
    html = apply_schema(html, rel)
    html = html.replace('<html lang="en">', '<html lang="en-IN">', 1)
    if (n1, n2, n3) != (1, 1, 1):
        print(f"  ! {rel}: nav={n1} mobile={n2} footer={n3}", file=sys.stderr)
    if html != orig:
        path.write_text(html, encoding="utf-8")
        return True
    return False


def write_sitemap():
    skip = {"404.html", "thank-you.html"}
    urls = []
    for f in pages():
        rel = f.relative_to(ROOT).as_posix()
        if rel in skip:
            continue
        path = "" if rel == "index.html" else rel[:-5]
        import datetime
        mod = datetime.date.fromtimestamp(f.stat().st_mtime).isoformat()
        urls.append(f"  <url><loc>{SITE_URL}/{path}</loc><lastmod>{mod}</lastmod></url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n",
        encoding="utf-8")


if __name__ == "__main__":
    import build_css
    build_css.build()
    changed = [p.relative_to(ROOT).as_posix() for p in pages() if apply(p)]
    write_sitemap()
    print(f"updated {len(changed)} pages; sitemap rewritten")
