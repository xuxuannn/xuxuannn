"""Builds the SVG cards used in the profile README.

Run from anywhere:  python assets/src/build.py
Needs: pip install fonttools brotli

Every card is written twice (light + dark) using the same colour tokens as
Memochi, and Poppins is subset + embedded so the text looks the same on
every device.
"""
import base64
import io
import os
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, "fonts")

THEMES = {
    "light": dict(
        bg="#F5EFEF", card="#FFFFFF", line="#ECEAE5", chip="#F2F1EE",
        text="#2B2428", text2="#75736E", ink="#4A3B45", accent="#EC6A95",
        mochi="#F5A3BE", face="#FFFFFF", eye="#4A3B45", cheek="#EC6A95",
    ),
    "dark": dict(
        bg="#1B1719", card="#262124", line="#3A3336", chip="#322B2F",
        text="#F3ECEF", text2="#B3AAAE", ink="#E9D9E2", accent="#F07CA2",
        mochi="#B8607E", face="#F7EEF2", eye="#4A3B45", cheek="#F07CA2",
    ),
}

# One colour per kind of project. The header chips double as the legend.
KINDS = {
    "web":     dict(label="Web apps",        light=("#FFDCE7", "#A8274F"), dark=("#4A2533", "#FFB3CB")),
    "mobile":  dict(label="Mobile",          light=("#D8F1E3", "#146B43"), dark=("#1E3A2C", "#9EE3BE")),
    "data":    dict(label="Data & algorithms", light=("#E7DEFF", "#4F36A6"), dark=("#2E2650", "#C9B8FF")),
    "desktop": dict(label="Desktop",         light=("#FFEFC7", "#7A5608"), dark=("#3D3015", "#F5D27A")),
    "tools":   dict(label="Design & tools",  light=("#ECE8E3", "#4A443E"), dark=("#35302C", "#D9D2CA")),
}

WEIGHTS = {400: "Poppins-Regular.ttf", 600: "Poppins-SemiBold.ttf", 700: "Poppins-Bold.ttf"}


# ---------------------------------------------------------------- helpers
class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []
        self.chars = {400: set(), 600: set(), 700: set()}
        self._metrics = {wt: TTFont(os.path.join(FONTS, f)) for wt, f in WEIGHTS.items()}

    def add(self, s):
        self.parts.append(s)

    def width(self, s, size, weight=400):
        f = self._metrics[weight]
        cmap = f.getBestCmap()
        hmtx = f["hmtx"]
        upm = f["head"].unitsPerEm
        return sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in s) * size / upm

    def text(self, x, y, s, size, fill, weight=400, anchor="start"):
        self.chars[weight].update(s)
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'
        )

    def chip(self, x, y, s, bg, fg, size=13, weight=600, padx=12, h=28):
        w = self.width(s, size, weight) + padx * 2
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{bg}"/>')
        self.text(x + padx, y + h / 2 + size * 0.36, s, size, fg, weight)
        return w

    def font_css(self):
        css = []
        for wt, chars in self.chars.items():
            if not chars:
                continue
            opts = subset.Options()
            opts.flavor = "woff2"
            opts.layout_features = ["kern", "liga"]
            f = TTFont(os.path.join(FONTS, WEIGHTS[wt]))
            sub = subset.Subsetter(opts)
            sub.populate(text="".join(chars) + " ")
            sub.subset(f)
            buf = io.BytesIO()
            f.flavor = "woff2"
            f.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            css.append(
                f"@font-face{{font-family:'P';font-weight:{wt};"
                f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
            )
        css.append("text{font-family:'P','Poppins','Segoe UI',Helvetica,Arial,sans-serif;}")
        return "".join(css)

    def save(self, name, title, extra_css=""):
        body = "\n".join(self.parts)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(title)}">'
            f"<title>{escape(title)}</title><style>{self.font_css()}{extra_css}</style>\n{body}\n</svg>"
        )
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(svg)


def mochi(s, cx, base, scale, t, blink=False):
    """The Memochi mascot: a soft mochi with blush cheeks."""
    k = scale
    s.add(
        f'<path d="M{cx-34*k:.1f} {base:.1f}a{34*k:.1f} {25*k:.1f} 0 0 1 {68*k:.1f} 0'
        f'c0 {9*k:.1f}-{15*k:.1f} {12*k:.1f}-{34*k:.1f} {12*k:.1f}S{cx-34*k:.1f} {base+9*k:.1f} {cx-34*k:.1f} {base:.1f}z" '
        f'fill="{t["face"]}"/>'
    )
    cls = ' class="eye"' if blink else ""
    for dx in (-8, 8):
        s.add(
            f'<ellipse{cls} cx="{cx+dx*k:.1f}" cy="{base-8*k:.1f}" rx="{2.6*k:.1f}" ry="{3.4*k:.1f}" '
            f'fill="{t["eye"]}" style="transform-origin:{cx+dx*k:.1f}px {base-8*k:.1f}px"/>'
        )
    for dx in (-14, 14):
        s.add(f'<ellipse cx="{cx+dx*k:.1f}" cy="{base-2*k:.1f}" rx="{4*k:.1f}" ry="{2.2*k:.1f}" fill="{t["cheek"]}" opacity=".85"/>')


BLINK_CSS = (
    "@keyframes b{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
    ".eye{animation:b 5s infinite}"
    "@media (prefers-reduced-motion:reduce){.eye{animation:none}}"
)


# ---------------------------------------------------------------- header
def header(theme):
    t = THEMES[theme]
    s = Svg(900, 300)
    s.add(f'<rect width="900" height="300" rx="28" fill="{t["bg"]}"/>')
    # big mochi tile on the right
    s.add(f'<rect x="640" y="40" width="220" height="220" rx="48" fill="{t["mochi"]}"/>')
    mochi(s, 750, 188, 2.6, t, blink=True)

    s.text(56, 120, "Hi, I'm Rachel", 54, t["text"], 700)
    s.text(58, 160, "Lim Han Xuan, student developer at Sunway University, Malaysia.", 17, t["text2"])
    s.text(58, 186, "I make soft, friendly apps that are easy to live with.", 17, t["text2"])

    x = 56
    for key in ("web", "mobile", "data", "desktop"):
        bg, fg = KINDS[key][theme]
        x += s.chip(x, 222, KINDS[key]["label"], bg, fg) + 8
    s.save(f"header-{theme}.svg", "Hi, I'm Rachel (Lim Han Xuan)", BLINK_CSS)


# ---------------------------------------------------------------- cards
def featured(theme):
    t = THEMES[theme]
    bg, fg = KINDS["web"][theme]
    s = Svg(900, 250)
    s.add(f'<rect x=".5" y=".5" width="899" height="249" rx="24" fill="{t["card"]}" stroke="{t["line"]}"/>')
    s.add(f'<rect x="32" y="32" width="96" height="96" rx="24" fill="{t["mochi"]}"/>')
    mochi(s, 80, 92, 1.1, t)

    s.text(152, 66, "Memochi", 30, t["text"], 700)
    w = s.width("Memochi", 30, 700)
    s.chip(152 + w + 14, 44, "Web app", bg, fg, size=12, h=26)
    s.text(152, 98, "My own pocket workspace, installed on my iPhone home screen.", 15, t["text2"])
    s.text(152, 122, "Budget, calendar and to-dos in one place, with AI quick capture", 15, t["text2"])
    s.text(152, 146, "that turns a typed note into the right entry.", 15, t["text2"])

    x = 152
    for f in ("Budget & accounts", "Calendar heatmap", "To-dos", "AI quick capture", "Push reminders"):
        x += s.chip(x, 172, f, bg, fg, size=12, h=26) + 6
    x = 152
    for tech in ("React", "TypeScript", "Supabase", "Claude API", "Vitest"):
        x += s.chip(x, 206, tech, t["chip"], t["text2"], size=12, weight=400, h=24) + 6
    s.save(f"card-memochi-{theme}.svg", "Memochi: personal workspace PWA")


PROJECTS = [
    ("commission", "web", "Commission Sales System",
     ["Final-year project for property sales teams:", "cases, staff, commissions and PDF forms."],
     ["React", "Express", "MongoDB"]),
    ("healio", "desktop", "Healio",
     ["Wellbeing tracker with habits, reminders,", "mood check-ins and achievement badges."],
     ["Scala 3", "JavaFX", "Derby"]),
    ("shopper", "data", "Shopper Revenue Prediction",
     ["Predicts whether an online session buys,", "comparing five classification models."],
     ["Python", "scikit-learn", "Power BI"]),
    ("astar", "data", "A* House Tour Planner",
     ["Finds the fastest route through six houses", "and reports fuel use and CO2 per trip."],
     ["Python", "A* search", "Matplotlib"]),
    ("careercrafters", "web", "CareerCrafters",
     ["Portfolio site where users publish a career", "profile and recruiters search for them."],
     ["PHP", "MySQL", "JavaScript"]),
    ("android", "mobile", "Android mini apps",
     ["A to-do list with categories and status,", "plus a quick BMI calculator."],
     ["Java", "Android SDK", "Material"]),
]


def small(theme, slug, kind, title, desc, tech):
    t = THEMES[theme]
    bg, fg = KINDS[kind][theme]
    s = Svg(440, 200)
    s.add(f'<rect x=".5" y=".5" width="439" height="199" rx="20" fill="{t["card"]}" stroke="{t["line"]}"/>')
    s.add(f'<rect x="24" y="26" width="6" height="28" rx="3" fill="{fg}"/>')
    s.text(42, 48, title, 20, t["text"], 600)
    s.chip(24, 68, KINDS[kind]["label"], bg, fg, size=11, h=24, padx=10)
    for i, line in enumerate(desc):
        s.text(24, 120 + i * 21, line, 13.5, t["text2"])
    x = 24
    for tag in tech:
        x += s.chip(x, 156, tag, t["chip"], t["text2"], size=11.5, weight=400, h=24, padx=10) + 6
    s.save(f"card-{slug}-{theme}.svg", f"{title}: {' '.join(desc)}")


# ---------------------------------------------------------------- toolbox
TOOLBOX = [
    ("web", ["React", "TypeScript", "Vite", "Node.js", "Express", "MongoDB", "Supabase", "PHP", "MySQL"]),
    ("mobile", ["Java", "Android Studio", "PWA"]),
    ("data", ["Python", "pandas", "scikit-learn", "Jupyter", "Power BI"]),
    ("desktop", ["Scala", "JavaFX", "ScalaFX", "Apache Derby"]),
    ("tools", ["Figma", "Git", "VS Code", "Vitest"]),
]


def toolbox(theme):
    t = THEMES[theme]
    row_h = 44
    s = Svg(900, 40 + row_h * len(TOOLBOX))
    s.add(f'<rect x=".5" y=".5" width="899" height="{s.h-1}" rx="24" fill="{t["card"]}" stroke="{t["line"]}"/>')
    for i, (kind, items) in enumerate(TOOLBOX):
        bg, fg = KINDS[kind][theme]
        y = 26 + i * row_h
        s.chip(28, y, KINDS[kind]["label"], bg, fg, size=12)
        x = 200
        for it in items:
            x += s.chip(x, y, it, t["chip"], t["text"], size=12.5, weight=400) + 6
    s.save(f"toolbox-{theme}.svg", "Toolbox: " + ", ".join(sum((i for _, i in TOOLBOX), [])))


if __name__ == "__main__":
    for th in THEMES:
        header(th)
        featured(th)
        for p in PROJECTS:
            small(th, *p)
        toolbox(th)
    print("built", len(os.listdir(OUT)) - 1, "files")
