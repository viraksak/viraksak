"""
Space Shooter GitHub Contribution Graph Generator
=================================================
Fetches the live GitHub contribution calendar for `viraksak` and generates
an animated Space Shooter SVG (`assets/contribution-shooter.svg`).
"""

import os
import random
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

LEVEL_COLORS = {
    0: "#161b22",
    1: "#0e4429",
    2: "#006d32",
    3: "#26a641",
    4: "#39d353",
}


def fetch_contributions(username="viraksak"):
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")

    # Match <td ... data-date="YYYY-MM-DD" ... data-level="N" ...> in either attribute order
    cells = {}
    for m in re.finditer(r"<td\b[^>]*>", html):
        tag = m.group(0)
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        lm = re.search(r'data-level="(\d)"', tag)
        if dm and lm:
            cells[dm.group(1)] = int(lm.group(1))

    if not cells:
        raise RuntimeError("Could not parse contribution cells from GitHub")

    sorted_dates = sorted(cells.keys())
    # Align first date to Sunday-based column index (GitHub grid: 0=Sun..6=Sat)
    first_dt = datetime.strptime(sorted_dates[0], "%Y-%m-%d")
    start_dow = (first_dt.weekday() + 1) % 7  # Sun=0..Sat=6

    grid = []
    for idx, d in enumerate(sorted_dates):
        pos = start_dow + idx
        col = pos // 7
        row = pos % 7
        grid.append((col, row, cells[d]))
    return grid


def generate_shooter_svg(username="viraksak", output_path="assets/contribution-shooter.svg"):
    grid = fetch_contributions(username)
    max_col = max(c for c, _, _ in grid)
    num_cols = max_col + 1

    W, H = 880, 232
    cell_size = 11.5
    gap = 3.5
    step = cell_size + gap
    grid_w = num_cols * step - gap
    ox = (W - grid_w) / 2.0
    oy = 22.0

    random.seed(42)
    lines = []
    lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%">')
    lines.append("  <defs>")
    lines.append('    <linearGradient id="shipBody" x1="0" y1="0" x2="0" y2="1">')
    lines.append('      <stop offset="0%" stop-color="#60a5fa"/>')
    lines.append('      <stop offset="100%" stop-color="#2563eb"/>')
    lines.append("    </linearGradient>")
    lines.append('    <linearGradient id="flame" x1="0" y1="0" x2="0" y2="1">')
    lines.append('      <stop offset="0%" stop-color="#fbbf24"/>')
    lines.append('      <stop offset="100%" stop-color="#ea580c"/>')
    lines.append("    </linearGradient>")
    lines.append("  </defs>")

    lines.append("  <style>")
    lines.append("    @keyframes shipPatrol {")
    lines.append(f"      0%   {{ transform: translate({ox + 60:.1f}px, 186px); }}")
    lines.append(f"      25%  {{ transform: translate({ox + grid_w * 0.35:.1f}px, 186px); }}")
    lines.append(f"      50%  {{ transform: translate({ox + grid_w * 0.78:.1f}px, 186px); }}")
    lines.append(f"      75%  {{ transform: translate({ox + grid_w * 0.45:.1f}px, 186px); }}")
    lines.append(f"      100% {{ transform: translate({ox + 60:.1f}px, 186px); }}")
    lines.append("    }")
    lines.append("    @keyframes laserUp {")
    lines.append("      0%   { transform: translateY(0px); opacity: 0; }")
    lines.append("      10%  { opacity: 1; }")
    lines.append("      85%  { opacity: 1; }")
    lines.append("      100% { transform: translateY(-135px); opacity: 0; }")
    lines.append("    }")
    lines.append("    @keyframes targetPulse {")
    lines.append("      0%, 100% { stroke-opacity: 0.45; }")
    lines.append("      50% { stroke-opacity: 0.95; }")
    lines.append("    }")
    lines.append("    .ship { will-change: transform; animation: shipPatrol 14s ease-in-out infinite; }")
    lines.append("    .laser1 { will-change: transform, opacity; animation: laserUp 1.4s linear infinite; }")
    lines.append("    .laser2 { will-change: transform, opacity; animation: laserUp 1.4s linear 0.7s infinite; }")
    lines.append("    .reticle { animation: targetPulse 2.4s ease-in-out infinite; }")
    lines.append("  </style>")

    # Background card
    lines.append(f'  <rect width="{W}" height="{H}" rx="12" fill="#0d1117"/>')

    # Subtle space stars
    lines.append('  <g fill="#64748b">')
    for _ in range(28):
        sx = random.randint(12, W - 12)
        sy = random.randint(10, H - 10)
        sr = round(random.uniform(0.6, 1.2), 2)
        op = round(random.uniform(0.25, 0.65), 2)
        lines.append(f'    <circle cx="{sx}" cy="{sy}" r="{sr}" opacity="{op}"/>')
    lines.append("  </g>")

    # Contribution Grid Squares
    high_cells = []
    lines.append("  <g>")
    for col, row, lvl in grid:
        x = ox + col * step
        y = oy + row * step
        fill = LEVEL_COLORS.get(lvl, "#161b22")
        lines.append(f'    <rect x="{x:.1f}" y="{y:.1f}" width="{cell_size}" height="{cell_size}" rx="2.5" fill="{fill}"/>')
        if lvl >= 3:
            high_cells.append((x, y, lvl))
    lines.append("  </g>")

    # Target reticles around select active cells (matching reference)
    random.seed(7)
    reticle_cells = random.sample(high_cells, min(5, len(high_cells))) if high_cells else []
    for rx, ry, _ in reticle_cells:
        cx = rx + cell_size / 2
        cy = ry + cell_size / 2
        lines.append(f'  <circle class="reticle" cx="{cx:.1f}" cy="{cy:.1f}" r="9.5" fill="none" stroke="#4ade80" stroke-width="1.6"/>')

    # Small glowing green shot-pellets along the lower lane (matching reference)
    pellet_y = oy + 7 * step + 22
    for px_frac, op in [(0.14, 0.35), (0.17, 0.35), (0.20, 0.35), (0.39, 0.9), (0.56, 0.8), (0.59, 0.8), (0.69, 0.75), (0.87, 0.85)]:
        px = ox + grid_w * px_frac
        lines.append(f'  <circle cx="{px:.1f}" cy="{pellet_y:.1f}" r="3.2" fill="#4ade80" opacity="{op}"/>')

    # Animated Spaceship + Twin Lasers
    lines.append('  <g class="ship">')
    # Lasers firing up from ship nose
    lines.append('    <circle class="laser1" cx="0" cy="-18" r="2.8" fill="#4ade80"/>')
    lines.append('    <circle class="laser2" cx="0" cy="-18" r="2.8" fill="#86efac"/>')
    # Thruster flame
    lines.append('    <polygon points="-4,14 4,14 0,25" fill="url(#flame)"/>')
    # Left & Right Wings
    lines.append('    <polygon points="-11,8 -19,16 -7,12" fill="#2563eb"/>')
    lines.append('    <polygon points="11,8 19,16 7,12" fill="#2563eb"/>')
    # Main fuselage
    lines.append('    <polygon points="0,-16 12,12 4,9 -4,9 -12,12" fill="url(#shipBody)"/>')
    # Cockpit dot
    lines.append('    <circle cx="0" cy="-1" r="3.2" fill="#e0f2fe"/>')
    lines.append("  </g>")

    lines.append("</svg>")

    svg_text = "\n".join(lines)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg_text)
    ET.fromstring(svg_text)
    print(f"Generated {output_path} ({len(grid)} cells, {num_cols} cols, XML valid)")


def generate_profile_signal_svg(username="viraksak", output_path="assets/profile-signal.svg"):
    import json

    u = json.loads(urllib.request.urlopen(f"https://api.github.com/users/{username}", timeout=15).read())
    repos_data = json.loads(urllib.request.urlopen(f"https://api.github.com/users/{username}/repos?per_page=100", timeout=15).read())
    stars = sum(r.get("stargazers_count", 0) for r in repos_data)
    repos = u.get("public_repos", 0)
    followers = u.get("followers", 0)

    # Parse total contributions from GitHub contributions page
    html = urllib.request.urlopen(
        urllib.request.Request(f"https://github.com/users/{username}/contributions", headers={"User-Agent": "Mozilla/5.0"}),
        timeout=15,
    ).read().decode("utf-8")
    cm = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html)
    contribs_str = cm.group(1) if cm else "0"
    contribs_int = int(contribs_str.replace(",", ""))

    def fmt_num(n):
        if n >= 1000:
            return f"{n/1000:.1f}K".replace(".0K", "K")
        return str(n)

    W, H = 880, 210
    cards = [
        ("Stars", fmt_num(stars), "#60a5fa", min(1.0, max(0.08, stars / 100.0))),
        ("Contributions", contribs_str, "#22d3ee", min(1.0, max(0.12, contribs_int / 1500.0))),
        ("Repos", str(repos), "#c084fc", min(1.0, max(0.12, repos / 50.0))),
        ("Followers", fmt_num(followers), "#4ade80", min(1.0, max(0.08, followers / 100.0))),
    ]

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%">',
        "  <defs>",
        '    <linearGradient id="sigBg" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#0a1220"/>',
        '      <stop offset="55%" stop-color="#071219"/>',
        '      <stop offset="100%" stop-color="#091510"/>',
        "    </linearGradient>",
        "  </defs>",
        "  <style>",
        '    .t-title { font-family: "Inter", "Segoe UI", system-ui, sans-serif; fill: #f8fafc; font-size: 20px; font-weight: 800; }',
        '    .t-sub { font-family: "Inter", "Segoe UI", system-ui, sans-serif; fill: #94a3b8; font-size: 11.5px; }',
        '    .t-lbl { font-family: "Inter", "Segoe UI", system-ui, sans-serif; fill: #94a3b8; font-size: 11px; font-weight: 500; }',
        '    .t-val { font-family: "Inter", "Segoe UI", system-ui, sans-serif; font-size: 26px; font-weight: 800; }',
        "  </style>",
        f'  <rect width="{W}" height="{H}" rx="16" fill="url(#sigBg)" stroke="#1e293b" stroke-width="1.5"/>',
        '  <rect x="16" y="16" width="848" height="178" rx="12" fill="#060b14" fill-opacity="0.55" stroke="#1e293b" stroke-width="1"/>',
        '  <text class="t-title" x="34" y="48">Profile Signal</text>',
        '  <text class="t-sub" x="34" y="68">Live GitHub stats</text>',
    ]

    cw, ch = 188, 92
    gap = 18
    start_x = 34
    cy = 84
    for i, (lbl, val, col, frac) in enumerate(cards):
        cx = start_x + i * (cw + gap)
        bar_w = cw - 32
        fill_w = max(10, bar_w * frac)
        lines.append(f'  <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="#080d17" stroke="#1e293b" stroke-width="1"/>')
        lines.append(f'  <text class="t-lbl" x="{cx + 16}" y="{cy + 24}">{lbl}</text>')
        lines.append(f'  <text class="t-val" x="{cx + 16}" y="{cy + 58}" fill="{col}">{val}</text>')
        lines.append(f'  <rect x="{cx + 16}" y="{cy + 72}" width="{bar_w}" height="5" rx="2.5" fill="#1e293b"/>')
        lines.append(f'  <rect x="{cx + 16}" y="{cy + 72}" width="{fill_w:.1f}" height="5" rx="2.5" fill="{col}"/>')

    lines.append("</svg>")
    out = "\n".join(lines)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(out)
    ET.fromstring(out)
    print(f"Generated {output_path} (XML valid)")


def generate_isometric_calendar_svg(username="viraksak", output_path="assets/contribution-3d.svg"):
    grid = fetch_contributions(username)
    max_col = max(c for c, _, _ in grid)
    num_cols = max_col + 1

    # Isometric 3D bar colors: (top, left, right)
    ISO_COLORS = {
        0: ("#161b22", "#10141a", "#0c1015"),
        1: ("#4ade80", "#22c55e", "#16a34a"),
        2: ("#22c55e", "#16a34a", "#15803d"),
        3: ("#16a34a", "#15803d", "#166534"),
        4: ("#39ff14", "#16a34a", "#14532d"),
    }
    HEIGHTS = {0: 2.0, 1: 8.0, 2: 16.0, 3: 26.0, 4: 38.0}

    W, H = 880, 340
    tile_w = 10.5
    tile_h = 5.4
    ox = 120.0
    oy = 148.0

    # Sort painter's order: back-to-front (col + row ascending)
    sorted_grid = sorted(grid, key=lambda item: (item[0] + item[1], item[0]))

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%">',
        "  <defs>",
        '    <linearGradient id="isoBg" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#070b14"/>',
        '      <stop offset="100%" stop-color="#0b1220"/>',
        "    </linearGradient>",
        "  </defs>",
        "  <style>",
        "    @keyframes isoWave { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }",
    ]
    for p in range(6):
        delay = round(p * 0.45, 2)
        lines.append(f"    .w{p} {{ will-change: transform; animation: isoWave 3.2s ease-in-out {delay}s infinite; }}")
    lines.extend([
        "  </style>",
        f'  <rect width="{W}" height="{H}" rx="16" fill="url(#isoBg)" stroke="#1e293b" stroke-width="1.5"/>',
    ])

    for col, row, lvl in sorted_grid:
        # Isometric projection: col goes down-right, row goes down-left (or col right-up, row down-right)
        # Matching reference: weeks go down-right, days go down-left
        cx = ox + col * (tile_w * 0.92) + row * (tile_w * 0.92)
        cy = oy + col * (tile_h * 0.52) - row * (tile_h * 0.52) + 42.0
        # Actually, let's keep it cleanly centered inside 880x340:
        # col in 0..52, row in 0..6:
        # x = 95 + col * 11.8 + row * 11.8
        # y = 135 + col * 3.1 - row * 5.8
        cx = 92.0 + col * 11.6 + row * 11.6
        cy = 128.0 + col * 3.2 - row * 5.6

        bh = HEIGHTS.get(lvl, 2.0)
        c_top, c_left, c_right = ISO_COLORS.get(lvl, ISO_COLORS[0])

        dx = 5.4
        dy = 2.8

        # Base diamond at y=cy, extruded up by bh
        top_y = cy - bh
        # Top face
        p_top = f"{cx:.1f},{top_y - dy:.1f} {cx + dx:.1f},{top_y:.1f} {cx:.1f},{top_y + dy:.1f} {cx - dx:.1f},{top_y:.1f}"
        # Left face
        p_left = f"{cx - dx:.1f},{top_y:.1f} {cx:.1f},{top_y + dy:.1f} {cx:.1f},{cy + dy:.1f} {cx - dx:.1f},{cy:.1f}"
        # Right face
        p_right = f"{cx:.1f},{top_y + dy:.1f} {cx + dx:.1f},{top_y:.1f} {cx + dx:.1f},{cy:.1f} {cx:.1f},{cy + dy:.1f}"

        if lvl > 0:
            w_cls = f' class="w{(col // 3) % 6}"'
            lines.append(f"  <g{w_cls}>")
            lines.append(f'    <polygon points="{p_left}" fill="{c_left}"/>')
            lines.append(f'    <polygon points="{p_right}" fill="{c_right}"/>')
            lines.append(f'    <polygon points="{p_top}" fill="{c_top}"/>')
            lines.append("  </g>")
        else:
            lines.append(f'  <polygon points="{p_top}" fill="{c_top}" stroke="#0d1117" stroke-width="0.4"/>')

    lines.append("</svg>")
    out = "\n".join(lines)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(out)
    ET.fromstring(out)
    print(f"Generated {output_path} ({len(grid)} 3D cells, XML valid)")


def generate_github_pulse_svg(username="viraksak", output_path="assets/github-pulse.svg"):
    import json

    repos = json.loads(urllib.request.urlopen(f"https://api.github.com/users/{username}/repos?per_page=100", timeout=15).read())
    lang_totals = {}
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        size = r.get("size", 0)
        if lang and size > 0:
            lang_totals[lang] = lang_totals.get(lang, 0) + size

    LANG_COLORS = {
        "Python": "#38bdf8",
        "Jupyter Notebook": "#f59e0b",
        "TypeScript": "#3b82f6",
        "JavaScript": "#facc15",
        "HTML": "#f97316",
        "CSS": "#a855f7",
        "C++": "#ec4899",
        "C": "#64748b",
        "Java": "#ef4444",
    }
    total_size = max(1, sum(lang_totals.values()))
    top_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:5]

    grid = fetch_contributions(username)
    last_30 = [lvl for _, _, lvl in grid[-30:]]
    active_days = sum(1 for v in last_30 if v > 0)

    W, H = 880, 215
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%">',
        "  <defs>",
        '    <linearGradient id="pulseBg" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#070b14"/>',
        '      <stop offset="100%" stop-color="#0b1220"/>',
        "    </linearGradient>",
        '    <linearGradient id="waveFill" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.40"/>',
        '      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.02"/>',
        "    </linearGradient>",
        "  </defs>",
        "  <style>",
        '    .p-title { font-family: "Inter", "Segoe UI", system-ui, sans-serif; fill: #f8fafc; font-size: 14px; font-weight: 700; }',
        '    .p-sub { font-family: "Inter", "Segoe UI", system-ui, sans-serif; fill: #64748b; font-size: 11px; font-weight: 500; }',
        '    .p-lbl { font-family: "Inter", "Segoe UI", system-ui, sans-serif; fill: #cbd5e1; font-size: 11.5px; font-weight: 600; }',
        '    .p-pct { font-family: "Inter", "Segoe UI", system-ui, sans-serif; fill: #94a3b8; font-size: 11px; }',
        "  </style>",
        f'  <rect width="{W}" height="{H}" rx="16" fill="url(#pulseBg)" stroke="#1e293b" stroke-width="1.5"/>',
        '  <rect x="20" y="20" width="412" height="175" rx="12" fill="#0d1322" stroke="#1e293b" stroke-width="1"/>',
        '  <text class="p-title" x="38" y="46">Top Languages</text>',
        '  <text class="p-sub" x="414" y="46" text-anchor="end">By repo codebase</text>',
    ]

    bx, by, bw, bh = 38, 62, 376, 10
    lines.append(f'  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" fill="#1e293b"/>')
    cur_x = bx
    for lang, sz in top_langs:
        seg_w = max(6.0, bw * (sz / total_size))
        if cur_x + seg_w > bx + bw:
            seg_w = max(0.0, bx + bw - cur_x)
        col = LANG_COLORS.get(lang, "#38bdf8")
        lines.append(f'  <rect x="{cur_x:.1f}" y="{by}" width="{seg_w:.1f}" height="{bh}" rx="3" fill="{col}"/>')
        cur_x += seg_w

    for i, (lang, sz) in enumerate(top_langs):
        col = LANG_COLORS.get(lang, "#38bdf8")
        pct = sz * 100.0 / total_size
        lx = 38 + (i % 2) * 190
        ly = 98 + (i // 2) * 28
        lines.append(f'  <circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{col}"/>')
        lines.append(f'  <text class="p-lbl" x="{lx + 16}" y="{ly}">{lang}</text>')
        lines.append(f'  <text class="p-pct" x="{lx + 165}" y="{ly}" text-anchor="end">{pct:.1f}%</text>')

    rx, ry, rw, rh = 448, 20, 412, 175
    lines.append(f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="#0d1322" stroke="#1e293b" stroke-width="1"/>')
    lines.append(f'  <text class="p-title" x="{rx + 18}" y="{ry + 26}">30-Day Activity Pulse</text>')
    lines.append(f'  <text class="p-sub" x="{rx + rw - 18}" y="{ry + 26}" text-anchor="end">{active_days}/30 active days</text>')

    gx0, gy0 = rx + 20, ry + 152
    gw, gh = rw - 40, 82
    pts = []
    for i, lvl in enumerate(last_30):
        px = gx0 + (i / max(1, len(last_30) - 1)) * gw
        py = gy0 - (lvl / 4.0) * gh
        pts.append((px, py))

    for frac in (0.0, 0.5, 1.0):
        gy = gy0 - frac * gh
        lines.append(f'  <line x1="{gx0}" y1="{gy:.1f}" x2="{gx0 + gw}" y2="{gy:.1f}" stroke="#1e293b" stroke-width="1" stroke-dasharray="3 4"/>')

    poly_pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    area_pts = f"{gx0:.1f},{gy0:.1f} {poly_pts} {gx0 + gw:.1f},{gy0:.1f}"
    lines.append(f'  <polygon points="{area_pts}" fill="url(#waveFill)"/>')
    lines.append(f'  <polyline points="{poly_pts}" fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>')
    for px, py in pts:
        lines.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="2.5" fill="#a855f7" stroke="#0d1322" stroke-width="1"/>')

    lines.append("</svg>")
    out = "\n".join(lines)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(out)
    ET.fromstring(out)
    print(f"Generated {output_path} (XML valid)")


if __name__ == "__main__":
    generate_shooter_svg()
    generate_profile_signal_svg()
    generate_isometric_calendar_svg()
    generate_github_pulse_svg()
