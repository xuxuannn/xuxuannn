"""Draws the little animated mochi illustrations for the profile README.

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

# The four project kinds. Each one also has its own mochi.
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


def mochi(body="#FFFFFF", cheek=BLUSH, bow=None, arm=None, eye_cls="eye", mouth=True):
    """A mochi centred on x=0 with its bottom at y=12. About 70 wide, 37 tall."""
    g = [f'<path d="M-34 0a34 25 0 0 1 68 0c0 9-15 12-34 12S-34 9-34 0z" fill="{body}"/>',
         '<path d="M-26 6c10 4 42 4 52 0" stroke="#000" stroke-opacity=".06" stroke-width="3" fill="none" stroke-linecap="round"/>']
    for dx in (-8, 8):
        g.append(f'<ellipse class="{eye_cls}" cx="{dx}" cy="-7" rx="2.6" ry="3.4" fill="{INK}" '
                 f'style="transform-origin:{dx}px -7px"/>')
    for dx in (-15, 15):
        g.append(f'<ellipse cx="{dx}" cy="-1" rx="4.4" ry="2.4" fill="{cheek}" opacity=".9"/>')
    if mouth:
        g.append(f'<path d="M-3 -2q3 3 6 0" stroke="{INK}" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
    if bow:
        g.append(f'<g transform="translate(14 -22) rotate(18)">'
                 f'<path d="M0 0l-9-6v12z M0 0l9-6v12z" fill="{bow}" stroke="{bow}" stroke-width="3" stroke-linejoin="round"/>'
                 f'<circle r="3" fill="{bow}"/><circle r="1.4" fill="#fff" opacity=".6"/></g>')
    if arm:
        g.append(arm)
    return "".join(g)


def heart(x, y, s, fill, cls=""):
    return (f'<path class="{cls}" transform="translate({x} {y}) scale({s})" '
            f'd="M0 4C-6-2-12 0-12 5c0 5 7 9 12 13 5-4 12-8 12-13 0-5-6-7-12-1z" fill="{fill}"/>')


def sparkle(x, y, s, fill, cls):
    return (f'<path class="{cls}" style="transform-origin:{x}px {y}px" '
            f'd="M{x} {y-s}Q{x} {y} {x+s} {y}Q{x} {y} {x} {y+s}Q{x} {y} {x-s} {y}Q{x} {y} {x} {y-s}z" fill="{fill}"/>')


BLINK = "@keyframes blink{0%,90%,100%{transform:scaleY(1)}94%{transform:scaleY(.1)}}.eye{animation:blink 4.5s infinite}"


# --------------------------------------------------------------------- hero
def hero():
    s = Svg(900, 300, "Hi, I'm Rachel. A mochi typing at a desk.")
    s.add('<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
          '<stop offset="0" stop-color="#FFF1F5"/><stop offset="1" stop-color="#FFDCE7"/></linearGradient>'
          '<clipPath id="card"><rect width="900" height="300" rx="28"/></clipPath></defs>')
    s.add('<rect width="900" height="300" rx="28" fill="url(#bg)"/><g clip-path="url(#card)">')

    # soft background blobs and a window with a little moon
    s.add('<circle cx="840" cy="40" r="90" fill="#FFC7D9" opacity=".45"/>')
    s.add('<circle cx="430" cy="300" r="70" fill="#FFFFFF" opacity=".5"/></g>')
    s.add('<rect x="478" y="44" width="88" height="76" rx="14" fill="#FFFFFF" opacity=".8"/>'
          '<path d="M522 44v76M478 82h88" stroke="#FFDCE7" stroke-width="4"/>'
          '<circle cx="545" cy="64" r="9" fill="#FFE3A1"/><circle cx="549" cy="61" r="8" fill="#FFFFFF"/>')

    # text side
    s.text(56, 118, "Hi, I'm Rachel", 50, INK, 700)
    s.text(58, 152, "Lim Han Xuan", 18, PINK, 600)
    s.text(58, 180, "Student developer from Malaysia,", 16, TEXT2)
    s.text(58, 202, "usually making something soft and pink.", 16, TEXT2)
    x = 56
    for label, bg, fg, _ in KINDS:
        x += s.chip(x, 228, label, bg, fg, size=12, h=26, padx=11) + 7

    # sparkles
    s.style("@keyframes tw{0%,100%{transform:scale(.3);opacity:.2}50%{transform:scale(1);opacity:1}}"
            ".tw1{animation:tw 2.4s infinite}.tw2{animation:tw 2.4s .8s infinite}.tw3{animation:tw 2.4s 1.6s infinite}")
    s.add(sparkle(402, 70, 9, PINK, "tw1"))
    s.add(sparkle(440, 196, 6, "#C9B8FF", "tw2"))
    s.add(sparkle(612, 34, 7, "#FFD27A", "tw3"))

    # desk
    s.add('<rect x="470" y="240" width="410" height="14" rx="7" fill="#F2B6CA"/>'
          '<rect x="500" y="254" width="10" height="46" fill="#F2B6CA"/><rect x="840" y="254" width="10" height="46" fill="#F2B6CA"/>')

    # monitor with code that types itself
    s.add(f'<rect x="640" y="78" width="200" height="132" rx="16" fill="{INK}"/>'
          f'<rect x="650" y="88" width="180" height="104" rx="9" fill="{PAPER}"/>'
          f'<rect x="728" y="210" width="24" height="20" fill="{INK}"/><rect x="706" y="228" width="68" height="12" rx="6" fill="{INK}"/>')
    rows = [(664, 104, 70, PINK, 0), (676, 122, 110, "#C9B8FF", .5), (676, 140, 84, "#7FD1A8", 1.0),
            (688, 158, 120, "#FFC46B", 1.5), (664, 176, 50, PINK, 2.0)]
    kf = []
    for i, (x0, y0, w, c, d) in enumerate(rows):
        a, b = 6 + i * 9, 14 + i * 9
        kf.append(f"@keyframes c{i}{{0%,{a}%{{transform:scaleX(0)}}{b}%,88%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
                  f".c{i}{{transform-origin:{x0}px {y0}px;animation:c{i} 7s infinite}}")
        s.add(f'<rect class="c{i}" x="{x0}" y="{y0-5}" width="{w}" height="10" rx="5" fill="{c}"/>')
    s.style("".join(kf))
    s.style("@keyframes cur{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:cur 1s infinite}")
    s.add(f'<rect class="cur" x="720" y="171" width="3" height="11" rx="1.5" fill="{INK}"/>')

    # cup with steam
    s.add('<path d="M858 214h20v18a8 8 0 0 1-8 8h-4a8 8 0 0 1-8-8z" fill="#FFFFFF"/>'
          '<path d="M878 220h3a5 5 0 0 1 0 10h-3" stroke="#FFFFFF" stroke-width="3" fill="none"/>'
          f'<rect x="858" y="222" width="20" height="4" fill="{BLUSH}"/>')
    s.style("@keyframes st{0%{transform:translateY(6px);opacity:0}40%{opacity:.8}100%{transform:translateY(-14px);opacity:0}}"
            ".st1{animation:st 2.6s infinite}.st2{animation:st 2.6s 1.3s infinite}")
    s.add('<path class="st1" d="M864 206q-4-6 0-12t0-12" stroke="#E7B4C6" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    s.add('<path class="st2" d="M872 206q-4-6 0-12t0-12" stroke="#E7B4C6" stroke-width="2.5" fill="none" stroke-linecap="round"/>')

    # mochi with a bow, bobbing while it types
    s.style(BLINK)
    s.style("@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}.bob{animation:bob .9s ease-in-out infinite}"
            "@keyframes tapL{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}"
            ".tapL{animation:tapL .3s infinite}.tapR{animation:tapL .3s .15s infinite}")
    s.add('<ellipse cx="580" cy="242" rx="62" ry="6" fill="#E7A3BB" opacity=".5"/>')
    s.add(f'<g transform="translate(580 214) scale(1.9)"><g class="bob">{mochi(bow=PINK)}</g></g>')
    # keyboard + little hands
    s.add(f'<rect x="580" y="228" width="96" height="14" rx="5" fill="#FFFFFF"/>')
    for i in range(7):
        s.add(f'<rect x="{586+i*12.5:.1f}" y="232" width="9" height="6" rx="2" fill="#F5D3DF"/>')
    s.add(f'<ellipse class="tapL" cx="600" cy="230" rx="8" ry="5" fill="#FFFFFF" stroke="#F3D6E0"/>'
          f'<ellipse class="tapR" cx="626" cy="230" rx="8" ry="5" fill="#FFFFFF" stroke="#F3D6E0"/>')

    # hearts floating up from the mochi
    s.style("@keyframes up{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-70px);opacity:0}}"
            ".h1{animation:up 3.6s infinite}.h2{animation:up 3.6s 1.2s infinite}.h3{animation:up 3.6s 2.4s infinite}")
    s.add(heart(548, 160, .6, PINK, "h1"))
    s.add(heart(612, 150, .45, "#C9B8FF", "h2"))
    s.add(heart(530, 140, .4, "#FFB3CB", "h3"))
    s.save("hero.svg")


# ------------------------------------------------------------------ divider
def divider():
    s = Svg(900, 64, "A tiny mochi hopping along")
    s.add('<line x1="20" y1="52" x2="880" y2="52" stroke="#F2B6CA" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>')
    s.style("@keyframes walk{0%{transform:translateX(-60px)}100%{transform:translateX(960px)}}"
            ".walk{animation:walk 14s linear infinite}"
            "@keyframes hop{0%,100%{transform:translateY(0) scale(1.08,.92)}15%{transform:translateY(0) scale(1)}"
            "50%{transform:translateY(-14px) scale(.96,1.04)}85%{transform:translateY(0) scale(1)}}"
            ".hop{animation:hop .7s ease-in-out infinite;transform-origin:0 12px}")
    s.style(BLINK)
    s.add(f'<g class="walk"><g transform="translate(0 44) scale(.62)"><g class="hop">{mochi(body="#FFC7D9", cheek=PINK, bow=PINK)}</g></g></g>')
    s.save("divider.svg")


# ------------------------------------------------------------------- waving
def wave():
    s = Svg(240, 220, "A mochi waving hello")
    s.add(f'<rect width="240" height="220" rx="28" fill="#FFEAF1"/>')
    s.add('<circle cx="200" cy="40" r="46" fill="#FFDCE7"/>')
    # speech bubble that changes greeting
    s.add(f'<rect x="96" y="26" width="116" height="44" rx="22" fill="#FFFFFF"/>'
          f'<path d="M118 66l-8 14 20-12z" fill="#FFFFFF"/>')
    s.style("@keyframes g{0%,30%{opacity:1}34%,100%{opacity:0}}"
            ".g1{animation:g 6s infinite}.g2{animation:g 6s 2s infinite;opacity:0}.g3{animation:g 6s 4s infinite;opacity:0}")
    s.text(154, 54, "hello!", 16, PINK, 600, "middle", 'class="g1"')
    s.text(154, 54, "你好!", 16, PINK, 600, "middle", 'class="g2"')
    s.text(154, 54, "hai!", 16, PINK, 600, "middle", 'class="g3"')
    s.style(BLINK)
    s.style("@keyframes wv{0%,100%{transform:rotate(-10deg)}50%{transform:rotate(28deg)}}"
            ".arm{animation:wv .8s ease-in-out infinite;transform-origin:25px -1px}"
            "@keyframes sq{0%,100%{transform:scale(1,1)}50%{transform:scale(1.03,.97)}}.sq{animation:sq 1.6s ease-in-out infinite;transform-origin:0 12px}")
    arm = '<ellipse class="arm" cx="31" cy="-4" rx="8" ry="5" fill="#FFFFFF" stroke="#F3D6E0" stroke-width="1"/>'
    s.add('<ellipse cx="100" cy="186" rx="64" ry="7" fill="#F5C1D3" opacity=".6"/>')
    s.add(f'<g transform="translate(100 160) scale(1.85)"><g class="sq">{mochi(bow=PINK, arm=arm)}</g></g>')
    s.save("mochi-wave.svg")


# ------------------------------------------------------------------- footer
def footer():
    s = Svg(900, 170, "Four mochis saying thanks for visiting")
    s.add('<rect width="900" height="170" rx="28" fill="#FFF1F5"/>')
    s.text(450, 44, "Thanks for dropping by!", 22, INK, 700, "middle")
    s.style(BLINK)
    s.style("@keyframes jump{0%,60%,100%{transform:translateY(0) scale(1)}10%{transform:translateY(0) scale(1.1,.9)}"
            "30%{transform:translateY(-26px) scale(.95,1.05)}50%{transform:translateY(0) scale(1.06,.94)}}"
            + "".join(f".j{i}{{animation:jump 2.4s {i*.2:.1f}s ease-in-out infinite;transform-origin:0 12px}}" for i in range(4)))
    for i, (label, bg, fg, body) in enumerate(KINDS):
        cx = 228 + i * 148
        s.add(f'<ellipse cx="{cx}" cy="140" rx="44" ry="5" fill="{bg}"/>')
        s.add(f'<g transform="translate({cx} 118) scale(1.35)"><g class="j{i}">'
              f'{mochi(body=body, cheek="#FFFFFF" if i else PINK, bow=PINK if i == 0 else None)}</g></g>')
        s.text(cx, 162, label, 11, fg, 600, "middle")
    s.save("footer.svg")


if __name__ == "__main__":
    hero()
    divider()
    wave()
    footer()
    print("done")
