"""Builds assets/languages-*.svg from the lines you added in your own commits.

For each repo it reads `git log --numstat` on the default branch and keeps only commits
whose author is you. Merges, third-party folders and generated files are skipped
(see "exclude" in languages.json). Standard library only.

`python languages.py --local DIR` reads clones that already exist in DIR (for previews).
Optional env LANG_TOKEN: a read-only token, so "private_repos" are counted too.
"""
import base64, collections, datetime as dt, json, os, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path

from theme import ACCENT, prompt, rect, rule, save, svg, text

CFG = json.loads((Path(__file__).resolve().parent / "languages.json").read_text(encoding="utf-8"))
EXT = {
    "py": "Python", "html": "HTML", "css": "CSS", "scss": "CSS", "js": "JavaScript", "mjs": "JavaScript",
    "cjs": "JavaScript", "jsx": "JavaScript", "ts": "TypeScript", "tsx": "TypeScript", "dart": "Dart",
    "sql": "SQL", "java": "Java", "c": "C", "cpp": "C++", "cs": "C#", "go": "Go", "php": "PHP",
    "kt": "Kotlin", "rs": "Rust", "sh": "Shell", "ps1": "PowerShell",
}
TOP = 6


def git(*args, env=None):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env).stdout


def public_repos(login, token):
    repos, page = [], 1
    while True:
        req = urllib.request.Request(f"https://api.github.com/users/{login}/repos?per_page=100&page={page}",
                                     headers={"Authorization": f"Bearer {token}", "User-Agent": "languages-graph"})
        with urllib.request.urlopen(req, timeout=30) as r:
            batch = json.load(r)
        repos += [x["full_name"] for x in batch if not x["fork"] and not x["private"] and x["size"]]
        if len(batch) < 100:
            return repos
        page += 1


def read_repo(path, name, rows):
    skip = [re.compile(p) for p in CFG["exclude"]]
    log = git("-C", str(path), "log", "--no-merges", "--no-renames", "--numstat", "--fixed-strings",
              f"--author={CFG['author']}", "--date=short", "--format=@%ad")
    day = None
    for line in log.splitlines():
        if line.startswith("@"):
            day = dt.date.fromisoformat(line[1:])
            continue
        parts = line.split("\t")
        if len(parts) != 3 or parts[0] == "-":  # "-" means binary
            continue
        file = parts[2].strip('"')
        lang = EXT.get(file.rsplit(".", 1)[-1].lower())
        if lang and not any(p.search(file) or p.search(f"{name}:{file}") for p in skip):
            rows.append((lang, name, day, int(parts[0])))


def collect():
    rows = []
    if "--local" in sys.argv:
        base = Path(sys.argv[sys.argv.index("--local") + 1])
        skip = {r.split("/")[1] for r in CFG["skip_repos"]} | {"profile"}
        for p in sorted(base.iterdir()):
            if (p / ".git").exists() and p.name not in skip:
                read_repo(p, p.name, rows)
        return rows, False
    token = os.environ.get("LANG_TOKEN", "")
    repos = public_repos(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"]) + CFG["extra_repos"]
    repos = [r for r in dict.fromkeys(repos) if r not in CFG["skip_repos"] + CFG["private_repos"]]
    jobs = [(r, None) for r in repos]
    if token:
        auth = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        env = {**os.environ, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
               "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {auth}"}
        jobs += [(r, env) for r in CFG["private_repos"]]
    with tempfile.TemporaryDirectory() as tmp:
        for full, env in jobs:
            name = full.split("/")[1]
            # If one clone fails the script stops, so a half-counted graph is never published.
            git("clone", "--quiet", "--bare", "--single-branch", f"https://github.com/{full}.git", f"{tmp}/{name}", env=env)
            read_repo(f"{tmp}/{name}", name, rows)
    return rows, bool(token)


def short(name):
    """Long repo names would run into the monthly bars. Give them a nicer one in languages.json."""
    return name if len(name) <= 14 else name[:13].rstrip("-_ ") + "..."


def summarize(rows, private, today):
    month = collections.defaultdict(collections.Counter)
    last12 = [divmod(today.year * 12 + today.month - 1 - i, 12) for i in range(11, -1, -1)]
    total, repos = collections.Counter(), collections.defaultdict(collections.Counter)
    for lang, repo, day, n in rows:
        total[lang] += n
        repos[lang][repo] += n
        month[lang][(day.year, day.month - 1)] += n
    langs = [dict(name=l, lines=n, where=[short(CFG["names"].get(r, r)) for r, _ in repos[l].most_common(2)],
                  months=[month[l][m] for m in last12]) for l, n in total.most_common(TOP) if n]
    allsum = sum(total.values())
    for l in langs:
        l["share"] = 100 * l["lines"] / allsum
    return dict(last12=last12, langs=langs, count=len(total), total=allsum, other=allsum - sum(l["lines"] for l in langs),
                repos=len({r for _, r, _, _ in rows}), private=private, today=today)


def pct(v):
    return "<1%" if 0 < v < 1 else f"{v:.0f}%"


def draw(d, t, phone):
    langs = d["langs"]
    W, pad = (480, 28) if phone else (960, 44)
    step, top = (74, 232) if phone else (46, 208)
    H = top + step * len(langs) + (70 if phone else 112)
    o = [prompt(pad, 44, "git log --author=jesus --numstat", t), text(pad - 3, 116, f'{d["total"]:,}', 66, ACCENT, head=True),
         text(pad, 146, f'lines added in my commits, {d["repos"]} repositories', 19 if phone else 18, t["sub"])]
    if phone:
        o.append(text(pad, 184, "Lines and share by language", 18, t["ink"]))
    else:
        o += [text(pad + 432, 180, "Lines", 15, t["sub"], end=True), text(pad + 494, 180, "Share", 15, t["sub"], end=True),
              text(566, 180, "Mostly in", 15, t["sub"]), text(W - pad, 180, "Last 12 months", 15, t["sub"], end=True)]
    most = langs[0]["lines"]
    for i, l in enumerate(langs):
        y, share = top + i * step, pct(l["share"])
        if phone:
            o += [text(pad, y, l["name"], 21, t["ink"], head=True), text(W - pad, y, f'{l["lines"]:,}  ({share})', 19, t["ink"], end=True),
                  rect(pad, y + 10, W - 2 * pad, 12, t["soft"], rx=6), rect(pad, y + 10, (W - 2 * pad) * l["lines"] / most, 12, ACCENT, rx=6),
                  text(pad, y + 42, l["where"][0], 17, t["sub"])]
        else:
            o += [rule(pad, y - 12, W - pad, t["line"]), text(pad, y + 22, l["name"], 21, t["ink"], head=True),
                  rect(190, y + 6, 200, 14, t["soft"], rx=7), rect(190, y + 6, 200 * l["lines"] / most, 14, ACCENT, rx=7),
                  text(pad + 432, y + 21, f'{l["lines"]:,}', 20, t["ink"], end=True), text(pad + 494, y + 21, share, 19, t["sub"], end=True),
                  text(566, y + 21, ", ".join(l["where"]), 13.5, t["sub"])]
            peak, mw = max(l["months"]) or 1, 11
            for m, v in enumerate(l["months"]):
                h = max(26 * v / peak, 2)
                o.append(rect(W - pad - 12 * mw + m * mw, y + 27 - h, mw - 3, h, "url(#v)" if v else t["soft"], rx=1))
    say = "; ".join(f"{l['name']} {l['lines']:,} lines, {pct(l['share'])}, mostly in {' and '.join(l['where'])}" for l in langs)
    return svg(W, H, f"Lines added in my own commits, by language: {say}. Updated {d['today'].isoformat()}.", "".join(o), t, "git log: languages",
               ("LANGUAGES", f'{d["count"]} languages · {d["repos"]} repos', f"no merges, generated or third-party code · updated {d['today'].isoformat()}"), 36)


def main():
    rows, private = collect()
    if not rows:
        sys.exit("No commits found for the author in languages.json")
    d = summarize(rows, private, dt.date.today())
    save("languages", lambda t, phone: draw(d, t, phone))
    for l in d["langs"]:
        print(f"{l['name']:<12}{l['lines']:>8}  {pct(l['share']):>4}  {', '.join(l['where'])}")
    print(f"total={d['total']} other={d['other']} repos={d['repos']}")


if __name__ == "__main__":
    main()
