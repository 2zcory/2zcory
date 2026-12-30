#!/usr/bin/env python3
"""
Deterministic Light & Dark SVG generator for 2zcory/2zcory GitHub Profile.
Implements the DEV-014 Transit & Boarding Pass Bento SVG Design System (Zero-503).
"""

from __future__ import annotations

import html
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES: Dict[str, Dict[str, str]] = {
    "light": {
        "bg": "#FAF6EE",
        "stub": "#EFE9DC",
        "card": "#FFFDF9",
        "dot": "#D4CCBC",
        "dot_opacity": "0.55",
        "border": "#181B20",
        "divider": "#D8D0C2",
        "ink": "#15171A",
        "body": "#444952",
        "muted": "#5A606D",
        "header_bg_left": "#D93829",
        "header_bg_right": "#1B56B5",
        "header_text_left": "#FFFFFF",
        "header_text_right": "#FFFFFF",
        "header_sub_left": "#FFE4E0",
        "header_sub_right": "#DCE8FF",
        "status_bg": "#168052",
        "status_border": "#168052",
        "status_text": "#FFFFFF",
        "status_dot": "#A7F3D0",
        "card_header": "#EFE9DC",
        "card_stub": "#FAF6EE",
        "tag_bg": "#EFE9DC",
        "tag_border": "#D8D0C2",
        "tag_text": "#444952",
        "pill_bg": "#FFFDF9",
        "pill_text": "#15171A",
        "l1": "#D93829",
        "l1_ink": "#FFFFFF",
        "l2": "#1B56B5",
        "l2_ink": "#FFFFFF",
        "l3": "#168052",
        "l3_ink": "#FFFFFF",
        "l4": "#C98212",
        "l4_ink": "#FFFFFF",
        "bracket": "#D93829",
        "badge_bg": "#15171A",
        "badge_accent": "#D93829",
        "badge_ink": "#FAF6EE",
    },
    "dark": {
        "bg": "#111317",
        "stub": "#0D0F13",
        "card": "#181B21",
        "dot": "#242830",
        "dot_opacity": "0.55",
        "border": "#363B46",
        "divider": "#262A33",
        "ink": "#F4F1EA",
        "body": "#B9B5AC",
        "muted": "#9CA3AF",
        "header_bg_left": "#0D0F13",
        "header_bg_right": "#0D0F13",
        "header_text_left": "#a8ff53",
        "header_text_right": "#60A5FA",
        "header_sub_left": "#F4F1EA",
        "header_sub_right": "#F4F1EA",
        "status_bg": "#102820",
        "status_border": "#34D399",
        "status_text": "#34D399",
        "status_dot": "#34D399",
        "card_header": "#0D0F13",
        "card_stub": "#111317",
        "tag_bg": "#111317",
        "tag_border": "#262A33",
        "tag_text": "#B9B5AC",
        "pill_bg": "#181B21",
        "pill_text": "#F4F1EA",
        "l1": "#a8ff53",
        "l1_ink": "#111317",
        "l2": "#60A5FA",
        "l2_ink": "#111317",
        "l3": "#34D399",
        "l3_ink": "#111317",
        "l4": "#FB7185",
        "l4_ink": "#111317",
        "bracket": "#a8ff53",
        "badge_bg": "#0D0F13",
        "badge_accent": "#a8ff53",
        "badge_ink": "#F4F1EA",
    },
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def barcode_rects(x0: float, y0: float, total_w: float, h: float, pattern: str, color: str) -> str:
    """Renders crisp deterministic vector barcode bars inside [x0, x0+total_w]."""
    units = [int(ch) for ch in pattern]
    total_units = sum(units)
    scale = total_w / total_units
    out: List[str] = []
    cx = x0
    for idx, u in enumerate(units):
        w = u * scale
        if idx % 2 == 0:
            out.append(
                f'<rect x="{cx:.2f}" y="{y0:.2f}" width="{max(w, 0.8):.2f}" height="{h:.2f}" fill="{color}" shape-rendering="crispEdges"/>'
            )
        cx += w
    return "\n  ".join(out)


def render_hero(mode: str) -> str:
    """Renders Hero Boarding Pass SVG with clipped punch notches along top/bottom edges."""
    t = THEMES[mode]
    is_dark = mode == "dark"
    bar_pattern = "213112312113212213112312112312213112"
    bars = barcode_rects(626, 224, 200, 34, bar_pattern, t["ink"])

    dark_stripes = ""
    if is_dark:
        dark_stripes = (
            f'<rect x="1.5" y="1.5" width="606.5" height="4" fill="{t["l1"]}"/>'
            f'<rect x="608" y="1.5" width="236.5" height="4" fill="{t["l2"]}"/>'
        )

    sub_cards = [
        ("GATE // FOCUS", "AI+TS", "Next.js &amp; Webhooks", t["l1"]),
        ("SEAT // MODE", "ASYNC", "RFCs, PRs &amp; Tests", t["l2"]),
        ("ZONE // SYNC", "UTC+7", "APAC &amp; EU Overlap", t["l3"]),
        ("CLASS // BUILD", "FULL", "UI, API, MV3 &amp; CI", t["l4"]),
    ]
    cards_svg: List[str] = []
    for idx, (lbl, val, sub, acc) in enumerate(sub_cards):
        cx = 24 + idx * 143
        cy = 206
        cards_svg.append(
            f"""<g>
    <rect x="{cx}" y="{cy}" width="133" height="72" rx="4" fill="{t['card']}" stroke="{t['divider']}" stroke-width="1"/>
    <rect x="{cx}" y="{cy}" width="133" height="3" rx="1.5" fill="{acc}"/>
    <text x="{cx + 10}" y="{cy + 20}" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.9">{lbl}</text>
    <text x="{cx + 10}" y="{cy + 45}" fill="{t['ink']}" font-family="{FONT_MONO}" font-size="20" font-weight="800">{val}</text>
    <text x="{cx + 10}" y="{cy + 62}" fill="{t['body']}" font-family="{FONT_SANS}" font-size="9.5" font-weight="500">{sub}</text>
  </g>"""
        )

    # Outer ticket path with semicircular punch notches at x=608 (top & bottom)
    ticket_path = (
        "M 11.5 1.5 L 597 1.5 A 11 11 0 0 0 619 1.5 L 834.5 1.5 "
        "Q 844.5 1.5 844.5 11.5 L 844.5 288.5 Q 844.5 298.5 834.5 298.5 "
        "L 619 298.5 A 11 11 0 0 0 597 298.5 L 11.5 298.5 "
        "Q 1.5 298.5 1.5 288.5 L 1.5 11.5 Q 1.5 1.5 11.5 1.5 Z"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 300" width="846" height="300" role="img" aria-label="2zcory Remote Async Boarding Pass">
  <defs>
    <clipPath id="ticketClip">
      <path d="{ticket_path}"/>
    </clipPath>
    <pattern id="dotGrid" width="12" height="12" patternUnits="userSpaceOnUse">
      <circle cx="6" cy="6" r="0.7" fill="{t['dot']}" fill-opacity="{t['dot_opacity']}"/>
    </pattern>
  </defs>

  <g clip-path="url(#ticketClip)">
    <rect x="0" y="0" width="608" height="300" fill="{t['bg']}"/>
    <rect x="0" y="0" width="608" height="300" fill="url(#dotGrid)"/>
    <rect x="608" y="0" width="238" height="300" fill="{t['stub']}"/>
    <rect x="608" y="0" width="238" height="300" fill="url(#dotGrid)"/>

    <!-- Header Bar -->
    <rect x="0" y="0" width="608" height="45.5" fill="{t['header_bg_left']}"/>
    <rect x="608" y="0" width="238" height="45.5" fill="{t['header_bg_right']}"/>
    {dark_stripes}
    <line x1="0" y1="45.5" x2="846" y2="45.5" stroke="{t['divider']}" stroke-width="1.2"/>

    <text x="24" y="29" fill="{t['header_text_left']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.0">2ZCORY EXPRESS · REMOTE ASYNC PASS</text>
    <text x="586" y="29" text-anchor="end" fill="{t['header_sub_left']}" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8">FLIGHT CR-26 · UTC+7</text>
    <text x="626" y="29" fill="{t['header_text_right']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="1.0">BOARDING STUB</text>
    <text x="826" y="29" text-anchor="end" fill="{t['header_sub_right']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="800">01</text>

    <!-- Route Section -->
    <text x="24" y="70" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1.0">ORIGIN // DA NANG</text>
    <text x="24" y="104" fill="{t['ink']}" font-family="{FONT_SANS}" font-size="34" font-weight="800" letter-spacing="-0.5">DAD</text>

    <circle cx="116" cy="92" r="3.5" fill="none" stroke="{t['l1']}" stroke-width="2"/>
    <line x1="123" y1="92" x2="177" y2="92" stroke="{t['muted']}" stroke-width="1.4" stroke-dasharray="3 3"/>
    <path d="M185 92 L196 92 L191 84 L194 84 L200 92 L205 92 C206.5 92 206.5 94 205 94 L200 94 L194 102 L191 102 L196 94 L185 94 L182 97 L180 97 L182 93 L180 89 L182 89 Z" fill="{t['ink']}"/>
    <line x1="211" y1="92" x2="265" y2="92" stroke="{t['muted']}" stroke-width="1.4" stroke-dasharray="3 3"/>
    <circle cx="272" cy="92" r="3.5" fill="{t['l2']}"/>
    <text x="194" y="113" text-anchor="middle" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" letter-spacing="0.8">NON-STOP · EN / VI</text>

    <text x="288" y="70" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1.0">DEST // GLOBAL TEAMS</text>
    <text x="288" y="104" fill="{t['ink']}" font-family="{FONT_SANS}" font-size="34" font-weight="800" letter-spacing="-0.5">ASYNC</text>

    <!-- Status Pill -->
    <rect x="444" y="64" width="142" height="22" rx="11" fill="{t['status_bg']}" stroke="{t['status_border']}" stroke-width="1.2"/>
    <circle cx="457" cy="75" r="3.2" fill="{t['status_dot']}"/>
    <text x="520" y="78.5" text-anchor="middle" fill="{t['status_text']}" font-family="{FONT_MONO}" font-size="9.2" font-weight="800" letter-spacing="0.7">READY FOR ASYNC</text>
    <text x="586" y="103" text-anchor="end" fill="{t['body']}" font-family="{FONT_MONO}" font-size="9.8" font-weight="600">github.com/2zcory</text>

    <!-- Passenger Name & Tagline -->
    <text x="24" y="138" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="1.0">ENGINEER // GITHUB HANDLE</text>
    <text x="24" y="164" fill="{t['ink']}" font-family="{FONT_MONO}" font-size="25" font-weight="800" letter-spacing="0.4">2ZCORY / TRI NGUYEN</text>
    <text x="24" y="184" fill="{t['body']}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">Full-Stack Engineer — Next.js / TypeScript, AI Workflows &amp; Chrome MV3</text>

    <line x1="24" y1="196" x2="586" y2="196" stroke="{t['divider']}" stroke-width="1"/>
  </g>

  {''.join(cards_svg)}

  <!-- Right Stub -->
  <g>
    <rect x="668" y="60" width="116" height="116" rx="8" fill="{t['badge_bg']}" stroke="{t['divider']}" stroke-width="1.2"/>
    <path d="M676 74 L676 68 L682 68 M770 68 L776 68 L776 74 M676 162 L676 168 L682 168 M770 168 L776 168 L776 162" fill="none" stroke="{t['bracket']}" stroke-width="1.8" stroke-linecap="square"/>
    <circle cx="726" cy="118" r="34" fill="none" stroke="{t['divider']}" stroke-width="1" stroke-dasharray="3 3"/>
    <circle cx="726" cy="118" r="24" fill="none" stroke="{t['badge_accent']}" stroke-width="1.6"/>
    <text x="726" y="126" text-anchor="middle" fill="{t['badge_ink']}" font-family="{FONT_MONO}" font-size="23" font-weight="800" letter-spacing="1.2">2Z</text>
    <circle cx="750" cy="100" r="3" fill="{t['badge_accent']}"/>

    <text x="726" y="194" text-anchor="middle" fill="{t['ink']}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="0.9">PNR // ASYNC-2026</text>
    <text x="726" y="210" text-anchor="middle" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.8">TS · NEXT · AI · MV3</text>

    {bars}
    <text x="626" y="274" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.6">DAD → REMOTE</text>
    <text x="826" y="274" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.6">SEQ 001</text>
  </g>

  <!-- Stub Tear Line & Outer Frame -->
  <line x1="608" y1="15" x2="608" y2="285" stroke="{t['divider']}" stroke-width="1.6" stroke-dasharray="4 4"/>
  <path d="{ticket_path}" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
</svg>
"""


def render_pill(mode: str, code: str, label: str, accent_key: str, ink_key: str, width: int) -> str:
    t = THEMES[mode]
    acc = t[accent_key]
    acc_ink = t[ink_key]
    w = width
    pill_path = (
        f"M 6 1 L {w - 6} 1 Q {w - 1} 1 {w - 1} 6 L {w - 1} 11 "
        f"A 4 4 0 0 0 {w - 1} 19 L {w - 1} 24 Q {w - 1} 29 {w - 6} 29 "
        f"L 6 29 Q 1 29 1 24 L 1 6 Q 1 1 6 1 Z"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 30" width="{w}" height="30" role="img" aria-label="{esc(code)} {esc(label)}">
  <path d="{pill_path}" fill="{t['pill_bg']}" stroke="{t['border']}" stroke-width="1.3"/>
  <rect x="5" y="5" width="28" height="20" rx="3" fill="{acc}"/>
  <text x="19" y="18.2" text-anchor="middle" fill="{acc_ink}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800">{esc(code)}</text>
  <line x1="38" y1="5" x2="38" y2="25" stroke="{t['divider']}" stroke-width="1.2" stroke-dasharray="2 2"/>
  <text x="46" y="18.4" fill="{t['pill_text']}" font-family="{FONT_MONO}" font-size="10.2" font-weight="700">{esc(label)}</text>
</svg>
"""


def render_section_header(mode: str, badge: str, title: str, right_tag: str, accent_key: str = "l1", ink_key: str = "l1_ink") -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 38" width="846" height="38" role="img" aria-label="{esc(title)}">
  <rect x="1" y="1" width="844" height="36" rx="5" fill="{t['card_header']}" stroke="{t['border']}" stroke-width="1.3"/>
  <rect x="10" y="9" width="26" height="20" rx="3" fill="{t[accent_key]}"/>
  <text x="23" y="22.5" text-anchor="middle" fill="{t[ink_key]}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800">{esc(badge)}</text>
  <text x="46" y="23" fill="{t['ink']}" font-family="{FONT_SANS}" font-size="13" font-weight="800" letter-spacing="0.4">{esc(title)}</text>
  <rect x="664" y="9" width="170" height="20" rx="3" fill="{t['card']}" stroke="{t['divider']}" stroke-width="1"/>
  <text x="749" y="22" text-anchor="middle" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="0.6">{esc(right_tag)}</text>
</svg>
"""


def render_card(
    mode: str,
    station: str,
    accent_key: str,
    ink_key: str,
    category: str,
    title: str,
    desc1: str,
    desc2: str,
    tags: List[str],
    status_text: str,
    cta_text: str,
    bar_seed: str,
) -> str:
    t = THEMES[mode]
    acc = t[accent_key]
    acc_ink = t[ink_key]

    card_path = (
        "M 7.5 1.5 L 409.5 1.5 Q 415.5 1.5 415.5 7.5 L 415.5 142.5 "
        "A 6 6 0 0 0 415.5 154.5 L 415.5 188.5 Q 415.5 194.5 409.5 194.5 "
        "L 7.5 194.5 Q 1.5 194.5 1.5 188.5 L 1.5 154.5 "
        "A 6 6 0 0 0 1.5 142.5 L 1.5 7.5 Q 1.5 1.5 7.5 1.5 Z"
    )

    tag_elements: List[str] = []
    tx = 16.0
    for tg in tags:
        tw = max(44.0, len(tg) * 6.0 + 14.0)
        tag_elements.append(
            f'<rect x="{tx:.1f}" y="124" width="{tw:.1f}" height="17" rx="3" fill="{t["tag_bg"]}" stroke="{t["tag_border"]}" stroke-width="0.9"/>'
            f'<text x="{tx + tw / 2:.1f}" y="135.5" text-anchor="middle" fill="{t["tag_text"]}" font-family="{FONT_MONO}" font-size="8.6" font-weight="700">{esc(tg)}</text>'
        )
        tx += tw + 6.0

    bars = barcode_rects(286, 162, 62, 16, bar_seed, t["ink"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 417 196" width="417" height="196" role="img" aria-label="{esc(title)}">
  <defs>
    <clipPath id="cardClip">
      <path d="{card_path}"/>
    </clipPath>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="417" height="196" fill="{t['card']}"/>
    <rect x="0" y="0" width="417" height="42" fill="{t['card_header']}"/>
    <rect x="0" y="148.5" width="417" height="47.5" fill="{t['card_stub']}"/>
    <line x1="0" y1="42" x2="417" y2="42" stroke="{t['divider']}" stroke-width="1"/>

    <!-- Station Pill & Interchange Line -->
    <rect x="14" y="11" width="48" height="20" rx="3" fill="{acc}"/>
    <text x="38" y="24.2" text-anchor="middle" fill="{acc_ink}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800">{esc(station)}</text>

    <line x1="72" y1="21" x2="118" y2="21" stroke="{acc}" stroke-width="2.6"/>
    <circle cx="72" cy="21" r="3.5" fill="{t['card_header']}" stroke="{acc}" stroke-width="2"/>
    <circle cx="95" cy="21" r="4.8" fill="{acc}"/>
    <circle cx="95" cy="21" r="2" fill="{t['card_header']}"/>
    <circle cx="118" cy="21" r="3.5" fill="{t['card_header']}" stroke="{acc}" stroke-width="2"/>

    <text x="401" y="24.2" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.6">{esc(category)}</text>

    <!-- Body -->
    <text x="16" y="71" fill="{t['ink']}" font-family="{FONT_SANS}" font-size="20" font-weight="800" letter-spacing="-0.2">{esc(title)}</text>
    <text x="16" y="93" fill="{t['body']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">{esc(desc1)}</text>
    <text x="16" y="110" fill="{t['body']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">{esc(desc2)}</text>

    {''.join(tag_elements)}

    <!-- Footer Validation Stub -->
    <line x1="12" y1="148.5" x2="405" y2="148.5" stroke="{t['divider']}" stroke-width="1.3" stroke-dasharray="4 3"/>
    <circle cx="22" cy="172" r="3" fill="{acc}"/>
    <text x="31" y="175" fill="{t['ink']}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="0.5">{esc(status_text)}</text>

    {bars}
    <text x="401" y="175" text-anchor="end" fill="{t['ink']}" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="0.5">{esc(cta_text)}</text>
  </g>

  <path d="{card_path}" fill="none" stroke="{t['border']}" stroke-width="1.4"/>
</svg>
"""


def write_and_validate(filename: str, svg_text: str) -> None:
    ET.fromstring(svg_text)
    target = ASSETS_DIR / filename
    target.write_text(svg_text, encoding="utf-8")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    generated: List[str] = []

    for mode in ("light", "dark"):
        hero_name = f"hero-{mode}.svg"
        write_and_validate(hero_name, render_hero(mode))
        generated.append(hero_name)

        pills: List[Tuple[str, str, str, str, str, int]] = [
            ("btn-demo", "L1", "Live Demo (Next.js) ↗", "l1", "l1_ink", 204),
            ("btn-groupify", "L2", "Groupify (Chrome MV3) ↗", "l2", "l2_ink", 214),
            ("btn-sync", "L3", "Auto Git Sync (TS) ↗", "l3", "l3_ink", 192),
            ("btn-dotfiles", "L4", "Dotfiles & Neovim ↗", "l4", "l4_ink", 184),
        ]
        for base, code, lbl, ak, ik, w in pills:
            fn = f"{base}-{mode}.svg"
            write_and_validate(fn, render_pill(mode, code, lbl, ak, ik, w))
            generated.append(fn)

        sec_name = f"sec-featured-{mode}.svg"
        write_and_validate(
            sec_name,
            render_section_header(
                mode,
                "P1",
                "PLATFORM 01 · FEATURED SYSTEMS & LIVE PROOF",
                "ST-01 → ST-04 · 04 LINES",
                "l1",
                "l1_ink",
            ),
        )
        generated.append(sec_name)

        act_name = f"sec-activity-{mode}.svg"
        write_and_validate(
            act_name,
            render_section_header(
                mode,
                "P2",
                "PLATFORM 02 · CONTRIBUTION RHYTHM & COMMIT LOG",
                "52 WEEKS · DAILY SYNC",
                "l3",
                "l3_ink",
            ),
        )
        generated.append(act_name)

        cards = [
            (
                "card-01",
                "ST-01",
                "l1",
                "l1_ink",
                "AI + WEBHOOKS · NEXT.JS",
                "async-brief-webhook",
                "Turn raw meeting notes & events into Zod schemas",
                "and HMAC-SHA256 signed webhooks in under 10s.",
                ["Next.js", "TypeScript", "Zod", "HMAC"],
                "NEXT FLIGHT · 2027-01-03",
                "SPEC ↗",
                "2113211231211231",
            ),
            (
                "card-02",
                "ST-02",
                "l2",
                "l2_ink",
                "CHROME EXTENSION · MV3",
                "crx-tab-groups",
                "Priority URL auto-grouping, live tab inspector,",
                "and immutable sync snapshots with CDP tests.",
                ["React 18", "TypeScript", "Vite", "MV3"],
                "VERIFIED · CDP SUITE",
                "BOARD ↗",
                "1231122131121321",
            ),
            (
                "card-03",
                "ST-03",
                "l3",
                "l3_ink",
                "TOOLING · OBSIDIAN + CLI",
                "auto-git-sync & dotfiles",
                "Automated background Git sync plugin & modular",
                "Neovim/Lua workstation built for daily speed.",
                ["TypeScript", "Lua", "Git", "Obsidian"],
                "PRODUCTION · DAILY USE",
                "BOARD ↗",
                "2121311213211231",
            ),
            (
                "card-04",
                "ST-04",
                "l4",
                "l4_ink",
                "REMOTE ASYNC · UTC+7",
                "Async Delivery Protocol",
                "Spec-first PRs, automated test gates & 4h+ sync",
                "overlap across APAC, EU & US engineering teams.",
                ["RFC-First", "E2E Tests", "EN / VI"],
                "AVAILABLE · REMOTE",
                "REPOS ↗",
                "1132121123122113",
            ),
        ]
        for base, st, ak, ik, cat, ttl, d1, d2, tags, st_txt, cta_txt, seed in cards:
            fn = f"{base}-{mode}.svg"
            write_and_validate(
                fn,
                render_card(mode, st, ak, ik, cat, ttl, d1, d2, tags, st_txt, cta_txt, seed),
            )
            generated.append(fn)

    print(f"Generated and XML-validated {len(generated)} SVG assets in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
