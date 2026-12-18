"""Builds assets/activity-{dark,light}.svg from your GitHub contribution calendar.

Runs daily in GitHub Actions (see .github/workflows/activity.yml). Standard library only.
Env: GITHUB_TOKEN (provided by Actions), GH_USER (your login).
`python activity.py --sample` draws demo data for a local preview.
"""
import base64, datetime as dt, json, os, random, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FONTS = Path(__file__).resolve().parent / "fonts"
MONO = "JBM, ui-monospace, Menlo, Consolas, monospace"
SANS = "SG, 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {
    "dark": dict(card="#0d1218", border="#262d36", text="#e6edf3", muted="#8b949e", grid="#1c232c",
                 accent="#2dd4bf", accent2="#38bdf8", glow=0.20, dots=0.10),
    "light": dict(card="#ffffff", border="#d0d7de", text="#1f2328", muted="#59636e", grid="#eaeef2",
                  accent="#0f766e", accent2="#0369a1", glow=0.09, dots=0.12),
}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
  totalCommitContributions totalPullRequestContributions totalIssueContributions
  totalPullRequestReviewContributions totalRepositoryContributions restrictedContributionsCount
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "activity-graph"})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        sys.exit(f"GitHub API error: {payload['errors']}")
    c = payload["data"]["user"]["contributionsCollection"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return dict(days=days, total=c["contributionCalendar"]["totalContributions"],
                commits=c["totalCommitContributions"] + c["restrictedContributionsCount"],
                prs=c["totalPullRequestContributions"], issues=c["totalIssueContributions"])


def sample():
    """Demo data only, for previewing the design locally."""
    rnd = random.Random(7)
    end = dt.date.today()
    days = []
    for i in range(364, -1, -1):
        d = end - dt.timedelta(days=i)
        ramp = 0.25 + 1.6 * ((364 - i) / 364) ** 2
        n = 0 if rnd.random() < 0.28 else int(rnd.expovariate(1 / (2.2 * ramp)))
        days.append((d, n))
    tot = sum(n for _, n in days)
    return dict(days=days, total=tot, commits=int(tot * 0.62), prs=int(tot * 0.14), issues=int(tot * 0.09))


def streaks(days):
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    seq = list(days)
    if seq and seq[-1][1] == 0:  # today not counted yet
        seq = seq[:-1]
    for _, n in reversed(seq):
        if not n:
            break
        current += 1
    return current, longest


def font_css():
    out = []
    for fam, wt, f in [("JBM", 400, "jbm-400"), ("JBM", 700, "jbm-700"), ("SG", 700, "sg-700")]:
        b64 = base64.b64encode((FONTS / f"{f}.woff2").read_bytes()).decode()
        out.append(f"@font-face{{font-family:{fam};font-weight:{wt};src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return "<style>" + "".join(out) + "</style>"


def render(data, t, fonts):
    W, H = 960, 330
    days = data["days"]
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    wk = [sum(n for _, n in w) for w in weeks]
    cur, longest = streaks(days)
    peak = max(wk) or 1
    best_i = wk.index(max(wk))

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="'
         f'{data["total"]} contributions in the last year: {data["commits"]} commits, {data["prs"]} pull requests, {data["issues"]} issues. '
         f'Current streak {cur} days, longest {longest} days.">', fonts,
         f'<defs><radialGradient id="g" cx="0.1" cy="0" r="0.8"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>'
         f'<pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1" fill="{t["muted"]}" fill-opacity="{t["dots"]}"/></pattern>'
         f'<linearGradient id="b" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0.35"/><stop offset="1" stop-color="{t["accent"]}"/></linearGradient>'
         f'<clipPath id="k"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>',
         f'<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="{t["card"]}"/><rect width="{W}" height="{H}" fill="url(#d)"/><rect width="{W}" height="{H}" fill="url(#g)"/></g>',
         f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{t["border"]}"/>',
         f'<text x="30" y="40" font-family="{MONO}" font-size="13" fill="{t["muted"]}">git log <tspan fill="{t["accent"]}">--since="12 months"</tspan></text>']

    # headline stats
    stats = [(f'{data["total"]:,}', "contributions"), (f'{data["commits"]:,}', "commits"), (f'{data["prs"]:,}', "pull requests"),
             (f'{cur}d', "current streak"), (f'{longest}d', "longest streak")]
    sx = 30
    for i, (v, l) in enumerate(stats):
        big = i == 0
        p.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.1 + i * 0.1:.1f}s" dur="0.4s" fill="freeze"/>'
                 f'<text x="{sx}" y="{96 if big else 92}" font-family="{SANS if big else MONO}" font-size="{40 if big else 24}" font-weight="700" fill="{t["text"]}">{v}</text>'
                 f'<text x="{sx}" y="118" font-family="{MONO}" font-size="12" fill="{t["accent"] if big else t["muted"]}">{l}</text></g>')
        sx += 210 if big else 170

    # weekly bars
    cx0, cx1, cy0, cy1 = 30, W - 30, 150, 282
    n = len(wk)
    slot = (cx1 - cx0) / n
    bw = max(slot - 4, 3)
    for frac in (0.5, 1.0):
        y = cy1 - (cy1 - cy0) * frac
        p.append(f'<path d="M{cx0} {y:.1f} H{cx1}" stroke="{t["grid"]}" stroke-dasharray="3 5"/>')
    p.append(f'<text x="{cx0}" y="{cy0 - 8}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">contributions per week</text>')
    for i, v in enumerate(wk):
        h = max((cy1 - cy0) * v / peak, 2 if v else 1)
        x = cx0 + i * slot + (slot - bw) / 2
        fill = t["accent2"] if i == n - 1 else ("url(#b)" if v else t["grid"])
        b = 0.3 + i * 0.018
        p.append(f'<rect x="{x:.1f}" y="{cy1:.1f}" width="{bw:.1f}" height="0" rx="{min(bw / 2, 3):.1f}" fill="{fill}">'
                 f'<animate attributeName="height" from="0" to="{h:.1f}" begin="{b:.2f}s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>'
                 f'<animate attributeName="y" from="{cy1:.1f}" to="{cy1 - h:.1f}" begin="{b:.2f}s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/></rect>')
        if i == best_i:
            p.append(f'<g opacity="0"><animate attributeName="opacity" to="1" begin="{b + 0.6:.2f}s" dur="0.3s" fill="freeze"/>'
                     f'<text x="{x + bw / 2:.1f}" y="{cy1 - h - 8:.1f}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{t["text"]}">{v}</text></g>')
    # month labels
    last = None
    for i, w in enumerate(weeks):
        m = w[0][0].strftime("%b").lower()
        if m != last and i < n - 2:
            p.append(f'<text x="{cx0 + i * slot:.1f}" y="{cy1 + 20}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">{m}</text>')
            last = m
    p.append(f'<text x="{cx1}" y="{H - 12}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t["muted"]}">'
             f'<tspan fill="{t["accent2"]}">■</tspan> this week  ·  updated {dt.date.today().isoformat()}</text>')
    p.append("</svg>")
    return "".join(p)


def main():
    if "--sample" in sys.argv:
        data = sample()
    else:
        data = fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    fonts = font_css()
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        (out / f"activity-{mode}.svg").write_text(render(data, t, fonts), encoding="utf-8")
    print(f"total={data['total']} commits={data['commits']} prs={data['prs']}")


if __name__ == "__main__":
    main()
