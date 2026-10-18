#!/usr/bin/env python3
"""Hand-drawn SVG illustrations for the homepage "What We Do" panel (images/wwd/*.svg).
Original artwork in the site palette (navy / gold / cream). Run: python3 tools/wwd_art.py"""
import pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "images" / "wwd"
W, H = 800, 680
GOLD, GOLD_L, PALE, NAVY, NAVY_M = "#D7B788", "#E5CBA2", "#F6EEDC", "#0E2F22", "#0A4534"

def frame(body, glow=(400, 330)):
    gx, gy = glow
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#11382B"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
    <radialGradient id="glow" cx="{gx/W}" cy="{gy/H}" r="0.55"><stop offset="0" stop-color="{GOLD}" stop-opacity="0.22"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
    <radialGradient id="spot" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{GOLD_L}" stop-opacity="0.55"/><stop offset="1" stop-color="{GOLD_L}" stop-opacity="0"/></radialGradient>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{GOLD}" opacity="0.10"/></pattern>
  </defs>
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g fill="none" stroke="{GOLD}" stroke-opacity="0.10" stroke-width="1.5">
    <circle cx="{gx}" cy="{gy}" r="170"/><circle cx="{gx}" cy="{gy}" r="250"/><circle cx="{gx}" cy="{gy}" r="330"/>
  </g>
{body}
</svg>
'''

LINE = f'fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
THIN = f'fill="none" stroke="{GOLD_L}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="0.7"'
STROKE = f'stroke="{GOLD}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
def thin(width=2, opacity=0.7):
    return f'fill="none" stroke="{GOLD_L}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{opacity}"'

ART = {}

# 1. Daycare surgery: arrive at the center, recover, home the same day (sun path)
rays = "".join(f'<line x1="{400+52*c}" y1="{215+52*s}" x2="{400+68*c}" y2="{215+68*s}"/>' for c, s in
               [(1,0),(-1,0),(0,-1),(.707,-.707),(-.707,-.707),(.707,.707),(-.707,.707)])
ART["daycare-surgery"] = frame(f'''
  <path d="M150 470 A250 250 0 0 1 650 470" fill="none" stroke="{GOLD_L}" stroke-width="2.5" stroke-dasharray="3 12" stroke-linecap="round" stroke-opacity="0.8"/>
  <circle cx="400" cy="215" r="70" fill="url(#spot)"/>
  <circle cx="400" cy="215" r="34" fill="{GOLD}"/>
  <g stroke="{GOLD}" stroke-width="4" stroke-linecap="round">{rays}</g>
  <line x1="90" y1="470" x2="710" y2="470" stroke="{GOLD_L}" stroke-width="2" stroke-opacity="0.6"/>
  <!-- the center -->
  <g {LINE}><path d="M110 470 V372 H230 V470"/><path d="M100 372 H240"/><rect x="152" y="420" width="36" height="50"/></g>
  <g stroke="{GOLD}" stroke-width="5" stroke-linecap="round"><line x1="170" y1="388" x2="170" y2="408"/><line x1="160" y1="398" x2="180" y2="398"/></g>
  <!-- recovery recliner -->
  <g {LINE}><path d="M318 456 H486"/><path d="M330 456 L346 410 C350 400 360 396 370 400 L382 420 H470 C482 420 490 428 488 440 L486 456"/><path d="M336 456 V478 M478 456 V478"/></g>
  <ellipse cx="364" cy="404" rx="14" ry="9" fill="{PALE}" fill-opacity="0.18" stroke="{GOLD_L}" stroke-width="2"/>
  <!-- home -->
  <g {LINE}><path d="M590 470 V400 L640 360 L690 400 V470"/><rect x="626" y="424" width="28" height="46"/></g>
  <circle cx="652" cy="446" r="2.5" fill="{GOLD}"/>
  <!-- same-day markers -->
  <circle cx="170" cy="470" r="6" fill="{GOLD}"/><circle cx="640" cy="470" r="6" fill="{GOLD}"/>
  <g {THIN}><path d="M250 520 H550"/><path d="M536 510 L552 520 L536 530"/></g>
''', glow=(400, 300))

# 2. Weight loss & bariatric: stomach, sleeve and a measuring tape
STOM = 'M42 8 H56 V28 C58 36 62 42 70 46 C80 50 92 48 100 44 C110 40 118 48 116 62 C114 82 98 102 74 106 C50 110 28 98 24 76 C21 58 28 42 42 34 Z'
SLEEVE = 'M49 14 C49 32 46 46 44 58 C42 76 50 92 68 96 C84 99 98 92 108 78'
ticks = "".join(f'<line x1="{x}" y1="{530 - (x-150)*0.08 + 0}" x2="{x}" y2="{530 - (x-150)*0.08 + (14 if i%2==0 else 8)}"/>' for i, x in enumerate(range(170, 650, 24)))
ART["weight-loss-bariatric"] = frame(f'''
  <g transform="translate(212,70) scale(3.2)">
    <path d="{STOM}" fill="{PALE}" fill-opacity="0.06" stroke="{GOLD}" stroke-width="1.3" stroke-linejoin="round"/>
    <path d="{SLEEVE}" fill="none" stroke="{GOLD_L}" stroke-width="7" stroke-linecap="round" stroke-opacity="0.35"/>
    <path d="{SLEEVE}" fill="none" stroke="{GOLD}" stroke-width="0.9" stroke-dasharray="1.5 3.2" stroke-linecap="round"/>
    <path d="M30 70 C29 80 33 90 40 96" fill="none" stroke="{PALE}" stroke-width="1.6" stroke-linecap="round" stroke-opacity="0.35"/>
  </g>
  <!-- measuring tape -->
  <path d="M140 518 L660 476 L664 506 L144 548 Z" fill="{PALE}" fill-opacity="0.10" stroke="{GOLD}" stroke-width="3" stroke-linejoin="round"/>
  <g stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round" transform="translate(0,-8)">{ticks}</g>
  <circle cx="664" cy="491" r="18" fill="none" stroke="{GOLD}" stroke-width="3"/>
''', glow=(400, 300))

# 3. Laparoscopic & general surgery: abdomen, three small ports, instruments and camera
ART["laparoscopic-general-surgery"] = frame(f'''
  <path d="M262 600 C236 470 236 300 268 150" {LINE}/>
  <path d="M538 600 C564 470 564 300 532 150" {LINE}/>
  <path d="M268 150 C330 128 470 128 532 150" fill="none" stroke="{GOLD_L}" stroke-width="2" stroke-dasharray="4 10" stroke-linecap="round" stroke-opacity="0.6"/>
  <!-- organs, faint -->
  <g {thin(2, 0.35)}>
    <path d="M300 470 C300 420 340 420 340 450 C340 480 380 480 380 450 C380 420 420 420 420 450 C420 480 460 480 460 450 C460 420 500 420 500 470"/>
    <path d="M300 520 C330 500 360 540 400 520 C440 500 470 540 500 520"/>
  </g>
  <!-- instruments -->
  <g stroke="{GOLD}" stroke-width="4" stroke-linecap="round"><line x1="330" y1="345" x2="196" y2="96"/><line x1="470" y1="345" x2="604" y2="96"/></g>
  <g {LINE}><circle cx="188" cy="80" r="14"/><circle cx="612" cy="80" r="14"/><path d="M330 345 l-8 16 M330 345 l10 14"/><path d="M470 345 l8 16 M470 345 l-10 14"/></g>
  <!-- camera -->
  <line x1="400" y1="392" x2="400" y2="70" stroke="{GOLD_L}" stroke-width="6" stroke-linecap="round"/>
  <rect x="384" y="52" width="32" height="26" rx="6" fill="{GOLD}"/>
  <circle cx="400" cy="400" r="40" fill="url(#spot)"/>
  <!-- ports -->
  <g fill="{NAVY}" stroke="{GOLD}" stroke-width="4"><circle cx="330" cy="345" r="11"/><circle cx="470" cy="345" r="11"/><circle cx="400" cy="398" r="11"/></g>
''', glow=(400, 360))

# 4. Piles & anal care: the large bowel, drawn as a calm continuous line
COLON = 'M262 470 C250 400 250 280 262 214 C268 186 290 176 318 180 C380 190 420 196 482 182 C512 176 536 188 540 218 C548 290 548 360 540 420 C536 452 510 466 480 462 C452 458 434 474 432 500 L430 588'
ART["piles-anal-care"] = frame(f'''
  <path d="{COLON}" fill="none" stroke="{GOLD}" stroke-width="50" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{COLON}" fill="none" stroke="#0F3528" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{COLON}" fill="none" stroke="{GOLD_L}" stroke-width="40" stroke-dasharray="2 24" stroke-opacity="0.45"/>
  <path d="M262 470 C258 500 240 512 224 506" fill="none" stroke="{GOLD}" stroke-width="5" stroke-linecap="round"/>
  <circle cx="430" cy="588" r="56" fill="url(#spot)"/>
  <circle cx="430" cy="592" r="7" fill="{GOLD}"/>
  <!-- leaf: gentle, private care -->
  <g transform="translate(600,560) rotate(-30)">
    <path d="M0 0 C20 -40 60 -44 80 -40 C76 -18 50 18 0 0 Z" fill="{PALE}" fill-opacity="0.10" stroke="{GOLD}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M0 0 C26 -14 48 -26 80 -40" fill="none" stroke="{GOLD_L}" stroke-width="2"/>
  </g>
''', glow=(400, 330))

# 5. Women's health & gynaecology: uterus, tubes and ovaries above a lotus
petal = lambda a: f'<path d="M400 560 C380 520 384 480 400 456 C416 480 420 520 400 560 Z" transform="rotate({a} 400 560)"/>'
ART["womens-health"] = frame(f'''
  <circle cx="400" cy="300" r="120" fill="url(#spot)" opacity="0.6"/>
  <path d="M330 250 C328 212 472 212 470 250 C468 306 444 346 424 366 L424 418 C424 432 376 432 376 418 L376 366 C356 346 332 306 330 250 Z"
        fill="{PALE}" fill-opacity="0.08" {STROKE}/>
  <path d="M362 262 C366 300 384 326 400 336 C416 326 434 300 438 262" fill="none" stroke="{GOLD_L}" stroke-width="2" stroke-opacity="0.6"/>
  <g {LINE}>
    <path d="M334 246 C300 226 262 222 238 236 C222 246 222 268 236 276"/>
    <path d="M466 246 C500 226 538 222 562 236 C578 246 578 268 564 276"/>
  </g>
  <g {THIN}><path d="M236 276 l-14 8 M236 276 l-8 14 M236 276 l2 16"/><path d="M564 276 l14 8 M564 276 l8 14 M564 276 l-2 16"/></g>
  <g fill="{PALE}" fill-opacity="0.12" stroke="{GOLD}" stroke-width="4"><ellipse cx="262" cy="300" rx="24" ry="17"/><ellipse cx="538" cy="300" rx="24" ry="17"/></g>
  <g fill="{PALE}" fill-opacity="0.08" stroke="{GOLD}" stroke-width="3" stroke-linejoin="round">{petal(-60)}{petal(-30)}{petal(30)}{petal(60)}{petal(0)}</g>
  <path d="M300 566 C350 580 450 580 500 566" fill="none" stroke="{GOLD_L}" stroke-width="2.5" stroke-linecap="round" stroke-opacity="0.7"/>
''', glow=(400, 330))

# 6. Vein & foot care: lower leg and foot with veins, one being treated by laser
ART["vein-foot-care"] = frame(f'''
  <path d="M300 60 C272 160 266 260 296 330 C318 382 322 452 322 520 C320 576 336 604 366 604 L590 604 C626 602 628 556 592 550 L452 530 C404 520 378 494 374 444 C370 330 372 200 384 60"
        fill="{PALE}" fill-opacity="0.05" {STROKE}/>
  <!-- veins -->
  <g {thin(3, 0.7)}>
    <path d="M344 560 C340 500 352 470 340 430 C330 396 350 380 338 344 C326 306 346 284 336 240 C330 210 344 170 340 110"/>
    <path d="M338 344 C320 330 312 300 300 286"/>
    <path d="M340 430 C356 420 362 400 366 380"/>
    <path d="M336 240 C352 226 360 206 362 180"/>
    <path d="M344 560 C380 566 430 572 470 574"/>
  </g>
  <!-- varicose segment -->
  <path d="M338 344 C318 360 360 372 340 390 C320 408 360 418 340 430" fill="none" stroke="{GOLD}" stroke-width="5" stroke-linecap="round"/>
  <!-- laser fibre along the vein -->
  <path d="M340 110 C344 170 330 210 336 240" fill="none" stroke="{PALE}" stroke-width="3" stroke-linecap="round"/>
  <circle cx="336" cy="240" r="34" fill="url(#spot)"/>
  <circle cx="336" cy="240" r="6" fill="{PALE}"/>
  <line x1="340" y1="40" x2="340" y2="110" stroke="{GOLD}" stroke-width="5" stroke-linecap="round"/>
''', glow=(380, 330))

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, svg in ART.items():
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        print("wrote", f"images/wwd/{name}.svg")
