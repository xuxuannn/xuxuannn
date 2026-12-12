"""Draws the little animated illustrations for the profile README.

Run:  python assets/src/draw.py      (needs: pip install fonttools brotli)

Every SVG has its own pastel background, so it reads well in both GitHub's
light and dark themes. Animations are plain CSS inside the SVG and stop for
people who prefer reduced motion.
"""
import base64
import io
import os
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
FONTS = {400: "Poppins-Regular.ttf", 600: "Poppins-SemiBold.ttf", 700: "Poppins-Bold.ttf"}

INK = "#4A3B45"
TEXT2 = "#7A6670"
PINK = "#EC6A95"
BLUSH = "#F7A1BC"
PAPER = "#FFF5F8"

# The four project kinds.
KINDS = [
    ("Web apps", "#FFDCE7", "#A8274F", "#FFC7D9"),
    ("Mobile", "#D8F1E3", "#146B43", "#BFE8D2"),
    ("Data & algorithms", "#E7DEFF", "#4F36A6", "#D9CCFF"),
    ("Desktop", "#FFEFC7", "#7A5608", "#FFE3A1"),
]

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.parts, self.css = [], [REDUCED]
        self.chars = {k: set() for k in FONTS}
        self.metrics = {k: TTFont(os.path.join(HERE, "fonts", f)) for k, f in FONTS.items()}

    def add(self, s):
        self.parts.append(s)

    def style(self, s):
        self.css.append(s)

    def width(self, s, size, wt=400):
        f = self.metrics[wt]
        cmap, hmtx = f.getBestCmap(), f["hmtx"]
        return sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in s) * size / f["head"].unitsPerEm

    def text(self, x, y, s, size, fill, wt=400, anchor="start", extra=""):
        self.chars[wt].update(s)
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{wt}" fill="{fill}" '
                 f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')

    def chip(self, x, y, s, bg, fg, size=13, h=28, padx=12):
        w = self.width(s, size, 600) + padx * 2
        self.add(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{bg}"/>')
        self.text(round(x + padx, 1), round(y + h / 2 + size * 0.36, 1), s, size, fg, 600)
        return w

    def fonts(self):
        out = []
        for wt, chars in self.chars.items():
            if not chars:
                continue
            o = subset.Options()
            o.flavor = "woff2"
            f = TTFont(os.path.join(HERE, "fonts", FONTS[wt]))
            sub = subset.Subsetter(o)
            sub.populate(text="".join(chars) + " ")
            sub.subset(f)
            f.flavor = "woff2"
            b = io.BytesIO()
            f.save(b)
            out.append(f"@font-face{{font-family:P;font-weight:{wt};src:url(data:font/woff2;base64,"
                       f"{base64.b64encode(b.getvalue()).decode()})}}")
        out.append("text{font-family:P,Poppins,'Segoe UI',Helvetica,Arial,sans-serif}")
        return "".join(out)

    def save(self, name):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title)}">'
               f'<title>{escape(self.title)}</title><style>{self.fonts()}{"".join(self.css)}</style>\n'
               + "\n".join(self.parts) + "\n</svg>")
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(svg)


def heart(x, y, s, fill, cls=""):
    return (f'<path class="{cls}" transform="translate({x} {y}) scale({s})" '
            f'd="M0 4C-6-2-12 0-12 5c0 5 7 9 12 13 5-4 12-8 12-13 0-5-6-7-12-1z" fill="{fill}"/>')


def sparkle(x, y, s, fill, cls):
    return (f'<path class="{cls}" style="transform-origin:{x}px {y}px" '
            f'd="M{x} {y-s}Q{x} {y} {x+s} {y}Q{x} {y} {x} {y+s}Q{x} {y} {x-s} {y}Q{x} {y} {x} {y-s}z" fill="{fill}"/>')




# --------------------------------------------------------------------- hero
CODE = [  # (indent, [(width, colour), ...]) -- abstract "syntax highlighted" code
    (0, [(46, PINK), (70, "#C9B8FF")]),
    (1, [(30, "#7FD1A8"), (90, "#E9D9E2")]),
    (1, [(56, "#FFC46B"), (40, PINK)]),
    (2, [(80, "#C9B8FF")]),
    (2, [(36, "#7FD1A8"), (54, "#E9D9E2"), (20, PINK)]),
    (1, [(24, PINK)]),
    (0, []),
    (0, [(60, "#FFC46B"), (44, "#C9B8FF")]),
    (1, [(96, "#E9D9E2")]),
    (1, [(40, "#7FD1A8"), (60, PINK)]),
    (2, [(70, "#C9B8FF")]),
    (0, [(24, PINK)]),
]


def code_block(x, y, lh=15):
    out = []
    for i, (ind, toks) in enumerate(CODE):
        cx = x + ind * 14
        yy = y + i * lh
        out.append(f'<text x="{x-18}" y="{yy+3.5}" font-size="9" fill="#D8BCC8">{i+1}</text>')
        for w, c in toks:
            out.append(f'<rect x="{cx}" y="{yy-3.5}" width="{w*.62:.1f}" height="7" rx="3.5" fill="{c}"/>')
            cx += w * .62 + 5
    return "".join(out), len(CODE) * lh


def hero():
    s = Svg(900, 300, "Hi, I'm Rachel. A cosy desk with code scrolling on the monitor.")
    s.add('<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
          '<stop offset="0" stop-color="#FFF1F5"/><stop offset="1" stop-color="#FFDCE7"/></linearGradient>'
          '<clipPath id="card"><rect width="900" height="300" rx="28"/></clipPath>'
          '<clipPath id="scr"><rect x="586" y="62" width="234" height="140" rx="8"/></clipPath></defs>')
    s.add('<rect width="900" height="300" rx="28" fill="url(#bg)"/><g clip-path="url(#card)">'
          '<circle cx="860" cy="30" r="96" fill="#FFC7D9" opacity=".45"/>'
          '<circle cx="410" cy="310" r="80" fill="#FFFFFF" opacity=".5"/></g>')

    s.text(56, 118, "Hi, I'm Rachel", 50, INK, 700)
    s.text(58, 152, "Lim Han Xuan", 18, PINK, 600)
    s.text(58, 180, "Computer Science student at Sunway University.", 16, TEXT2)
    s.text(58, 202, "Into AI and always curious about new tech.", 16, TEXT2)
    x = 56
    for label, bg, fg, _ in KINDS:
        x += s.chip(x, 228, label, bg, fg, size=12, h=26, padx=11) + 7

    s.style("@keyframes tw{0%,100%{transform:scale(.3);opacity:.2}50%{transform:scale(1);opacity:1}}"
            ".tw1{animation:tw 2.4s infinite}.tw2{animation:tw 2.4s .8s infinite}.tw3{animation:tw 2.4s 1.6s infinite}")
    s.add(sparkle(402, 70, 9, PINK, "tw1"))
    s.add(sparkle(470, 150, 6, "#C9B8FF", "tw2"))
    s.add(sparkle(850, 120, 7, "#FFD27A", "tw3"))

    # desk
    s.add('<rect x="470" y="248" width="410" height="14" rx="7" fill="#F2B6CA"/>')

    # monitor
    s.add(f'<rect x="574" y="50" width="258" height="166" rx="18" fill="{INK}"/>'
          f'<rect x="586" y="62" width="234" height="140" rx="8" fill="{PAPER}"/>'
          f'<rect x="690" y="216" width="26" height="22" fill="{INK}"/><rect x="664" y="236" width="78" height="12" rx="6" fill="{INK}"/>')
    # editor chrome
    s.add('<rect x="586" y="62" width="234" height="18" rx="8" fill="#FBE3EB"/><rect x="586" y="72" width="234" height="8" fill="#FBE3EB"/>')
    for i, c in enumerate(("#FF8FA8", "#FFC46B", "#7FD1A8")):
        s.add(f'<circle cx="{598+i*11}" cy="71" r="3.5" fill="{c}"/>')
    # scrolling code: two copies stacked, moved up by exactly one copy's height
    block, hgt = code_block(612, 96)
    s.style(f"@keyframes scroll{{0%{{transform:translateY(0)}}100%{{transform:translateY(-{hgt}px)}}}}"
            f".scroll{{animation:scroll 9s linear infinite}}")
    s.add(f'<g clip-path="url(#scr)"><g transform="translate(0 0)"><g class="scroll">{block}'
          f'<g transform="translate(0 {hgt})">{block}</g></g></g></g>')
    s.add('<rect x="586" y="62" width="234" height="18" rx="8" fill="#FBE3EB"/><rect x="586" y="72" width="234" height="8" fill="#FBE3EB"/>')
    for i, c in enumerate(("#FF8FA8", "#FFC46B", "#7FD1A8")):
        s.add(f'<circle cx="{598+i*11}" cy="71" r="3.5" fill="{c}"/>')
    s.style("@keyframes cur{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:cur 1s infinite}")
    s.add(f'<rect class="cur" x="700" y="186" width="3" height="11" rx="1.5" fill="{PINK}"/>')

    # keyboard with keys lighting up
    s.add('<rect x="520" y="234" width="120" height="14" rx="5" fill="#FFFFFF"/>')
    keys = []
    for i in range(9):
        d = (i * 7 % 9) * .22
        keys.append(f".k{i}{{animation:key 2s {d:.2f}s infinite}}")
        s.add(f'<rect class="k{i}" x="{526+i*12.4:.1f}" y="238" width="9" height="6" rx="2" fill="#F5D3DF"/>')
    s.style("@keyframes key{0%,8%{fill:" + PINK + "}12%,100%{fill:#F5D3DF}}" + "".join(keys))

    # plant
    s.style("@keyframes sway{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}"
            ".sway{animation:sway 3s ease-in-out infinite;transform-origin:500px 226px}")
    s.add('<g class="sway"><path d="M500 226c-4-18-18-24-26-22 4 10 14 20 26 22z" fill="#7FD1A8"/>'
          '<path d="M500 226c2-20 14-30 24-30-2 12-12 26-24 30z" fill="#9EE3BE"/>'
          '<path d="M500 226c-1-14 2-26 6-34 4 10 0 26-6 34z" fill="#5FBF8E"/></g>')
    s.add('<path d="M484 222h32l-4 26h-24z" fill="#FFFFFF"/><rect x="482" y="218" width="36" height="7" rx="3" fill="#FFE3EC"/>')

    # mug with steam
    s.add('<path d="M846 222h22v18a8 8 0 0 1-8 8h-6a8 8 0 0 1-8-8z" fill="#FFFFFF"/>'
          '<path d="M868 228h3a5 5 0 0 1 0 10h-3" stroke="#FFFFFF" stroke-width="3" fill="none"/>'
          f'<rect x="846" y="230" width="22" height="4" fill="{BLUSH}"/>')
    s.style("@keyframes st{0%{transform:translateY(6px);opacity:0}40%{opacity:.8}100%{transform:translateY(-14px);opacity:0}}"
            ".st1{animation:st 2.6s infinite}.st2{animation:st 2.6s 1.3s infinite}")
    s.add('<path class="st1" d="M853 214q-4-6 0-12t0-12" stroke="#E7B4C6" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    s.add('<path class="st2" d="M861 214q-4-6 0-12t0-12" stroke="#E7B4C6" stroke-width="2.5" fill="none" stroke-linecap="round"/>')

    # sticky note on the monitor
    s.add('<g transform="rotate(8 822 92)"><rect x="806" y="78" width="34" height="32" rx="3" fill="#FFE3A1"/>'
          '<path d="M812 90h20M812 98h14" stroke="#E0B85A" stroke-width="2.5" stroke-linecap="round"/></g>')
    s.save("hero-v4.svg")


# ------------------------------------------------------------------ divider
def divider():
    s = Svg(900, 64, "A paper plane flying along a dotted line")
    s.add('<line x1="20" y1="44" x2="880" y2="44" stroke="#F2B6CA" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>')
    s.style("@keyframes fly{0%{transform:translateX(-60px)}100%{transform:translateX(960px)}}"
            ".fly{animation:fly 12s linear infinite}"
            "@keyframes float{0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-8px) rotate(4deg)}}"
            ".float{animation:float 1.6s ease-in-out infinite}")
    s.add(f'<g class="fly"><g transform="translate(0 30)"><g class="float">'
          f'<path d="M-14 4L22-8 6 14z" fill="#FFFFFF" stroke="{PINK}" stroke-width="2" stroke-linejoin="round"/>'
          f'<path d="M22-8L2 6l4 8" fill="none" stroke="{PINK}" stroke-width="2" stroke-linejoin="round"/>'
          f'<path d="M-20 6h-14M-22 12h-8" stroke="{BLUSH}" stroke-width="2.5" stroke-linecap="round"/></g></g></g>')
    s.save("divider-plane.svg")


# ------------------------------------------------------------------ terminal
def terminal():
    s = Svg(260, 200, "A tiny terminal saying hello")
    s.add(f'<rect width="260" height="200" rx="22" fill="{INK}"/>'
          '<rect x="0" y="0" width="260" height="34" rx="22" fill="#5A4954"/><rect x="0" y="20" width="260" height="14" fill="#5A4954"/>')
    for i, c in enumerate(("#FF8FA8", "#FFC46B", "#7FD1A8")):
        s.add(f'<circle cx="{22+i*15}" cy="17" r="5" fill="{c}"/>')
    s.text(130, 22, "rachel@sunway ~", 11, "#D9C6D0", 400, "middle")
    lines = [("$ whoami", "#FFB3CB"), ("rachel (lim han xuan)", "#F3ECEF"),
             ("$ echo hello", "#FFB3CB"), ("hello! 你好! hai!", "#9EE3BE"), ("$ ", "#FFB3CB")]
    css = []
    for i, (t, c) in enumerate(lines):
        a = 4 + i * 12
        css.append(f"@keyframes l{i}{{0%,{a}%{{opacity:0}}{a+1}%,92%{{opacity:1}}100%{{opacity:0}}}}.l{i}{{animation:l{i} 8s infinite;opacity:0}}")
        s.text(20, 66 + i * 26, t, 13, c, 400, "start", f'class="l{i}"')
    s.style("".join(css))
    s.style("@keyframes cur{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:cur 1s infinite}")
    s.add(f'<rect class="cur" x="38" y="160" width="8" height="15" rx="2" fill="{PINK}"/>')
    s.save("terminal.svg")


# ------------------------------------------------------------------- footer
def footer():
    s = Svg(900, 160, "Keyboard keys spelling thanks")
    s.add('<rect width="900" height="160" rx="28" fill="#FFF1F5"/>')
    word = "THANKS!"
    colours = [KINDS[i % 4] for i in range(len(word))]
    w, gap = 64, 14
    x0 = 450 - (len(word) * w + (len(word) - 1) * gap) / 2
    s.style("@keyframes press{0%,30%,100%{transform:translateY(0)}10%{transform:translateY(6px)}}"
            + "".join(f".p{i}{{animation:press 2.8s {i*.18:.2f}s ease-in-out infinite}}" for i in range(len(word))))
    for i, ch in enumerate(word):
        _, bg, fg, _ = colours[i]
        x = x0 + i * (w + gap)
        s.add(f'<rect x="{x:.1f}" y="40" width="{w}" height="{w}" rx="16" fill="{fg}" opacity=".25"/>')
        s.add(f'<g class="p{i}"><rect x="{x:.1f}" y="32" width="{w}" height="{w}" rx="16" fill="{bg}"/>'
              f'<rect x="{x+8:.1f}" y="38" width="{w-16}" height="{w-22}" rx="11" fill="#FFFFFF" opacity=".45"/></g>')
        s.text(round(x + w / 2, 1), 76, ch, 26, fg, 700, "middle", f'class="p{i}"')
    s.text(450, 136, "for dropping by", 15, TEXT2, 400, "middle")
    s.save("footer-keys.svg")


if __name__ == "__main__":
    for old in ("mochi-wave.svg", "hero.svg", "divider.svg", "footer.svg", "hero-desk.svg", "hero-cs.svg"):
        if os.path.exists(os.path.join(OUT, old)):
            os.remove(os.path.join(OUT, old))
    hero()
    divider()
    terminal()
    footer()
    print("done")
