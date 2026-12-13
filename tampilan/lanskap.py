"""Ilustrasi lanskap gunung api (SVG) untuk banner dan footer."""

_BINTANG = [(60, 40), (140, 90), (230, 30), (310, 70), (400, 25), (470, 95), (540, 45), (610, 80),
            (690, 30), (760, 60), (850, 22), (940, 50), (1030, 28), (1110, 70), (1170, 35),
            (90, 130), (270, 120), (500, 130), (660, 120)]


def hero_svg():
    bintang = "".join(
        f'<circle cx="{x}" cy="{y}" r="{1.2 + (i % 3) * 0.5}" fill="#fff" opacity="{0.45 + (i % 4) * 0.12:.2f}"/>'
        for i, (x, y) in enumerate(_BINTANG)
    )
    return f"""
<svg class="lanskap" viewBox="0 0 1200 420" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="langit" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#0a1633"/><stop offset=".38" stop-color="#2d2a63"/>
<stop offset=".7" stop-color="#d4624a"/><stop offset="1" stop-color="#ffc47a"/></linearGradient>
<radialGradient id="kawah" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd27a"/>
<stop offset=".45" stop-color="#ff7a2f" stop-opacity=".85"/><stop offset="1" stop-color="#ff7a2f" stop-opacity="0"/></radialGradient>
<filter id="kabur"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="kabur2"><feGaussianBlur stdDeviation="2.2"/></filter>
</defs>
<rect width="1200" height="420" fill="url(#langit)"/>
{bintang}
<circle cx="300" cy="352" r="120" fill="#ffd9a0" opacity=".5" filter="url(#kabur)"/>
<polygon points="0,360 80,300 170,335 270,265 360,330 450,290 560,345 640,320 700,420 0,420" fill="#6a4f8e" opacity=".55"/>
<polygon points="520,420 700,300 790,235 860,215 905,213 950,222 1030,262 1130,330 1200,380 1200,420" fill="#241d46"/>
<polygon points="820,232 860,215 905,213 950,226 930,246 905,238 880,250 850,240" fill="#3a2f66"/>
<ellipse cx="900" cy="212" rx="46" ry="14" fill="url(#kawah)"/>
<g stroke="#ff7a2f" stroke-linecap="round" fill="none" filter="url(#kabur2)" opacity=".9">
<path d="M890 218 L868 262 L856 320" stroke-width="3.5"/><path d="M912 220 L930 272 L938 335" stroke-width="3"/>
<path d="M900 218 L896 280 L902 350" stroke-width="2.5"/></g>
<g filter="url(#kabur)">
<ellipse cx="905" cy="176" rx="34" ry="30" fill="#7f7699" opacity=".8"/>
<ellipse cx="930" cy="132" rx="46" ry="36" fill="#a79fba" opacity=".75"/>
<ellipse cx="978" cy="98" rx="62" ry="38" fill="#cfc8dd" opacity=".7"/>
<ellipse cx="1052" cy="74" rx="84" ry="36" fill="#e6e0ee" opacity=".6"/>
<ellipse cx="1140" cy="58" rx="100" ry="30" fill="#f4eff7" opacity=".5"/></g>
<polygon points="0,420 0,350 110,322 230,352 370,318 520,360 650,345 740,420" fill="#17133a"/>
<polygon points="0,420 0,385 140,368 300,392 470,372 620,398 760,420" fill="#0d0b25"/>
<polygon points="1200,420 1200,372 1080,360 960,388 860,372 800,420" fill="#0d0b25"/>
<g fill="#080719"><polygon points="40,400 56,350 72,400"/><polygon points="64,404 84,342 104,404"/>
<polygon points="110,402 124,360 138,402"/><polygon points="1090,402 1106,352 1122,402"/>
<polygon points="1120,406 1142,340 1164,406"/><polygon points="1160,402 1174,364 1188,402"/></g>
<g stroke="#fff" stroke-width="1.8" fill="none" opacity=".75" stroke-linecap="round">
<path d="M610 140 q8 -9 16 0 q8 -9 16 0"/><path d="M650 112 q6 -7 12 0 q6 -7 12 0"/><path d="M585 100 q5 -6 10 0 q5 -6 10 0"/></g>
</svg>"""


def footer_svg():
    return """<svg viewBox="0 0 1200 80" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" class="footer-gunung">
<polygon points="0,80 0,48 120,24 220,52 340,10 470,56 590,30 720,60 850,18 980,52 1100,28 1200,54 1200,80" fill="#173a4d"/>
<polygon points="0,80 0,62 160,42 300,64 450,36 600,66 760,44 920,68 1080,46 1200,62 1200,80" fill="#0e2a3a"/></svg>"""


GELOMBANG = """<svg class="gelombang" viewBox="0 0 1200 90" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
<path d="M0,50 C150,95 300,10 480,40 C660,72 760,95 940,52 C1060,24 1140,38 1200,58 L1200,90 L0,90 Z" fill="#fbf8f3"/></svg>"""
