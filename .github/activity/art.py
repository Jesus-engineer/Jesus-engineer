"""Builds the graphics that only change when you edit them: header, projects and Savio AI.

Edit the text below and run `python art.py`. Standard library only.
"""
from theme import ACCENT, prompt, rect, rule, save, svg, text

INFO = [("role", "backend · full-stack"), ("base", "medellín · cartagena, co"), ("study", "systems eng. @ UTB, 2027"),
        ("code", "python · sql · typescript"), ("stack", "fastapi · postgres · react"), ("npm", "pocketrepro v0.1.1"),
        ("mentor", "tepaya · ~25 students"), ("member", "ieee · cs · cis"), ("status", "open to work")]


def header(t, phone):
    W, H = (480, 730) if phone else (960, 440)
    x = 28 if phone else 40
    o = [prompt(x, 88 if phone else 92, "whoami", t, 17, typed=True)]
    names = ["Jesús David", "Velásquez", "Mercado"] if phone else ["Jesús David", "Velásquez Mercado"]
    o += [text(x - 2, (146 if phone else 156) + i * (52 if phone else 57), s, 52, "url(#n)", head=True) for i, s in enumerate(names)]
    y = 272 if phone else 238
    o.append(rect(x, y, 38, 3.5, ACCENT, rx=1.7))
    o += [text(x, y + 38 + i * 28, s, 20, t["ink"]) for i, s in enumerate(["I build backends that run on the", "hardware people already have."])]
    ix, iy, gap, kw, fs = (x, 394, 29, 86, 15.5) if phone else (588, 132, 28, 80, 15)
    o.append(text(ix, iy - (0 if phone else 34), "jesus@engineer", 16, t["hot"], mono=True))
    if phone:
        iy += 40
        o.append(rule(ix, 408, W - x, t["line"]))
    else:
        o += [rule(ix, 110, W - 40, t["line"]), f'<path d="M560 74V374" stroke="{t["line"]}"/>']
        o += [text(x, 356, "❯", 17, t["hot"], mono=True), rect(x + 24, 341, 10, 20, t["hot"], extra=' class="bl"')]
    for i, (k, v) in enumerate(INFO):
        yy, live = iy + i * gap, k == "status"
        o.append(text(ix, yy, k, fs, t["hot"], mono=True))
        if live:
            o += [f'<circle class="br" cx="{ix + kw + 6}" cy="{yy - 5}" r="9" fill="{t["ok"]}" fill-opacity=".3"/>', f'<circle cx="{ix + kw + 6}" cy="{yy - 5}" r="5" fill="{t["ok"]}"/>']
        o.append(text(ix + kw + (20 if live else 0), yy, v, fs, t["ok"] if live else t["ink"], mono=True))
    return svg(W, H, "Jesús David Velásquez Mercado, backend and full-stack developer in Medellín, Colombia. I build backends that run on the "
                     "hardware people already have. PocketRepro v0.1.1 on npm, TEPAYA mentor, IEEE member. Open to work.", "".join(o), t,
               "jesus@medellin: ~ — zsh", ("BACKEND", "main · python · sql · apis", "remote · hybrid · on-site   utc-5"))


PROJECTS = [
    ("Savio AI", "in progress", True, "A small language model that reads student", "questionnaires inside Moodle. Team project.", "Python backend, CPU benchmarks", "Python, Ollama, Docker"),
    ("PocketRepro", "v0.1.1 on npm", False, "A Vite plugin that turns a bug on a real", "phone into a report on your PC.", "Design, code, tests, npm release", "TypeScript, Vite, Playwright"),
    ("GyR Barber", "in progress", True, "Booking and management for a barbershop.", "The code is private.", "Python backend, database and UI", "FastAPI, PostgreSQL, React"),
    ("SIPIIT", "finished", False, "Classifies IT incidents by priority, right in", "71% of 5,829 test cases. Team project.", "14 of 20 app screens, 46 tests", "Flutter, Dart, Riverpod"),
]


def projects(t, phone):
    W, x = (480, 28) if phone else (960, 44)
    step, top = (186, 122) if phone else (112, 128)
    H = top + step * 4 + (32 if phone else 28)
    o = [prompt(x, 86, "ls projects", t, 17)]
    for i, (name, status, live, d1, d2, part, stack) in enumerate(PROJECTS):
        y = top + i * step
        o.append(rule(x, y - 14, W - x, t["line"]))
        o.append(text(x, y + 26, name, 29, t["ink"], head=True))
        dot = f'<circle cx="{{}}" cy="{{}}" r="5" fill="{t["ok"] if live else "none"}" stroke="{t["ok"] if live else t["hot"]}" stroke-width="1.5"/>'
        if phone:
            o += [text(W - x, y + 24, status, 15, t["hot"], end=True, mono=True)]
            o += [text(x, y + 58, d1, 19, t["ink"]), text(x, y + 82, d2, 19, t["ink"])]
            o += [text(x, y + 116, f"My part: {part}", 17, t["ink"]), text(x, y + 142, stack, 17, t["sub"])]
        else:
            o += [dot.format(x + 5, y + 53), text(x + 19, y + 58, status, 15, t["hot"], mono=True)]
            o += [text(240, y + 24, d1, 17, t["ink"]), text(240, y + 50, d2, 17, t["ink"])]
            o += [text(636, y + 24, part, 16, t["ink"]), text(636, y + 50, stack, 16, t["sub"])]
    say = " ".join(f"{n}, {s}: {a} {b} My part: {p}. {k}." for n, s, _, a, b, p, k in PROJECTS)
    return svg(W, H, say, "".join(o), t, "jesus@medellin: ~/projects", ("PROJECTS", "4 projects · 2 in progress", "3 with public code"))


# Measured on an Intel i5-1235U, 3 runs per model: benchmarks/equipos/intel-i5-1235u-iris-xe.md
# name, tokens/s, seconds per answer, peak GB, quality in Spanish out of 5
MODELS = [("Qwen 2.5 1.5B", 17.74, 19.18, 1.24, 4.0), ("Gemma 2 2B", 11.34, 28.47, 2.33, 3.5), ("Qwen 2.5 3B", 9.68, 26.76, 2.19, 4.5)]
STEPS = [("Moodle", "student answers"), ("Python API", "the part I built"), ("Ollama", "runs the model"), ("Qwen 1.5B", "4-bit, on the CPU")]


def savio(t, phone):
    W, H, x = (480, 764, 28) if phone else (960, 492, 44)
    o = []
    for i, (a, b) in enumerate(STEPS):  # one line that crosses the four stops
        c = ACCENT if i == 1 else t["ink"]
        if phone:
            y = 48 + i * 62
            if i < 3:
                o += [f'<path d="M{x + 9} {y}v62" stroke="{t["line"]}" stroke-width="3"/>', f'<path class="fl" d="M{x + 9} {y}v62" stroke="{t["hot"]}" stroke-width="3" stroke-dasharray="6 26"/>']
            o += [text(x + 36, y + 9, a, 25, c, head=True), text(W - x, y + 7, b, 17, t["sub"], end=True)]
            cx, cy = x + 9, y
        else:
            cx, cy = x + 9 + i * 238, 50
            if i < 3:
                o += [f'<path d="M{cx} {cy}h238" stroke="{t["line"]}" stroke-width="3"/>', f'<path class="fl" d="M{cx} {cy}h238" stroke="{t["hot"]}" stroke-width="3" stroke-dasharray="6 26"/>']
            o += [text(cx - 9, 96, a, 27, c, head=True), text(cx - 9, 122, b, 17, t["sub"])]
        o.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="{ACCENT if i == 1 else t["p2"]}" stroke="{t["hot"]}" stroke-width="2.5"/>')
    top = 316 if phone else 184
    o += [rule(x, top - 36, W - x, t["line"]), text(x, top, "Why the 1.5B model", 25, t["ink"], head=True)]
    cols = [("Answer", 716), ("Memory", 822), ("Quality", 916)]
    if phone:
        o += [text(x, top + 28 + i * 23, s, 17, t["sub"]) for i, s in enumerate(["It's the fastest and the lightest. The 3B one", "writes better, but takes 7.6 seconds longer."])]
    else:
        o.append(text(x, top + 28, "It's the fastest and the lightest. The 3B one writes better, but takes 7.6 seconds longer.", 17, t["sub"]))
        o += [text(bx, top + 64, "Tokens per second", 15, t["sub"]) for bx in (210,)] + [text(c, top + 64, n, 15, t["sub"], end=True) for n, c in cols]
    bx, full = (x, 350) if phone else (210, 340)
    for i, (n, tok, sec, ram, q) in enumerate(MODELS):
        y, w = top + (90 + i * 86 if phone else 80 + i * 46), full * tok / 17.74
        c = t["ink"] if i == 0 else t["sub"]
        vals = (f"{sec:.1f} s", f"{ram:.2f} GB", f"{q:.1f} / 5")
        if phone:
            o += [text(x, y, n, 18, t["ink"]), text(x, y + 56, f"{sec:.1f} s · {ram:.2f} GB · quality {q:.1f}/5", 14.5, c, mono=True)]
            y += 10
        else:
            o += [text(x, y + 19, n, 18, t["ink"])] + [text(cx, y + 18, v, 15, c, end=True, mono=True) for v, (_, cx) in zip(vals, cols)]
        o += [rect(bx, y, full, 24, t["soft"], rx=5, extra=' fill-opacity=".45"'), rect(bx, y, w, 24, ACCENT if i == 0 else t["sub"], rx=5, extra="" if i == 0 else ' fill-opacity=".45"')]
        o.append(text(bx + full + 12, y + 20, f"{tok:.1f}", 20, t["ink"], head=True))
    say = "; ".join(f"{n} {k:.1f} tokens per second, {s:.1f} seconds per answer, {r:.2f} GB, quality {q} of 5" for n, k, s, r, q in MODELS)
    return svg(W, H, f"Savio AI: Moodle sends answers to a Python API, which calls Ollama running Qwen 2.5 1.5B on the CPU. On an Intel i5 laptop: {say}.", "".join(o), t,
               "savio-ai: benchmarks", ("CPU ONLY", "intel i5-1235u · no dedicated gpu", "ollama 0.40.1 · q4_k_m · 3 runs per model"), 40)


if __name__ == "__main__":
    save("header", header)
    save("projects", projects)
    save("savio", savio)
