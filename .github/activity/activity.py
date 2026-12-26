"""Builds assets/activity-*.svg from your GitHub contribution calendar.

Runs daily in GitHub Actions (see .github/workflows/activity.yml). Standard library only.
Env: GITHUB_TOKEN (provided by Actions), GH_USER (your login).
`python activity.py --sample` draws demo data for a local preview.
"""
import datetime as dt, json, os, random, sys, urllib.request

from theme import ACCENT, prompt, rect, rule, save, svg, text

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


def draw(d, t, phone):
    """d: total, commits, prs, issues, current, longest, weeks [(first day, contributions)], today."""
    W, H = (480, 556) if phone else (960, 456)
    pad = 28 if phone else 44
    weeks = d["weeks"]
    o = [prompt(pad, 44, "git log --since=1.year", t), text(pad - 3, 116, f'{d["total"]:,}', 66, ACCENT, head=True)]
    facts = [(f'{d["commits"]:,}', "commits"), (f'{d["prs"]:,}', "pull requests"), (f'{d["issues"]:,}', "issues"),
             (f'{d["longest"]} days', "longest streak")]
    if phone:
        o.append(text(pad, 146, "contributions in the last 12 months", 19, t["sub"]))
        for i, (v, l) in enumerate(facts):
            x, y = pad + (i % 2) * 222, 196 + (i // 2) * 60
            o += [text(x, y, v, 28, t["ink"], head=True), text(x, y + 22, l, 18, t["sub"])]
    else:
        o.append(text(pad, 146, "contributions in the last 12 months", 18, t["sub"]))
        for i, (v, l) in enumerate(facts):
            x = 392 + i * 134
            o += [text(x, 116, v, 30, t["ink"], head=True), text(x, 146, l, 17, t["sub"])]
    top, base = (326, 428) if phone else (196, 326)
    slot = (W - 2 * pad) / len(weeks)
    bw, peak = slot * 0.72, max(n for _, n in weeks) or 1
    best = max(range(len(weeks)), key=lambda i: weeks[i][1])
    step = next(s for s in (5, 10, 25, 50, 100, 250, 500, 1000) if peak / s <= 4)
    for v in range(step, peak + 1, step):
        y = base - (base - top) * v / peak
        o += [f'<path d="M{pad} {y:.1f}H{W - pad}" stroke="{t["line"]}" stroke-dasharray="3 5"/>', text(pad, y - 5, v, 13, t["sub"], mono=True)]
    o.append(rule(pad, base, W - pad, t["line"], 1.5))
    seen, last_x = None, -99
    for i, (day, n) in enumerate(weeks):
        x, h = pad + i * slot, (base - top) * n / peak
        if n:
            o.append(rect(x, base - max(h, 2), bw, max(h, 2), "url(#v)", rx=min(2, h / 2)))
        if (day.year, day.month) != seen:
            seen = (day.year, day.month)
            if x - last_x > (64 if phone else 44) and x < W - pad - 24:
                o.append(text(x, base + 24, day.strftime("%b"), 17, t["sub"]))
                last_x = x
    bx = pad + best * slot
    side = bx > W / 2  # keep the note inside the panel
    o.append(text(bx - 8 if side else bx + bw + 8, top + 14, f"Best week: {weeks[best][1]}", 18, t["ink"], end=side))
    label = (f'{d["total"]} contributions in the last 12 months: {d["commits"]} commits, {d["prs"]} pull requests, {d["issues"]} issues. '
             f'Longest streak {d["longest"]} days. Best week {weeks[best][1]}. Updated {d["today"].isoformat()}.')
    active = sum(1 for _, n in weeks if n)
    return svg(W, H, label, "".join(o), t, "git log: last 12 months",
               ("ACTIVITY", f"active {active} of {len(weeks)} weeks", f"contributions per week · updated {d['today'].isoformat()}"), 36)


def main():
    raw = sample() if "--sample" in sys.argv else fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    days = raw.pop("days")
    current, longest = streaks(days)
    # GitHub weeks start on Sunday; the first one can be shorter than seven days.
    weeks = {}
    for day, n in days:
        first = day - dt.timedelta(days=(day.weekday() + 1) % 7)
        weeks[first] = weeks.get(first, 0) + n
    d = dict(raw, current=current, longest=longest, weeks=sorted(weeks.items()), today=dt.date.today())
    save("activity", lambda t, phone: draw(d, t, phone))
    print(f"total={d['total']} commits={d['commits']} prs={d['prs']}")


if __name__ == "__main__":
    main()
