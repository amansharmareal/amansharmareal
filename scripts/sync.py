import datetime
import html
import json
import os
import pathlib
import urllib.request
from collections import Counter


USER = "amansharmareal"
ASSETS = pathlib.Path(__file__).resolve().parents[1] / "assets"
ACCENT = "#61E8CC"
LANGUAGE_COLORS = {
    "JavaScript": "#F1D76A",
    "TypeScript": "#65A9FF",
    "Python": "#74B9FF",
    "Java": "#F28C68",
    "HTML": "#F08D65",
    "CSS": "#8D9EFF",
    "C": "#8CA5FF",
    "C++": "#B59AFF",
    "C#": "#A4D16A",
    "Go": "#59C7D8",
    "Rust": "#D6A77A",
    "Shell": "#85C98B",
    "Kotlin": "#B18CFF",
    "Swift": "#F17E68",
    "PHP": "#9B9EEA",
    "Ruby": "#ED7777",
}


def escape(value):
    return html.escape(str(value), quote=True)


def text(x, y, value, size=14, color="#DCE8E9", family="Inter, Segoe UI, Arial, sans-serif", weight=None):
    weight_attr = f' font-weight="{weight}"' if weight else ""
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" '
        f'font-size="{size}"{weight_attr}>{escape(value)}</text>'
    )


def svg(name, height, title, description, body):
    content = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 '
        f'{height}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title>'
        f'<desc id="desc">{escape(description)}</desc>'
        '<defs><linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">'
        '<stop stop-color="#61E8CC"/><stop offset="1" stop-color="#65A9FF"/>'
        '</linearGradient></defs>'
        f'<rect width="1120" height="{height}" rx="22" fill="#0B1117"/>'
        f'<rect x="1" y="1" width="1118" height="{height - 2}" rx="21" fill="none" stroke="#24343C"/>'
        f'{body}</svg>'
    )
    (ASSETS / name).write_text(content, encoding="utf-8")


def request(path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "profile-sync",
    }
    req = urllib.request.Request(
        f"https://api.github.com{path}", data=data, headers=headers
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def empty_stats():
    body = (
        '<text x="34" y="39" fill="#70EBD2" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="11" letter-spacing="1.8">GITHUB / PUBLIC SNAPSHOT</text>'
        '<text x="1086" y="39" text-anchor="end" fill="#71878E" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="10" letter-spacing="1">REFRESHES EVERY 6H</text><path d="M34 54H1086" stroke="#263941"/>'
    )
    for x, label in zip((34, 303, 572, 841), ("Repositories", "Followers", "Stars", "Forks")):
        body += text(x, 83, label, 12, "#82999F")
        body += text(x, 121, "—", 29, "#E5F0F0", weight=650)
        body += f'<path d="M{x} 141H{x + (245 if x == 841 else 232)}" stroke="#203139"/>'
    body += text(34, 178, "LANGUAGE DISTRIBUTION / BY CODE BYTES", 11, "#B8C9CC", "ui-monospace, SFMono-Regular, Consolas, monospace")
    for y in (195, 218, 241, 264):
        body += f'<rect x="34" y="{y}" width="1052" height="10" rx="5" fill="#16232A"/>'
    for y, label in zip((203, 226, 249, 272), ("First sync pending", "Public language data", "Will be generated automatically", "No estimates shown")):
        body += text(34, y, label, 10, "#71878E")
    body += '<path d="M34 296H285" stroke="url(#accent)" stroke-width="2" stroke-linecap="round" opacity=".8"/>'
    svg(
        "stats.svg", 316, "Public GitHub repository statistics",
        "Repository, follower, star, fork, and language statistics will appear after the first profile sync.", body
    )


def make_stats(profile, repos, languages):
    metrics = (
        ("Repositories", profile["public_repos"]),
        ("Followers", profile["followers"]),
        ("Stars", sum(repo["stargazers_count"] for repo in repos)),
        ("Forks", sum(repo["forks_count"] for repo in repos)),
    )
    body = (
        '<text x="34" y="39" fill="#70EBD2" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="11" letter-spacing="1.8">GITHUB / PUBLIC SNAPSHOT</text>'
        '<text x="1086" y="39" text-anchor="end" fill="#71878E" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="10" letter-spacing="1">REFRESHES EVERY 6H</text><path d="M34 54H1086" stroke="#263941"/>'
    )
    for index, (label, value) in enumerate(metrics):
        x = 34 + index * 269
        body += text(x, 83, label, 12, "#82999F")
        body += text(x, 121, f"{value:,}", 29, "#E5F0F0", weight=650)
        body += f'<path d="M{x} 141H{x + (245 if index == 3 else 232)}" stroke="#203139"/>'

    body += text(34, 178, "LANGUAGE DISTRIBUTION / BY CODE BYTES", 11, "#B8C9CC", "ui-monospace, SFMono-Regular, Consolas, monospace")
    total = sum(languages.values())
    top_languages = languages.most_common(5)
    row_start = 190
    row_pitch = 24
    if not top_languages:
        body += text(34, row_start + 15, "No public language data found.", 12, "#82999F")
        row_count = 1
    else:
        row_count = len(top_languages)
        for index, (language, size) in enumerate(top_languages):
            y = row_start + index * row_pitch
            percentage = size / total * 100 if total else 0
            color = LANGUAGE_COLORS.get(language, ACCENT)
            body += text(34, y + 15, language, 11, "#C2D0D2")
            body += f'<rect x="230" y="{y + 5}" width="770" height="9" rx="4.5" fill="#17242A"/>'
            body += f'<rect x="230" y="{y + 5}" width="{max(2, 770 * percentage / 100):.1f}" height="9" rx="4.5" fill="{color}"/>'
            body += text(1086, y + 15, f"{percentage:.1f}%", 10, "#9FB2B7")
    height = max(248, row_start + row_count * row_pitch + 18)
    svg(
        "stats.svg", height, "Public GitHub repository statistics",
        "Public repository count, followers, stars, forks, and top languages by code bytes.", body
    )


def empty_activity():
    body = (
        '<text x="34" y="37" fill="#70EBD2" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="11" letter-spacing="1.8">CONTRIBUTION ACTIVITY / PAST YEAR</text>'
        '<text x="1086" y="37" text-anchor="end" fill="#71878E" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="10" letter-spacing="1">PUBLIC PROFILE DATA</text><path d="M34 52H1086" stroke="#263941"/>'
    )
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        body += text(34, 91 + row * 15, label, 9, "#82999F")
    body += (
        '<defs><pattern id="empty" width="15" height="15" patternUnits="userSpaceOnUse">'
        '<rect width="11" height="11" rx="3" fill="#152229"/></pattern></defs>'
        '<rect x="68" y="83" width="795" height="105" fill="url(#empty)"/>'
        '<g transform="translate(879 74)"><rect width="207" height="145" rx="14" fill="#0E191F" stroke="#263A42"/>'
        '<text x="17" y="28" fill="#70EBD2" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="10" letter-spacing="1.3">FIRST SYNC PENDING</text>'
        '<text x="17" y="66" fill="#E5F0F0" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="22" font-weight="650">12 months</text>'
        '<text x="17" y="88" fill="#82999F" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="11">will appear here</text>'
        '<path d="M17 112H190" stroke="#253940"/><path d="M17 126H124" stroke="url(#accent)" stroke-width="2" stroke-linecap="round" opacity=".8"/></g>'
        '<g transform="translate(68 207)" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="9" fill="#82999F">'
        '<text x="0" y="25">LESS</text>'
        '<rect x="34" y="14" width="10" height="10" rx="3" fill="#152229"/><rect x="49" y="14" width="10" height="10" rx="3" fill="#19473E"/>'
        '<rect x="64" y="14" width="10" height="10" rx="3" fill="#237C68"/><rect x="79" y="14" width="10" height="10" rx="3" fill="#39B99B"/>'
        '<rect x="94" y="14" width="10" height="10" rx="3" fill="#61E8CC"/><text x="111" y="25">MORE</text></g>'
    )
    svg(
        "activity.svg", 258, "GitHub contribution activity",
        "The contribution heatmap will populate after the first profile synchronization.", body
    )


def make_activity(calendar):
    weeks = calendar["weeks"][-53:]
    counts = [day["contributionCount"] for week in weeks for day in week["contributionDays"]]
    peak = max(counts or [0])
    colors = ("#152229", "#19473E", "#237C68", "#39B99B", "#61E8CC")
    total = calendar["totalContributions"]
    active_weeks = sum(
        1 for week in weeks
        if any(day["contributionCount"] for day in week["contributionDays"])
    )
    body = (
        '<text x="34" y="37" fill="#70EBD2" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="11" letter-spacing="1.8">CONTRIBUTION ACTIVITY / PAST YEAR</text>'
        '<text x="1086" y="37" text-anchor="end" fill="#71878E" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
        'font-size="10" letter-spacing="1">PUBLIC PROFILE DATA</text><path d="M34 52H1086" stroke="#263941"/>'
    )
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        body += text(34, 91 + row * 15, label, 9, "#82999F")

    cell_x = 68
    cell_y = 83
    pitch = 15
    for week_index, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            level = 0 if count == 0 else min(4, 1 + int(4 * count / max(1, peak)))
            date = datetime.date.fromisoformat(day["date"])
            x = cell_x + week_index * pitch
            y = cell_y + ((date.weekday() + 1) % 7) * pitch
            body += (
                f'<g><title>{escape(date.isoformat())}: {count} contributions</title>'
                f'<rect x="{x}" y="{y}" width="11" height="11" rx="3" fill="{colors[level]}"/></g>'
            )

    body += (
        '<g transform="translate(879 74)"><rect width="207" height="145" rx="14" fill="#0E191F" stroke="#263A42"/>'
        '<text x="17" y="25" fill="#70EBD2" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="10" letter-spacing="1.3">LAST 12 MONTHS</text>'
        f'<text x="17" y="62" fill="#E5F0F0" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="25" font-weight="650">{total:,}</text>'
        '<text x="17" y="80" fill="#82999F" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="10">contributions</text>'
        '<path d="M17 91H190" stroke="#253940"/>'
        '<text x="17" y="111" fill="#82999F" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="10">Active weeks</text>'
        f'<text x="185" y="112" text-anchor="end" fill="#DCE8E9" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="11">{active_weeks} / {len(weeks)}</text>'
    )

    weekly = [sum(day["contributionCount"] for day in week["contributionDays"]) for week in weeks]
    max_week = max(weekly or [1])
    if weekly:
        points = []
        chart_width = 171
        chart_height = 20
        for index, value in enumerate(weekly):
            x = 18 + index * chart_width / max(1, len(weekly) - 1)
            y = 137 - chart_height * value / max_week
            points.append(f"{x:.1f},{y:.1f}")
        point_string = " ".join(points)
        path_string = "M" + " L".join(points)
        body += (
            '<text x="17" y="130" fill="#71878E" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="8" letter-spacing="1">WEEKLY RHYTHM</text>'
            f'<polyline points="{point_string}" fill="none" stroke="url(#accent)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle r="2.5" fill="#61E8CC"><animateMotion dur="8s" repeatCount="indefinite" path="{path_string}"/></circle>'
            '</g>'
        )
    else:
        body += "</g>"

    body += (
        '<g transform="translate(68 207)" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="9" fill="#82999F">'
        '<text x="0" y="25">LESS</text>'
        '<rect x="34" y="14" width="10" height="10" rx="3" fill="#152229"/><rect x="49" y="14" width="10" height="10" rx="3" fill="#19473E"/>'
        '<rect x="64" y="14" width="10" height="10" rx="3" fill="#237C68"/><rect x="79" y="14" width="10" height="10" rx="3" fill="#39B99B"/>'
        '<rect x="94" y="14" width="10" height="10" rx="3" fill="#61E8CC"/><text x="111" y="25">MORE</text></g>'
    )
    svg(
        "activity.svg", 258, "GitHub contribution activity",
        f"{total:,} contributions in the last 12 months across {active_weeks} active weeks.", body
    )


def main():
    ASSETS.mkdir(exist_ok=True)
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        if not (ASSETS / "stats.svg").exists():
            empty_stats()
        if not (ASSETS / "activity.svg").exists():
            empty_activity()
        return

    profile = request(f"/users/{USER}")
    repos = []
    page = 1
    while True:
        batch = request(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    languages = Counter()
    for repo in repos:
        if not repo["fork"]:
            languages.update(request(f"/repos/{repo['full_name']}/languages"))

    query = (
        "query($login:String!){user(login:$login){contributionsCollection"
        "{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
    )
    result = request("/graphql", {"query": query, "variables": {"login": USER}})
    calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    make_stats(profile, repos, languages)
    make_activity(calendar)


if __name__ == "__main__":
    main()
