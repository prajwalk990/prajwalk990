import json, os, sys, urllib.request, html

username, output = sys.argv[1:3]
token = os.environ["GITHUB_TOKEN"]
query = """
query($u:String!){
  user(login:$u){
    name
    contributionsCollection{
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ weekday contributionCount } }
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
        "User-Agent": "github-profile-city"
    }
)
response = json.load(urllib.request.urlopen(request, timeout=30))
user = response.get("data", {}).get("user")
if response.get("errors") or not user:
    raise SystemExit(str(response.get("errors", "No public contribution data")))

calendar = user["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
total = calendar["totalContributions"]

# Combine pairs of weeks so the city has a clear, readable skyline.
columns = []
for start in range(0, len(weeks), 2):
    group = weeks[start:start + 2]
    row = []
    for weekday in range(7):
        row.append(sum(
            day["contributionCount"]
            for week in group
            for day in week["contributionDays"]
            if day["weekday"] == weekday
        ))
    columns.append(row)

peak = max([n for col in columns for n in col] or [1])
active_days = sum(
    1 for week in weeks for day in week["contributionDays"]
    if day["contributionCount"] > 0
)

W, H = 1200, 640
origin_x, origin_y = 600, 210
step_x, step_y = 27, 11
half_w, depth = 13, 14

def project(col, row):
    return (
        origin_x + (col - row) * step_x,
        origin_y + (col + row) * step_y
    )

def poly(points, fill, extra=""):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}" {extra}/>'

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Isometric 3D city built from GitHub contribution activity">',
    """
    <defs>
      <linearGradient id="sky" x2="0" y2="1">
        <stop stop-color="#101b38"/><stop offset="1" stop-color="#070b18"/>
      </linearGradient>
      <linearGradient id="road" x2="1" y2="1">
        <stop stop-color="#25334c"/><stop offset="1" stop-color="#111b30"/>
      </linearGradient>
      <filter id="softGlow" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur stdDeviation="5" result="blur"/>
        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    """,
    f'<rect width="{W}" height="{H}" rx="24" fill="url(#sky)"/>'
]

# Distant skyline silhouettes make the scene read as a city at first glance.
for i in range(19):
    x = 28 + i * 64
    bw = 25 + (i * 17) % 30
    bh = 48 + (i * 31) % 90
    y = 205 - bh
    svg.append(
        f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="3" '
        f'fill="#182744" opacity=".62"/>'
    )
    for wy in range(int(y + 12), 190, 18):
        svg.append(
            f'<path d="M{x+6} {wy}h4 M{x+15} {wy}h4" '
            f'stroke="#536b91" stroke-width="2" opacity=".38"/>'
        )

svg += [
    '<text x="42" y="54" fill="#d7ff3c" font-family="monospace" font-size="17">~/contribution-city</text>',
    f'<text x="42" y="101" fill="#f3f6ff" font-family="Arial,sans-serif" font-size="38" font-weight="700">{total:,} contributions</text>',
    f'<text x="44" y="130" fill="#aab8d1" font-family="Arial,sans-serif" font-size="16">{html.escape(user.get("name") or username)} · each tower represents two weeks of activity</text>',
    # Isometric city platform.
    poly([
        project(0, 0), project(len(columns), 0),
        project(len(columns), 7), project(0, 7)
    ], "url(#road)")
]

# Draw subtle road/grid lines on the platform.
for c in range(len(columns) + 1):
    a, b = project(c, 0), project(c, 7)
    svg.append(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="#536782" opacity=".22" stroke-width="1"/>')
for r in range(8):
    a, b = project(0, r), project(len(columns), r)
    svg.append(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="#536782" opacity=".22" stroke-width="1"/>')

# Back-to-front ordering preserves the isometric depth.
for row, col in sorted(((r, c) for r in range(7) for c in range(len(columns))), key=lambda rc: rc[0] + rc[1]):

        count = columns[col][row]
        x, y = project(col, row)
        height = 5 if count == 0 else 22 + 112 * (count / peak) ** 0.72
        top_y = y - height
        A = (x, top_y)
        B = (x + half_w, top_y + depth / 2)
        C = (x, top_y + depth)
        D = (x - half_w, top_y + depth / 2)
        A0 = (x, y)
        B0 = (x + half_w, y + depth / 2)
        C0 = (x, y + depth)
        D0 = (x - half_w, y + depth / 2)

        if count == 0:
            roof, left, right = "#24334b", "#17243a", "#1c2b43"
        else:
            ratio = count / peak
            if ratio > .72:
                roof, left, right = "#d7ff55", "#548e73", "#8acb78"
            elif ratio > .4:
                roof, left, right = "#42d6a0", "#1e806f", "#2ba88a"
            else:
                roof, left, right = "#3999b9", "#205477", "#286b91"

        svg.append('<g>')
        svg.append(poly([D, C, C0, D0], left))
        svg.append(poly([B, C, C0, B0], right))
        svg.append(poly([A, B, C, D], roof))

        # Lit windows on the two visible faces.
        if count > 0 and height > 32:
            rows_of_windows = min(5, int(height // 22))
            for wi in range(rows_of_windows):
                wy = top_y + 17 + wi * 19
                if wy < y - 4:
                    svg.append(
                        f'<path d="M{x-8} {wy+depth/2:.1f}l5 -2.8 '
                        f'M{x+4} {wy+depth/2:.1f}l5 -2.8" '
                        f'stroke="#e8ffad" stroke-width="2" opacity=".72"/>'
                    )
                    svg.append(
                        f'<path d="M{x+7} {wy+depth/2:.1f}l5 2.8" '
                        f'stroke="#d7ff8a" stroke-width="2" opacity=".5"/>'
                    )
        if count > 0:
            svg.append(
                f'<circle cx="{x}" cy="{top_y+depth/2:.1f}" r="2.2" '
                f'fill="#f4ff9a" filter="url(#softGlow)"><animate '
                f'attributeName="opacity" values=".45;1;.45" dur="{2 + (col+row)%4}s" '
                f'repeatCount="indefinite"/></circle>'
            )
        svg.append('</g>')

# Small stars and a concise legend.
for i in range(45):
    x = (i * 173 + 71) % W
    y = (i * 47 + 18) % 175
    svg.append(
        f'<circle cx="{x}" cy="{y}" r="1.2" fill="#dbe8ff" opacity=".55">'
        f'<animate attributeName="opacity" values=".15;.8;.15" '
        f'dur="{2 + i%4}s" repeatCount="indefinite"/></circle>'
    )

svg.append(
    f'<text x="42" y="600" fill="#aab8d1" font-family="monospace" font-size="14">'
    f'{active_days} active days · taller buildings mean more contributions · updated daily</text>'
)
svg.append('</svg>')

os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
with open(output, "w", encoding="utf-8") as file:
    file.write("".join(svg))
print("Generated", output)
