"""Shared look for every graphic in the profile: colors, type and small SVG helpers."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FONTS = Path(__file__).resolve().parent / "fonts"
# Change the colors here and every graphic follows: a1 to a2 is the bar gradient, hot is for text.
THEMES = {
    "dark": dict(p1="#0d1218", p2="#0b0f14", line="#262d36", ink="#e6edf3", sub="#8b949e", soft="#1c252d",
                 a1="#0f9f92", a2="#2dd4bf", hot="#2dd4bf", sky="#38bdf8", ok="#3fb950", glow=0.24, glow2=0.17, dots=0.13, on="#04211d"),
    "light": dict(p1="#ffffff", p2="#ffffff", line="#d0d7de", ink="#1f2328", sub="#59636e", soft="#e6ecef",
                  a1="#0f766e", a2="#14a89a", hot="#0f766e", sky="#0369a1", ok="#1a7f37", glow=0.13, glow2=0.09, dots=0.16, on="#ffffff"),
}
ACCENT = "url(#a)"
SANS = "Grotesk, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "TermMono, ui-monospace, Menlo, Consolas, monospace"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def text(x, y, s, size, fill, head=False, end=False, mid=False, mono=False, extra=""):
    a = ' text-anchor="end"' if end else ' text-anchor="middle"' if mid else ""
    fam, w = (MONO, 400) if mono else (SANS, 700 if head else 500)
    return (f'<text x="{x:.1f}" y="{y:.1f}"{a} font-family="{fam}" font-weight="{w}" font-size="{size}" '
            f'fill="{fill}"{extra}>{esc(s)}</text>')


def rect(x, y, w, h, fill, stroke="none", rx=0, sw=1, extra=""):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{extra}/>')


def rule(x1, y, x2, color, w=1):
    return f'<path d="M{x1:.1f} {y:.1f}H{x2:.1f}" stroke="{color}" stroke-width="{w}"/>'


def prompt(x, y, cmd, t, size=16, typed=False):
    """A command line. With typed=True it writes itself once."""
    w = len(cmd) * size * 0.6
    clip = (f'<clipPath id="ty"><rect class="ty" x="{x + 24}" y="{y - size}" width="{w + 2:.0f}" height="{size * 1.5}"/></clipPath>'
            if typed else "")
    return clip + text(x, y, "❯", size, t["hot"], mono=True) + text(x + 24, y, cmd, size, t["ink"], mono=True, extra=' clip-path="url(#ty)"' if typed else "")


def svg(w, h, label, body, t, title, foot, shift=0):
    """A terminal window: title bar on top, status bar below. foot is (tag, left text, right text)."""
    faces = "".join(
        f"@font-face{{font-family:{fam};font-weight:{wt};src:url(data:font/woff2;base64,"
        f"{base64.b64encode((FONTS / f).read_bytes()).decode()}) format('woff2');font-display:swap}}"
        for fam, wt, f in [("TermMono", 400, "mono-400.woff2"), ("Grotesk", 500, "grotesk-500.woff2"), ("Grotesk", 700, "grotesk-700.woff2")])
    css = ("@keyframes ty{from{transform:scaleX(0)}}.ty{transform-box:fill-box;transform-origin:left;animation:ty 1s steps(12) .3s backwards}"
           "@keyframes bl{50%{opacity:0}}.bl{animation:bl 1.1s step-end infinite}"
           "@keyframes br{50%{opacity:.55}}.br{animation:br 7s ease-in-out infinite}"
           "@keyframes fl{to{stroke-dashoffset:-32}}.fl{animation:fl 1.6s linear infinite}"
           "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    defs = (f'<defs><linearGradient id="a"><stop stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}"/></linearGradient>'
            f'<linearGradient id="n"><stop stop-color="{t["ink"]}"/><stop offset=".5" stop-color="{t["ink"]}"/><stop offset="1" stop-color="{t["hot"]}"/></linearGradient>'
            f'<pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1" fill="{t["sub"]}" fill-opacity="{t["dots"]}"/></pattern>'
            f'<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{t["a2"]}"/><stop offset="1" stop-color="{t["a1"]}" stop-opacity=".55"/></linearGradient>'
            f'<linearGradient id="p" x1="0" y1="0" x2=".4" y2="1"><stop stop-color="{t["p1"]}"/><stop offset="1" stop-color="{t["p2"]}"/></linearGradient>'
            f'<linearGradient id="e" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t["a2"]}" stop-opacity=".75"/><stop offset=".35" stop-color="{t["line"]}"/><stop offset="1" stop-color="{t["line"]}"/></linearGradient>'
            f'<radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{w * .06:.0f}" cy="0" r="{max(w * .55, 330):.0f}"><stop stop-color="{t["a1"]}" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{t["a1"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="h" gradientUnits="userSpaceOnUse" cx="{w}" cy="{h}" r="{max(w * .45, 300):.0f}"><stop stop-color="{t["sky"]}" stop-opacity="{t["glow2"]}"/><stop offset="1" stop-color="{t["sky"]}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="k"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>')
    by, (tag, left, right) = h - 38, foot
    tw = len(tag) * 7.9 + 36
    frame = (f'<g clip-path="url(#k)">{rect(0, 0, w, h, "url(#p)")}{rect(0, 0, w, h, "url(#d)")}{rect(0, 0, w, h, "url(#g)", extra=" class=" + chr(34) + "br" + chr(34))}{rect(0, 0, w, h, "url(#h)")}'
             + rule(0, 44, w, t["line"]) + rule(0, by, w, t["line"]) + rect(0, by, tw, 38, ACCENT) + "</g>"
             + rect(0.75, 0.75, w - 1.5, h - 1.5, "none", "url(#e)", 13.5, 1.5))
    frame += "".join(f'<circle cx="{26 + i * 20}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
    frame += text(w / 2 + (30 if w < 600 else 0), 27, title, 13, t["sub"], mid=True, mono=True)
    frame += text(18, by + 24, tag, 13, t["on"], mono=True) + text(tw + 16, by + 24, left, 13, t["sub"], mono=True)
    if w > 600:
        frame += text(w - 20, by + 24, right, 13, t["sub"], end=True, mono=True)
    body = f'<g transform="translate(0 {shift})">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(label)}"><style>{faces}text{{font-feature-settings:"tnum"}}{css}</style>{defs}{frame}{body}</svg>')


def save(name, draw):
    """Write the four versions of a graphic: dark and light, each for desktop and phone."""
    for mode, t in THEMES.items():
        for phone in (False, True):
            (ROOT / "assets" / f"{name}{'-phone' if phone else ''}-{mode}.svg").write_text(draw(t, phone), encoding="utf-8")
