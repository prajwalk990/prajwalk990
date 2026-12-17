import json
import os
import sys
import urllib.request
import html

username, output = sys.argv[1:3]
token = os.environ["GITHUB_TOKEN"]

query = """
query($u:String!){
  user(login:$u){
    name
    contributionsCollection{
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date weekday contributionCount } }
      }
    }
  }
}
"""
request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"u": username}}).encode(),
    headers={
        "Authorization": "bearer " + token,
        "Content-Type": "application/json",
        "User-Agent": "github-contribution-city"
    }
)
payload = json.load(urllib.request.urlopen(request, timeout=30))
user = payload.get("data", {}).get("user")
if payload.get("errors") or not user:
    raise SystemExit(str(payload.get("errors", "Could not load contribution calendar")))

calendar = user["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
total = calendar["totalContributions"]
days = [day for week in weeks for day in week["contributionDays"]]
peak = max((day["contributionCount"] for day in days), default=1)
active_days = sum(day["contributionCount"] > 0 for day in days)
busy_day = max(days, key=lambda day: day["contributionCount"], default={"date": "", "contributionCount": 0})

# The city is a one-building-per-day isometric skyline, ordered back to front.
W, H = 1200, 620
origin_x, origin_y = 48, 365
week_dx, week_dy = 20.2, 2.65
day_dx, day_dy = 6.8, 8.2
half_w, half_d = 7.2, 4.4

def base_position(week_index, weekday):
    return (
        origin_x + week_index * week_dx + weekday * day_dx,
        origin_y + week_index * week_dy + weekday * day_dy
    )

def polygon(points, fill, extra=""):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}" {extra}/>'

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Animated isometric city built from daily GitHub contributions">',
    """
    <defs>
      <linearGradient id="night" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#050711"/>
        <stop offset="1" stop-color="#080d1d"/>
      </linearGradient>
      <linearGradient id="cyanRoof" x1="0" y1="0" x2="1" y2="1">
        <stop stop-color="#42e8ff"/><stop offset="1" stop-color="#1684ed"/>
      </linearGradient>
      <filter id="windowGlow" x="-100%" y="-100%" width="300%" height="300%">
        <feGaussianBlur stdDeviation="2" result="blur"/>
        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    """,
    f'<rect width="{W}" height="{H}" rx="18" fill="url(#night)"/>'
]

# Subtle technical grid and distant stars.
for x in range(0, W + 1, 100):
    svg.append(f'<path d="M{x} 0V{H}" stroke="#24304a" stroke-width="1" opacity=".22"/>')
for y in range(0, H + 1, 60):
    svg.append(f'<path d="M0 {y}H{W}" stroke="#24304a" stroke-width="1" opacity=".22"/>')
for i in range(65):
    x = (i * 173 + 61) % W
    y = 72 + (i * 47) % 170
    svg.append(
        f'<circle cx="{x}" cy="{y}" r="1.1" fill="#c8eaff" opacity=".42">'
        f'<animate attributeName="opacity" values=".12;.65;.12" dur="{2 + i%5}s" repeatCount="indefinite"/>'
        f'</circle>'
    )

svg += [
    '<text x="42" y="52" fill="#f1f6ff" font-family="monospace" font-size="27" font-weight="700">~/contribution-city</text>',
    '<path d="M42 72H1158" stroke="#20d9f4" stroke-width="2" opacity=".7"/>',
    '<text x="42" y="105" fill="#8996ad" font-family="monospace" font-size="16">./build-city --last-365d  # one building per day</text>',
    f'<text x="1158" y="270" text-anchor="end" fill="#34dfff" font-family="monospace" font-size="22" font-weight="700">{total:,}</text>',
    '<text x="1158" y="296" text-anchor="end" fill="#b8c4d8" font-family="monospace" font-size="14">contributions · last 12 months</text>',
    f'<text x="1158" y="322" text-anchor="end" fill="#8292ad" font-family="monospace" font-size="13">{active_days} active days · peak {busy_day["contributionCount"]} in one day</text>'
]

# A dark isometric foundation gives the buildings a continuous city-street silhouette.
first = base_position(0, 0)
last = base_position(max(0, len(weeks)-1), 6)
platform = [
    (first[0] - 14, first[1] + 8),
    (last[0] + 12, last[1] + 8),
    (last[0] + 12, last[1] + 23),
    (first[0] - 14, first[1] + 23)
]
svg.append(polygon(platform, "#101827"))
svg.append(polygon([
    (first[0] - 14, first[1] + 8),
    (last[0] + 12, last[1] + 8),
    (last[0] + 12, last[1] + 12),
    (first[0] - 14, first[1] + 12)
], "#202a3b"))

# Draw every day as a separate cuboid. Height is proportional to that day's count.
ordered_days = []
for week_index, week in enumerate(weeks):
    for day in week["contributionDays"]:
        ordered_days.append((week_index, day["weekday"], day))
ordered_days.sort(key=lambda item: item[0] + item[1])

for week_index, weekday, day in ordered_days:
    count = day["contributionCount"]
    x, base_y = base_position(week_index, weekday)
    height = 7 if count == 0 else 13 + 104 * (count / peak) ** 0.72

    # Isometric roof diamond and the two visible vertical faces.
    A = (x, base_y - height)
    B = (x + half_w, base_y - height + half_d)
    C = (x, base_y - height + 2 * half_d)
    D = (x - half_w, base_y - height + half_d)
    B0 = (x + half_w, base_y + half_d)
    C0 = (x, base_y + 2 * half_d)
    D0 = (x - half_w, base_y + half_d)

    if count == 0:
        roof, left_face, right_face = "#24334c", "#101d32", "#172640"
    else:
        roof, left_face, right_face = "url(#cyanRoof)", "#123c78", "#174f9b"

    svg.append("<g>")
    svg.append(polygon([D, C, C0, D0], left_face))
    svg.append(polygon([B, C, C0, B0], right_face))
    svg.append(polygon([A, B, C, D], roof))

    # Bright windows on both visible faces; sparse on low-activity buildings.
    if count > 0 and height > 23:
        window_rows = min(7, max(1, int((height - 10) / 15)))
        for window_row in range(window_rows):
            wy = base_y - height + 15 + window_row * 14
            if wy < base_y - 2:
                svg.append(
                    f'<path d="M{x-5.5:.1f} {wy+half_d:.1f}l3.2 -1.8 '
                    f'M{x+1.0:.1f} {wy+half_d:.1f}l3.2 -1.8" '
                    f'stroke="#71efff" stroke-width="2.1" opacity=".9" filter="url(#windowGlow)"/>'
                )
                svg.append(
                    f'<path d="M{x+5.0:.1f} {wy+half_d+1.8:.1f}l2.3 1.3" '
                    f'stroke="#38cfff" stroke-width="1.8" opacity=".75"/>'
                )

    if count > 0:
        svg.append(
            f'<circle cx="{x:.1f}" cy="{base_y-height+half_d:.1f}" r="1.4" fill="#b8fbff">'
            f'<animate attributeName="opacity" values=".35;1;.35" dur="{2 + (week_index+weekday)%4}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    svg.append('</g>')

# Footer legend.
svg += [
    '<rect x="42" y="580" width="14" height="14" fill="#174f9b"/>',
    '<rect x="60" y="580" width="14" height="14" fill="#1684ed"/>',
    '<rect x="78" y="580" width="14" height="14" fill="#42e8ff"/>',
    '<text x="105" y="592" fill="#aab8ce" font-family="monospace" font-size="13">skyscraper height = daily contributions</text>',
    '<text x="1158" y="592" text-anchor="end" fill="#65748c" font-family="monospace" font-size="12">github.com/' + html.escape(username) + '</text>',
    '</svg>'
]

os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
with open(output, "w", encoding="utf-8") as file:
    file.write("".join(svg))
print("Generated", output)
