#!/usr/bin/env python3
"""Isometric SVG diorama for the 캐시업 AI 오피스 page.

Office workers, drawn from the 3D figure renders in assets/:
  🥕 당근맨        — orange band  (char-carrot-lg.webp)
  💰 머니체크맨    — purple band  (char-purple-lg.webp)
  🥔 포테이토맨총괄 — blue band    (char-blue-lg.webp)
  🐭 신-스프린터사부 — mouse, 신규 광고 등록 담당 (char-splinter-lg.webp)
  🔴 라파엘로커팅맨 — red band     (char-red-lg.webp)
  🟣 보라색띠 연장맨 — purple band, 캐시업 연장작업 담당 (char-grape-lg.webp)
"""
import math
import os

SX, SY = 40.0, 24.0
CX, CY = 600.0, 95.0
N = 10
TH = 24

C = {
    "tileA": "#FBEFDC",
    "tileB": "#F5E3C8",
    "tileEdge": "#E8D2B2",
    "sideL": "#E0C8A6",
    "sideR": "#D4BA93",
    "woodTop": "#F3D9B2",
    "woodL": "#C79F6C",
    "woodR": "#DDBA8A",
    "grass": "#7CC194",
    "shell": "#4E9E63",
    "skin": "#7FCB83",
    "plastron": "#F6E3B4",
}

BAND = {"carrot": "#F2793D", "coin": "#8E6BD6", "potato": "#3F7BD6", "splinter": "#B4551F", "red": "#D5442C", "grape": "#7C4DBE"}

# 3D figure renders (transparent webp, relative to index.html)
FIG = {
    "carrot": {"src": "assets/char-carrot-lg.webp", "aspect": 440 / 560},
    "purple": {"src": "assets/char-purple-lg.webp", "aspect": 516 / 560},
    "blue": {"src": "assets/char-blue-lg.webp", "aspect": 472 / 560},
    "splinter": {"src": "assets/char-splinter-lg.webp", "aspect": 478 / 560},
    "red": {"src": "assets/char-red-lg.webp", "aspect": 511 / 560},
    "grape": {"src": "assets/char-grape-lg.webp", "aspect": 362 / 560},
}


def iso(x, y, z=0.0):
    return (CX + (x - y) * SX, CY + (x + y) * SY - z)


def pts(points):
    return " ".join(f"{round(a,1)},{round(b,1)}" for a, b in points)


def box(x, y, w, d, h, top, left, right, z0=0.0):
    a2, b2 = iso(x, y, z0 + h), iso(x + w, y, z0 + h)
    c2, e2 = iso(x + w, y + d, z0 + h), iso(x, y + d, z0 + h)
    b, c, e = iso(x + w, y, z0), iso(x + w, y + d, z0), iso(x, y + d, z0)
    return (
        f'<polygon points="{pts([c2, e2, e, c])}" fill="{left}"/>'
        f'<polygon points="{pts([b2, c2, c, b])}" fill="{right}"/>'
        f'<polygon points="{pts([a2, b2, c2, e2])}" fill="{top}"/>'
    )


def shadow(x, y, rx, ry, op=0.13):
    cx, cy = iso(x, y)
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx}" ry="{ry}" fill="#7A5528" opacity="{op}" filter="url(#soft)"/>'


def floor_patch(x, y, rx, ry, color, op=0.35):
    cx, cy = iso(x, y)
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx}" ry="{ry}" fill="{color}" opacity="{op}"/>'


def plant(x, y, s=1.0):
    o = [shadow(x, y, 22 * s, 10 * s, 0.11)]
    o.append(box(x - 0.26 * s, y - 0.26 * s, 0.52 * s, 0.52 * s, 20 * s, "#EFA173", "#C9794B", "#D98A5C"))
    cx, cy = iso(x, y, 20 * s)
    for dx, dy, r in [(-9, -12, 12), (8, -14, 13), (0, -24, 11), (-3, -4, 10)]:
        o.append(f'<ellipse cx="{cx+dx*s:.1f}" cy="{cy+dy*s:.1f}" rx="{r*s:.1f}" ry="{r*0.9*s:.1f}" fill="{C["grass"]}"/>')
        o.append(f'<ellipse cx="{cx+(dx-3)*s:.1f}" cy="{cy+(dy-4)*s:.1f}" rx="{r*0.45*s:.1f}" ry="{r*0.36*s:.1f}" fill="#A6DCB6" opacity="0.85"/>')
    return "".join(o)


# ------------------------------------------------------------------ furniture

def desk(x, y, w, d, h=38):
    """Wooden desk: slab top + four legs."""
    o = [f'<g>']
    for lx, ly in [(x + 0.06, y + 0.06), (x + w - 0.16, y + 0.06), (x + 0.06, y + d - 0.16), (x + w - 0.16, y + d - 0.16)]:
        o.append(box(lx, ly, 0.1, 0.1, h, "#D9B888", "#A8804F", "#BE9463"))
    o.append(box(x, y, w, d, 7, C["woodTop"], C["woodL"], C["woodR"], z0=h))
    o.append('</g>')
    return "".join(o)


def chair(x, y, s=1.0, color="#8FA6C4"):
    o = [shadow(x, y, 20 * s, 9 * s, 0.09)]
    o.append(box(x - 0.18 * s, y - 0.18 * s, 0.36 * s, 0.36 * s, 20 * s, "#CFDBEA", "#9FB0C7", "#B7C6D9"))
    o.append(box(x - 0.18 * s, y - 0.26 * s, 0.36 * s, 0.1 * s, 26 * s, color, "#6F86A6", "#8299B8", z0=20 * s))
    return "".join(o)


def laptop(x, y, s=1.0, screen="#3E5A7C", accent="#8FE3BE", base=45):
    """Laptop drawn as an upright billboard on the desk top (z=base)."""
    cx, cy = iso(x, y, base)
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s})">'
        f'<polygon points="-24,0 24,0 30,9 -18,9" fill="#D5DEEA" stroke="#B7C4D4"/>'
        f'<g transform="translate(-20,-2)">'
        f'<rect x="0" y="-30" width="44" height="30" rx="4" fill="#EDF1F7" stroke="#BFCBDA"/>'
        f'<rect x="3" y="-27" width="38" height="24" rx="2" fill="{screen}"/>'
        f'<rect x="6" y="-23" width="24" height="3.4" rx="1.7" fill="{accent}" opacity="0.9"/>'
        f'<rect x="6" y="-17" width="30" height="2.6" rx="1.3" fill="#FFFFFF" opacity="0.35"/>'
        f'<rect x="6" y="-12" width="18" height="2.6" rx="1.3" fill="#FFFFFF" opacity="0.25"/>'
        f'</g></g>'
    )


def mug(x, y, s=1.0, base=45):
    cx, cy = iso(x, y, base)
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s})">'
            f'<rect x="-6" y="-13" width="12" height="13" rx="2.5" fill="#FFFFFF" stroke="#DCC9AE"/>'
            f'<path d="M6 -10 q 6 0 6 4.6 q 0 4.6 -6 4.6" fill="none" stroke="#DCC9AE" stroke-width="1.8"/>'
            f'<ellipse cx="0" cy="-13" rx="6" ry="2.4" fill="#F1E4D2"/></g>')


def papers(x, y, s=1.0, base=45):
    cx, cy = iso(x, y, base)
    o = []
    for dx, dy, r in [(0, 0, -5), (4, 2, 4)]:
        o.append(f'<g transform="translate({cx+dx*s:.1f},{cy+dy*s:.1f}) rotate({r}) scale({s})">'
                 f'<polygon points="0,0 30,-6 38,4 8,10" fill="#FFFFFF" stroke="#E4D5BF"/>'
                 f'<path d="M6,1 l21,-4 M7,5 l19,-4" stroke="#D2C0A6" stroke-width="1.4" stroke-linecap="round"/></g>')
    return "".join(o)


def crate_carrots(x, y, s=1.0):
    o = [shadow(x, y, 20 * s, 9 * s, 0.11)]
    o.append(box(x - 0.3 * s, y - 0.3 * s, 0.6 * s, 0.6 * s, 16 * s, "#E9B584", "#C58A57", "#D89C68"))
    cx, cy = iso(x, y, 16 * s)
    for dx, a in [(-10, -14), (0, 0), (10, 12)]:
        o.append(f'<g transform="translate({cx+dx*s:.1f},{cy:.1f}) rotate({a})">'
                 f'<path d="M0 0 L-4.5 -17 L4.5 -17 Z" fill="#FF8A46"/>'
                 f'<path d="M0 -17 q -5 -8 -1 -12 q 4 5 1 12" fill="#66BB6A"/></g>')
    return "".join(o)


def vault(x, y, s=1.0):
    o = [shadow(x, y, 24 * s, 11 * s, 0.12)]
    o.append(box(x - 0.34 * s, y - 0.34 * s, 0.68 * s, 0.68 * s, 42 * s, "#C3CCD8", "#7E8A99", "#9BA8B7"))
    cx, cy = iso(x + 0.34 * s, y + 0.34 * s, 24 * s)
    o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{8*s:.1f}" fill="#EBF0F6" stroke="#6F7B89" stroke-width="2"/>')
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        o.append(f'<line x1="{cx+math.cos(rad)*5.6*s:.1f}" y1="{cy+math.sin(rad)*5.6*s:.1f}" x2="{cx+math.cos(rad)*7.4*s:.1f}" y2="{cy+math.sin(rad)*7.4*s:.1f}" stroke="#6F7B89" stroke-width="1.3"/>')
    o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{2.2*s:.1f}" fill="#6F7B89"/>')
    return "".join(o)


def coin_stack(x, y, s=1.0, n=3):
    o = [shadow(x, y, 15 * s, 7 * s, 0.09)]
    cx, cy = iso(x, y)
    for i in range(n):
        yy = cy - i * 6 * s
        o.append(f'<ellipse cx="{cx:.1f}" cy="{yy:.1f}" rx="{9*s:.1f}" ry="{4.5*s:.1f}" fill="#E9B23C"/>')
        o.append(f'<ellipse cx="{cx:.1f}" cy="{yy-2*s:.1f}" rx="{9*s:.1f}" ry="{4.5*s:.1f}" fill="#FFDA7A"/>')
    return "".join(o)


def parcel(x, y, s=1.0, n=1):
    o = [shadow(x, y, 18 * s, 8 * s, 0.10)]
    o.append(box(x - 0.28 * s, y - 0.28 * s, 0.56 * s, 0.56 * s, 26 * s, "#E7C699", "#B98D5B", "#CEA36E"))
    o.append(box(x - 0.18 * s, y - 0.18 * s, 0.36 * s, 0.36 * s, 20 * s, "#F0D9B4", "#C99B67", "#DBB280", z0=26 * s))
    return "".join(o)


def coffee_table(x, y, s=1.0):
    o = [shadow(x, y, 28 * s, 13 * s, 0.10)]
    o.append(box(x - 0.36 * s, y - 0.36 * s, 0.72 * s, 0.72 * s, 22 * s, "#F6E3C8", "#C8A277", "#DCB98C"))
    o.append(mug(x - 0.1 * s, y - 0.08 * s, 0.66 * s, base=22 * s))
    o.append(mug(x + 0.14 * s, y + 0.1 * s, 0.66 * s, base=22 * s))
    return "".join(o)


def phone(x, y, base=55, s=1.0):
    """Mobile phone standing on a desk, showing a shopping product card."""
    cx, cy = iso(x, y, base)
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s})">'
            f'<rect x="-11" y="-34" width="22" height="34" rx="4" fill="#3B3630"/>'
            f'<rect x="-8.5" y="-31" width="17" height="28" rx="2" fill="#FFFFFF"/>'
            f'<rect x="-6.5" y="-28.6" width="13" height="10" rx="1.5" fill="#F6D9BE"/>'
            f'<rect x="-6.5" y="-16.6" width="13" height="2.2" rx="1.1" fill="#D8C7AC"/>'
            f'<rect x="-6.5" y="-12.6" width="9" height="2.2" rx="1.1" fill="#E7DCCB"/>'
            f'<circle cx="0" cy="-1.6" r="1.3" fill="#8A7660"/>'
            f'</g>')


def sign_card(x, y, base, big="7/8", small="신규 광고", w=58):
    """Small standing card on a desk top, e.g. the ad-registration progress."""
    cx, cy = iso(x, y, base)
    return (f'<g transform="translate({cx:.1f},{cy:.1f})">'
            f'<rect x="-{w/2:.0f}" y="-30" width="{w}" height="30" rx="6" fill="#FFFFFF" stroke="#EFC9A4" stroke-width="1.6" filter="url(#cardShadow)"/>'
            f'<text x="0" y="-17" text-anchor="middle" font-family="Noto Sans KR, sans-serif" font-size="13" font-weight="800" fill="#B4551F">{big}</text>'
            f'<text x="0" y="-6" text-anchor="middle" font-family="Noto Sans KR, sans-serif" font-size="8" fill="#9C8770">{small}</text>'
            f'</g>')


def scoreboard(x, y, s=1.0, big="7/24", small="연장 진행"):
    cx, cy = iso(x, y)
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s})">'
            f'<line x1="0" y1="0" x2="0" y2="-52" stroke="#C0A47F" stroke-width="4"/>'
            f'<line x1="-24" y1="0" x2="24" y2="0" stroke="#C0A47F" stroke-width="4"/>'
            f'<rect x="-42" y="-104" width="84" height="54" rx="9" fill="#FFFFFF" stroke="#EFC9A4" stroke-width="2" filter="url(#cardShadow)"/>'
            f'<text x="0" y="-77" text-anchor="middle" font-family="Noto Sans KR, sans-serif" font-size="21" font-weight="800" fill="#F2793D">{big}</text>'
            f'<text x="0" y="-60" text-anchor="middle" font-family="Noto Sans KR, sans-serif" font-size="10.5" fill="#9C8770">{small}</text>'
            f'</g>')


# ------------------------------------------------------------------ turtles

def figure(x, y, h, key, op=0.15):
    """Place a 3D figure render standing on the iso floor at plan point (x, y)."""
    cx, cy = iso(x, y)
    f = FIG[key]
    w = h * f["aspect"]
    return "".join([
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{w*0.40:.1f}" ry="{w*0.16:.1f}" '
        f'fill="#7A5528" opacity="{op}" filter="url(#soft)"/>',
        f'<image href="{f["src"]}" x="{cx-w/2:.1f}" y="{cy-h:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'preserveAspectRatio="xMidYMax meet"/>',
    ])


def turtle(x, y, s=1.0, band="#F2793D", prop="carrot", badge_label=None, badge_color=None):
    """Cute ninja turtle standing on the iso floor at plan point (x, y)."""
    cx, cy = iso(x, y)
    o = [shadow(x, y, 26 * s, 12 * s, 0.16), f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s})">']

    # legs / feet
    o.append('<ellipse cx="-14" cy="-6" rx="9" ry="6" fill="#6DBA72"/>')
    o.append('<ellipse cx="14" cy="-6" rx="9" ry="6" fill="#6DBA72"/>')
    o.append('<ellipse cx="-14" cy="-4" rx="9" ry="4" fill="#5CA863"/>')
    o.append('<ellipse cx="14" cy="-4" rx="9" ry="4" fill="#5CA863"/>')

    # arms
    o.append(f'<path d="M-25 -58 Q -40 -54 -41 -40" stroke="#7FCB83" stroke-width="10" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M25 -58 Q 40 -54 41 -40" stroke="#7FCB83" stroke-width="10" fill="none" stroke-linecap="round"/>')

    # shell (body)
    o.append('<ellipse cx="0" cy="-52" rx="31" ry="34" fill="#3F8A54"/>')
    o.append('<ellipse cx="0" cy="-54" rx="28" ry="31" fill="#4E9E63"/>')
    # shell pattern
    o.append('<path d="M0 -80 L-14 -66 L-8 -52 L8 -52 L14 -66 Z" fill="#458F58" opacity="0.55"/>')
    # plastron
    o.append('<ellipse cx="0" cy="-48" rx="19" ry="23" fill="#F6E3B4"/>')
    o.append('<path d="M0 -68 L0 -28 M-12 -58 L12 -58 M-12 -42 L12 -42" stroke="#E4CB92" stroke-width="1.6" opacity="0.9"/>')
    # belt
    o.append('<path d="M-27 -40 Q 0 -33 27 -40" stroke="#A9713F" stroke-width="6" fill="none" stroke-linecap="round"/>')
    o.append('<rect x="-6" y="-42" width="12" height="9" rx="2" fill="#E8C063" stroke="#B98D3B" stroke-width="1.4"/>')

    # head
    o.append('<circle cx="0" cy="-96" r="24" fill="#7FCB83"/>')
    o.append('<circle cx="0" cy="-94" r="21" fill="#8AD68E"/>')
    # band
    o.append(f'<path d="M-24 -100 Q 0 -94 24 -100 L24 -88 Q 0 -82 -24 -88 Z" fill="{band}"/>')
    o.append(f'<path d="M-24 -97 L-40 -104 L-36 -94 L-42 -86 L-24 -90 Z" fill="{band}"/>')
    o.append(f'<path d="M24 -97 L40 -104 L36 -94 L42 -86 L24 -90 Z" fill="{band}"/>')
    # eyes
    o.append('<circle cx="-9" cy="-95" r="6" fill="#FFFFFF"/><circle cx="9" cy="-95" r="6" fill="#FFFFFF"/>')
    o.append('<circle cx="-8" cy="-95" r="3.2" fill="#2F2A22"/><circle cx="10" cy="-95" r="3.2" fill="#2F2A22"/>')
    o.append('<circle cx="-9.2" cy="-96.4" r="1.1" fill="#FFFFFF"/><circle cx="8.8" cy="-96.4" r="1.1" fill="#FFFFFF"/>')
    # mouth + blush
    o.append('<path d="M-5 -84 Q 0 -79 5 -84" stroke="#2F2A22" stroke-width="2" fill="none" stroke-linecap="round"/>')
    o.append('<ellipse cx="-16" cy="-86" rx="4" ry="2.4" fill="#F58C7C" opacity="0.35"/>')
    o.append('<ellipse cx="16" cy="-86" rx="4" ry="2.4" fill="#F58C7C" opacity="0.35"/>')

    # prop in right hand
    if prop == "carrot":
        o.append('<g transform="translate(42,-44) rotate(14)">'
                 '<path d="M0 0 L-6 -30 L6 -30 Z" fill="#FF8A46"/>'
                 '<path d="M0 -30 q -7 -10 -1 -15 q 6 7 1 15" fill="#66BB6A"/>'
                 '<path d="M-3 -18 l2 -4 M2 -22 l-1 -4" stroke="#E9733A" stroke-width="1.4" stroke-linecap="round"/></g>')
    elif prop == "coin":
        o.append('<g transform="translate(42,-42)"><circle r="11" fill="#F6C244" stroke="#D9A02F" stroke-width="2"/>'
                 '<circle r="7" fill="#FFDA7A"/><path d="M-2 -5 L-2 5 M-2 -5 L3 -5 M-2 0 L2 0" stroke="#C58B2A" stroke-width="2" stroke-linecap="round" fill="none"/></g>')
    else:  # clipboard
        o.append('<g transform="translate(40,-46) rotate(-8)"><rect x="-13" y="-17" width="26" height="34" rx="3" fill="#B08A5E"/>'
                 '<rect x="-10" y="-14" width="20" height="28" rx="2" fill="#FFFFFF"/>'
                 '<path d="M-6 -8 h12 M-6 -3 h12 M-6 2 h8 M-6 7 h10" stroke="#C9B695" stroke-width="1.8" stroke-linecap="round"/>'
                 '<rect x="-4" y="-20" width="8" height="5" rx="1.6" fill="#8A6A3F"/></g>')

    o.append('</g>')
    return "".join(o)


def badge(x, y, emoji, name, color, w=120, h=32, sub=None, img=None):
    x0, y0 = x - w / 2, y - h
    cx, cy = x0 + 18, y0 + h / 2
    if img:
        cid = "bc" + str(abs(hash((round(x, 1), round(y, 1), name))) % 100000)
        face = (f'<defs><clipPath id="{cid}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="11"/></clipPath></defs>'
                f'<image href="{img}" x="{cx-11:.1f}" y="{cy-11:.1f}" width="22" height="22" '
                f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{cid})"/>')
    else:
        face = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="{color}" opacity="0.16"/>'
                f'<text x="{cx:.1f}" y="{cy+5:.1f}" text-anchor="middle" font-size="13">{emoji}</text>')
    body = (
        f'<g class="scene-badge">'
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w}" height="{h}" rx="{h/2}" fill="#FFFFFF" stroke="{color}" stroke-width="1.8" filter="url(#cardShadow)"/>'
        f'{face}'
        f'<text x="{x0+34:.1f}" y="{y0+h/2+4.6:.1f}" font-family="Noto Sans KR, sans-serif" font-size="12" font-weight="700" fill="#3A2B1C">{name}</text>'
        f'</g>'
    )
    return body


def build():
    o = ['<svg id="scene" viewBox="0 0 1200 640" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet" role="img" aria-label="캐시업 AI 오피스 아이소메트릭 뷰">']
    o.append('''<defs>
    <radialGradient id="glow" cx="50%" cy="42%" r="58%">
      <stop offset="0%" stop-color="#FFE7C6"/><stop offset="100%" stop-color="#FFFBF4" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFDF9"/><stop offset="100%" stop-color="#FDF3E4"/>
    </linearGradient>
    <filter id="soft" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="cardShadow" x="-40%" y="-40%" width="180%" height="200%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#8A6A3F" flood-opacity="0.20"/>
    </filter>
    <filter id="bigShadow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="16"/></filter>
    </defs>''')
    o.append('<rect x="-200" y="-200" width="1600" height="1040" fill="none"/>')
    o.append('<ellipse cx="600" cy="350" rx="540" ry="280" fill="url(#glow)"/>')
    o.append('<ellipse cx="600" cy="596" rx="310" ry="32" fill="#C79A66" opacity="0.18" filter="url(#bigShadow)"/>')

    left = [iso(0, N), iso(N, N)]
    right = [iso(N, N), iso(N, 0)]
    o.append(f'<polygon points="{pts([left[0], left[1], (left[1][0], left[1][1]+TH), (left[0][0], left[0][1]+TH)])}" fill="{C["sideR"]}"/>')
    o.append(f'<polygon points="{pts([right[0], right[1], (right[1][0], right[1][1]+TH), (right[0][0], right[0][1]+TH)])}" fill="{C["sideL"]}"/>')

    for i in range(N):
        for j in range(N):
            fill = C["tileA"] if (i + j) % 2 == 0 else C["tileB"]
            o.append(f'<polygon points="{pts([iso(i,j), iso(i+1,j), iso(i+1,j+1), iso(i,j+1)])}" fill="{fill}"/>')
    o.append(f'<polygon points="{pts([iso(0,0), iso(N,0), iso(N,N), iso(0,N)])}" fill="none" stroke="{C["tileEdge"]}" stroke-width="2"/>')


    # ---------------- 당근맨 (left station)
    o.append(chair(1.9, 3.1, 1.0, color="#F0B58C"))
    o.append(desk(0.75, 3.55, 2.6, 1.05, h=48))
    o.append(laptop(1.1, 3.72, 1.0, screen="#3E5A7C", accent="#8FE3BE", base=55))
    o.append(papers(2.35, 3.78, 0.85, base=55))
    o.append(mug(3.0, 3.62, 0.78, base=55))
    o.append(crate_carrots(0.4, 6.35, 0.85))
    o.append(figure(1.9, 5.15, 124, "carrot"))

    # ---------------- 머니체크맨 (right station)
    o.append(chair(4.4, 0.75, 1.0, color="#C3B4E8"))
    o.append(desk(3.4, 0.55, 2.6, 1.05, h=48))
    o.append(laptop(3.75, 0.72, 1.0, screen="#33503F", accent="#8BE0B0", base=55))
    o.append(coin_stack(5.0, 0.78, 0.72, 3))
    o.append(mug(5.65, 0.62, 0.78, base=55))
    o.append(vault(5.9, 1.45, 0.8))
    o.append(figure(4.9, 2.15, 124, "purple"))
    o.append(coin_stack(5.9, 2.3, 0.62, 2))

    # ---------------- 포테이토맨총괄 (front station)
    o.append(f'<polygon points="{pts([iso(4.1,5.1), iso(8.1,5.1), iso(8.1,7.9), iso(4.1,7.9)])}" fill="#F6D9BE" opacity="0.55"/>')
    o.append(f'<polygon points="{pts([iso(4.1,5.1), iso(8.1,5.1), iso(8.1,7.9), iso(4.1,7.9)])}" fill="none" stroke="#EFC09B" stroke-width="2" stroke-dasharray="7 6"/>')
    o.append(chair(6.05, 5.05, 1.05, color="#C9A46E"))
    o.append(desk(4.5, 5.5, 3.0, 1.15, h=52))
    o.append(laptop(4.9, 5.68, 1.05, screen="#3A3F63", base=59))
    o.append(papers(6.25, 5.8, 0.9, base=59))
    o.append(mug(7.2, 5.62, 0.85, base=59))
    o.append(parcel(3.6, 6.55, 0.9))
    o.append(figure(6.1, 7.2, 130, "blue"))

    # ---------------- 신-스프린터사부 (bottom-left station · 신규 광고 등록)
    o.append(f'<polygon points="{pts([iso(0.45,7.05), iso(3.15,7.05), iso(3.15,8.55), iso(0.45,8.55)])}" fill="#FBEFE0" opacity="0.5"/>')
    o.append(f'<polygon points="{pts([iso(0.45,7.05), iso(3.15,7.05), iso(3.15,8.55), iso(0.45,8.55)])}" fill="none" stroke="#EFCDA6" stroke-width="2" stroke-dasharray="7 6"/>')
    o.append(chair(1.8, 6.95, 1.0, color="#E2C6A4"))
    o.append(desk(0.6, 7.3, 2.4, 1.05, h=48))
    o.append(laptop(0.95, 7.47, 1.0, screen="#5A3A34", accent="#FFC08A", base=55))
    o.append(papers(2.2, 7.53, 0.8, base=55))
    o.append(mug(2.8, 7.4, 0.74, base=55))
    o.append(figure(1.75, 8.7, 132, "splinter"))
    o.append(sign_card(3.05, 8.85, 0, "9건", "신규 광고", w=62))

    # ---------------- 라파엘로커팅맨 (top-right station · 모바일 상품카드 커팅)
    o.append(f'<polygon points="{pts([iso(7.15,0.95), iso(9.75,0.95), iso(9.75,2.25), iso(7.15,2.25)])}" fill="#FBE9E4" opacity="0.5"/>')
    o.append(f'<polygon points="{pts([iso(7.15,0.95), iso(9.75,0.95), iso(9.75,2.25), iso(7.15,2.25)])}" fill="none" stroke="#EFC3B4" stroke-width="2" stroke-dasharray="7 6"/>')
    o.append(chair(8.45, 0.75, 1.0, color="#F2B6AC"))
    o.append(desk(7.3, 1.1, 2.3, 1.0, h=48))
    o.append(phone(7.75, 1.3, base=55, s=1.0))
    o.append(papers(9.0, 1.35, 0.66, base=55))
    o.append(mug(9.2, 1.8, 0.7, base=55))
    o.append(figure(8.45, 2.55, 126, "red"))

    # ---------------- 보라색띠 연장맨 (right-middle station · 캐시업 연장작업)
    o.append(f'<polygon points="{pts([iso(6.9,3.95), iso(9.6,3.95), iso(9.6,5.35), iso(6.9,5.35)])}" fill="#F1EAFB" opacity="0.55"/>')
    o.append(f'<polygon points="{pts([iso(6.9,3.95), iso(9.6,3.95), iso(9.6,5.35), iso(6.9,5.35)])}" fill="none" stroke="#D6C3EF" stroke-width="2" stroke-dasharray="7 6"/>')
    o.append(chair(8.2, 3.95, 1.0, color="#CBB6EC"))
    o.append(desk(7.2, 4.3, 2.3, 1.0, h=48))
    o.append(laptop(7.55, 4.47, 1.0, screen="#3B2E56", accent="#D3BDFF", base=55))
    o.append(papers(8.8, 4.53, 0.7, base=55))
    o.append(mug(9.15, 4.95, 0.7, base=55))
    o.append(figure(8.3, 5.75, 126, "grape"))
    o.append(sign_card(9.45, 5.9, 0, "4/4", "연장작업", w=62))

    # ---------------- lounge & decor
    o.append(coffee_table(8.3, 7.6, 0.9))
    o.append(plant(0.35, 9.7, 0.78))
    o.append(plant(8.7, 4.2, 0.8))
    o.append(plant(4.35, 9.55, 0.75))
    o.append(plant(9.3, 9.0, 0.7))
    o.append(plant(0.45, 0.45, 0.6))
    o.append(plant(9.55, 0.45, 0.6))

    # badges
    bx, by = iso(1.9, 5.15)
    o.append(badge(bx, by - 132, "🥕", "당근맨", BAND["carrot"], w=116, img="assets/char-carrot-sm.webp"))
    bx, by = iso(4.9, 2.15)
    o.append(badge(bx, by - 132, "💰", "머니체크맨", BAND["coin"], w=132, img="assets/char-purple-sm.webp"))
    bx, by = iso(6.1, 7.2)
    o.append(badge(bx, by - 138, "🥔", "포테이토맨총괄", BAND["potato"], w=158, img="assets/char-blue-sm.webp"))
    bx, by = iso(1.75, 8.7)
    o.append(badge(bx, by - 140, "🐭", "신-스프린터사부", BAND["splinter"], w=170, img="assets/char-splinter-sm.webp"))
    bx, by = iso(8.45, 2.55)
    o.append(badge(bx, by - 134, "✂️", "라파엘로커팅맨", BAND["red"], w=186, img="assets/char-red-sm.webp"))
    bx, by = iso(8.3, 5.75)
    o.append(badge(bx + 56, by - 134, "🟣", "보라색띠 연장맨", BAND["grape"], w=164, img="assets/char-grape-sm.webp"))

    o.append('</svg>')
    return "".join(o)


if __name__ == "__main__":
    svg = build()
    with open("/workspace/tmp/scene.svg", "w") as f:
        f.write(svg)
    print("wrote", len(svg))
