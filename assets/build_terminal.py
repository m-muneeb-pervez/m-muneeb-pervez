"""Builds the terminal card in the README (terminal-light.svg and terminal-dark.svg).

Run: python3 assets/build_terminal.py
Needs fonttools and the JetBrains Mono font. Letters are drawn as outlines, because an image on
GitHub cannot load fonts. To change what the terminal says, edit LINES.
"""
import os
import re
import subprocess

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
LABEL = "Muneeb Pervez"
LINES = [
    ("Degree", "BS Computer Science, LUMS (class of 2027)"),
    ("Research", "Security, privacy, measurements"),
    ("Labs", "DAIS, ISPL"),
    ("Papers", "ICLR, ACM Web Conference, AAAI ICWSM"),
    ("Code", "Python, C++, C, Go, MATLAB"),
    ("Tools", "GDB, BurpSuite, Wireshark"),
]
THEMES = {
    "light": dict(bg="#fbfbfc", bar="#eef0f4", rule="#d5d9e1", ink="#15171c", muted="#5f6672", accent="#1d3f8f", alert="#e0412f", cyan="#0e8ea0"),
    "dark": dict(bg="#0f1115", bar="#181b22", rule="#2b2f38", ink="#e9ebef", muted="#a0a7b3", accent="#8eaaf2", alert="#ff6b5a", cyan="#3fd6e6"),
}
W, H, SIZE, STEP = 880, 376, 17, 27
COMMAND = "neofetch"
TYPED = 0.5 + 0.09 * len(COMMAND) + 0.3  # seconds until the output starts


def font(style):
    out = subprocess.run(["fc-match", "-f", "%{family}|%{file}", f"JetBrains Mono:style={style}"], capture_output=True, text=True).stdout
    family, path = out.split("|")
    assert "JetBrains Mono" in family, "install the JetBrains Mono font first"
    return TTFont(path)


class Type:
    """Draws text by reusing one outline per letter."""

    def __init__(self):
        self.fonts = {"r": font("Regular"), "b": font("Bold")}
        self.defs = {}

    def advance(self, size):
        f = self.fonts["r"]
        return f["hmtx"]["a"][0] * size / f["head"].unitsPerEm

    def __call__(self, text, x, y, cls, size=SIZE, weight="r"):
        f = self.fonts[weight]
        glyphs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
        uses = []
        for i, ch in enumerate(text):
            if ch == " ":
                continue
            ref = f"{weight}{ord(ch):x}"
            if ref not in self.defs:
                pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
                glyphs[cmap[ord(ch)]].draw(pen)
                self.defs[ref] = pen.getCommands()
            uses.append(f'<use href="#{ref}" x="{round(i * self.advance(size) / k)}"/>')
        return f'<g class="{cls}" transform="translate({x:.1f},{y}) scale({k:.5f},{-k:.5f})">{"".join(uses)}</g>'


# Everything rests in its final state, so a still or reduced-motion view shows the finished terminal.
CSS = """
.bg{fill:%(bg)s;stroke:%(rule)s}.bar{fill:%(bar)s}.rl{stroke:%(rule)s}
.ink{fill:%(ink)s}.mu{fill:%(muted)s}.ac{fill:%(accent)s}.al{fill:%(alert)s}.cy{fill:%(cyan)s}
.g-a{fill:%(accent)s}.g-r{fill:%(alert)s;opacity:.85}.g-c{fill:%(cyan)s;opacity:.85}.g-ln{fill:none;stroke:%(accent)s;stroke-width:.75}
@media (prefers-reduced-motion:no-preference){
.in{animation:in .01s linear backwards}.cur{animation:blink 1.1s steps(1,end) infinite}
.mark{animation:in .01s linear backwards}
.row{animation:7s steps(1,end) infinite}
.row-0,.row-3{animation-name:ta}.row-1,.row-4{animation-name:tb}.row-2,.row-5{animation-name:tc}}
@keyframes in{from{opacity:0}to{opacity:1}}
@keyframes blink{50%%{opacity:0}}
@keyframes ta{0%%{transform:translate(4.5px)}2%%{transform:translate(-3px)}4%%{transform:none}6%%{transform:translate(-2.5px)}8%%,100%%{transform:none}}
@keyframes tb{0%%{transform:translate(-5.5px)}3%%{transform:translate(3.5px)}5%%{transform:none}7%%{transform:translate(1.5px)}9%%,100%%{transform:none}}
@keyframes tc{0%%{transform:translate(2px)}1%%{transform:translate(6px)}3%%{transform:translate(-2.5px)}6%%,100%%{transform:none}}
"""


def build(theme):
    t = Type()
    adv = t.advance(SIZE)
    at = lambda s: f' style="animation-delay:{s:.2f}s"'
    show = lambda s, body: f'<g class="in"{at(s)}>{body}</g>'
    prompt = lambda y: t("muneeb@lums", 28, y, "ac", weight="b") + t(":", 28 + 11 * adv, y, "mu") + t("~", 28 + 12 * adv, y, "cy") + t("$", 28 + 13 * adv, y, "mu")
    out = [
        f'<rect class="bg" x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10"/>'
        f'<path class="bar" d="M1 36V11A10 10 0 0 1 11 1H{W - 11}A10 10 0 0 1 {W - 1} 11V36Z"/><path class="rl" d="M1 36.5H{W - 1}"/>'
        '<circle class="al" cx="22" cy="18.5" r="5.5"/><circle class="cy" cx="41" cy="18.5" r="5.5"/><circle class="ac" cx="60" cy="18.5" r="5.5"/>',
        t("~", (W - t.advance(13)) / 2, 23, "mu", 13),
        prompt(70),
    ]
    for i, ch in enumerate(COMMAND):
        out.append(show(0.5 + 0.09 * i, t(ch, 28 + (15 + i) * adv, 70, "ink")))
    with open(os.path.join(HERE, "logo.svg")) as f:
        logo = re.search(r"<svg[^>]*>(.*)</svg>", f.read(), re.S).group(1)
    # The mark's own glitch starts with it, so it tears into place and then twitches every 7 seconds.
    logo = re.sub(r'(<g class="row [^"]*")', rf'\1{at(TYPED)}', logo)
    out.append(f'<g class="mark"{at(TYPED)}><g transform="translate(34,96) scale(3.3)">{logo}</g></g>')
    x, y, when = 296, 112, TYPED + 0.25
    out.append(show(when, t(LABEL, x, y, "ink", 24, "b")))
    out.append(show(when + 0.07, f'<path class="rl" d="M{x} {y + 14.5}H{W - 34}"/>'))
    y += 42
    for i, (key, value) in enumerate(LINES):
        out.append(show(when + 0.14 + 0.08 * i, t(key, x, y, "ac", weight="b") + t(value, x + 10 * adv, y, "ink")))
        y += STEP
    end = when + 0.14 + 0.08 * len(LINES)
    out.append(show(end, "".join(f'<rect class="{c}" x="{x + 30 * i}" y="{y - 12}" width="30" height="13"/>' for i, c in enumerate(("ink", "mu", "ac", "cy", "al")))))
    out.append(show(end + 0.2, prompt(H - 20) + f'<rect class="ink cur" x="{28 + 15 * adv:.1f}" y="{H - 34}" width="{adv:.1f}" height="18"/>'))
    said = f"{LABEL}. " + ". ".join(f"{k}: {v}" for k, v in LINES) + "."
    defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in t.defs.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{said}">'
            f"<style>{CSS % THEMES[theme]}</style><defs>{defs}</defs>{''.join(out)}</svg>\n")


for theme in THEMES:
    with open(os.path.join(HERE, f"terminal-{theme}.svg"), "w") as f:
        f.write(build(theme))
    print(f"wrote terminal-{theme}.svg")
