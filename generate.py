#!/usr/bin/env python3
"""Generate Arshad Abbasia's GitHub profile v3 from systems.yaml.

Deterministic: no timestamps, no randomness, fixed ordering, fixed float
formatting. Running twice must produce byte-identical outputs.
Emits: assets/hero.svg, assets/hero-light.svg, assets/systems.svg,
assets/systems-light.svg, README.md (all in this dir).
Only stdlib + PyYAML. No network access at generation time.

Layout rules (whipster rebuild round 5, 2026-12-07):
- Hero: real OSM ferry route (ref 33, 18 vertices, 11.5 km) in a map panel
  with named endpoints, a faint real OSM coastline behind it, and a scale
  — never a decorative sine wave captioned as data. NO ferry pictogram:
  rounds 2-4 proved every drawn ferry reads as a blob / slab / toy bus.
  The ferry is a dot + heading tick at 75% along the route, labelled FERRY.
- The hero is STATIC: no SMIL/CSS animation. Round 2 proved an animated
  frame screenshots at a random instant and reads as a bug. Motion lives
  in the films and in the generator + Action re-rendering, not the poster.
- Chips: TWO, outlined (not amber-filled — amber everywhere competed with
  the name), each carrying its qualifier IN the pill ("of 154 listed";
  "caught a 35% longer plan" — the offshore proof, anchored).
- Gates: ONE stepped gate bar (7 segments, rising heights, bottom-aligned),
  not seven identical buttons that read as keyboard keys. The definition
  line is full-contrast ink, never tiny grey.
- Systems rows carry NO icons at all: rounds 2-4 proved every drawn mark
  reads as a doodle (paper plane, worm, tripod, target). Proof numbers
  carry the row. In-progress rows are intentional: dashed AMBER border +
  amber outline pill, not greyed-out / dead.
- Light mode is a real light design: darker secondary text, thicker route,
  higher-contrast sub-pills — not a palette swap.
- Section logos: never Python as a header icon; sections with no distinctive
  logo get no logo row at all.
- Plate: NO plate in the hero slot (round 4: cropped plate still dwarfed
  the hero and its caption was builder meta-commentary). All four plates
  live in the plates table below, in portfolio voice.
- No truncation anywhere: descriptions are word-wrapped to two lines; if a
  description does not fit, generate.py warns loudly and the source text in
  systems.yaml must be shortened instead.
- The Markdown systems list is the real content; the systems SVG is a
  visual summary (at 390px wide SVG text scales to ~5px and is unreadable).
"""
import base64
import html
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent

# Dark: amber-black evidence form. Light: a real light design.
DARK = {
    "bg": "#0d0b07", "panel": "#171208", "panel_muted": "#100d06",
    "ink": "#f2ead8",
    "muted": "#a89880", "amber": "#e8a33d", "amber_fill": "#e8a33d",
    "gate_text": "#171208", "line": "#3a2f1d", "grid": "#241c0e",
    "logo": "e8a33d", "chip_bg": "#241c0e", "chip_text": "#f2ead8",
    "coast": "#5a4f38", "route_w": 3,
}
LIGHT = {
    "bg": "#f7f1de", "panel": "#fffdf4", "panel_muted": "#efe8d2",
    "ink": "#1a1408",
    # Round 5: secondary text darkened (#5c4f38 -> #453a24) — the old
    # muted washed out on parchment in both hero and systems.
    "muted": "#453a24", "amber": "#7a5200", "amber_fill": "#8a5a00",
    "gate_text": "#f7f1de", "line": "#c9b992", "grid": "#ddd2b8",
    # Light logos keep the amber fill (dark amber), never black ink:
    # black-ink logos rendered as unreadable blobs in the round-2 shots.
    "logo": "8a5a00", "chip_bg": "#e6d9b4", "chip_text": "#1a1408",
    "coast": "#8a7a5c", "route_w": 3.5,
}

# Map panel geometry (hero, right). The route is projected into MAP_BOX
# with a 16 px inset so endpoint dots and their labels never touch the
# panel edge or the header (round-4 fault: MOLDE dot half-clipped, header
# colliding with the MOLDE label).
MAP_BOX = (672, 40, 196, 196)  # x, y, w, h inside the hero map panel
MAP_INSET = 16


def project_route(points, coast=None):
    """Fit UTM points into MAP_BOX, true aspect, with inset.

    Returns (svg_path, pts, transform) where transform maps a UTM point
    to SVG coords with the same scale/offset — the coastline uses it too,
    so route and coastline share one true projection.
    """
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    bx, by, bw, bh = MAP_BOX
    iw, ih = bw - 2 * MAP_INSET, bh - 2 * MAP_INSET
    scale = min(iw / (max(xs) - min(xs)), ih / (max(ys) - min(ys)))
    w = (max(xs) - min(xs)) * scale
    h = (max(ys) - min(ys)) * scale
    ox = bx + MAP_INSET + (iw - w) / 2
    oy = by + MAP_INSET + (ih - h) / 2
    minx, maxy = min(xs), max(ys)

    def tf(p):
        return (ox + (p[0] - minx) * scale, oy + (maxy - p[1]) * scale)

    pts = [tf(p) for p in points]
    d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    coast_d = []
    if coast:
        for seg in coast:
            cpts = [tf(p) for p in seg]
            coast_d.append(
                "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in cpts)
            )
    return d, pts, tf, coast_d


def point_along(pts, frac):
    """Point + tangent angle (deg, SVG coords, 0=east, +clockwise) at frac of polyline."""
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    target = total * frac
    run = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if run + seg >= target:
            t = (target - run) / seg if seg else 0
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t
            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            return (x, y), ang
        run += seg
    return pts[-1], 0.0


LOGO_DIR = ROOT / "assets" / "logos"


def logo_uri(slug, color):
    """Simple Icons logo as a data URI, recoloured to the theme colour."""
    raw = (LOGO_DIR / f"{slug}.svg").read_text().replace("#e8a33d", f"#{color}")
    return "data:image/svg+xml;base64," + base64.b64encode(raw.encode()).decode()


def esc(s):
    return html.escape(str(s), quote=True)


def wrap_two_lines(text, width=84):
    """Word-wrap to at most two lines. Returns (line1, line2) or raises."""
    words = str(text).split()
    lines = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if len(trial) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        raise ValueError(
            f"description does not fit two lines ({len(lines)} lines): {text!r} "
            "— shorten the source text in systems.yaml, never truncate"
        )
    while len(lines) < 2:
        lines.append("")
    return lines[0], lines[1]


def hero_svg(profile, route, light=False):
    c = LIGHT if light else DARK
    path_d, pts, _tf, coast_d = project_route(
        route["points"], route.get("coastline")
    )
    # Ferry position: 55% along the route, on the long open-water leg.
    # NO pictogram (rounds 2-4: every drawn ferry read as a blob / slab /
    # toy bus). A dot + heading tick, labelled FERRY to the RIGHT of the
    # dot, in the panel's empty space. Round 5 first pass put the ferry
    # at 75% (kinked north half) with a perpendicular label offset — the
    # label landed on top of MOLDE. The open-water leg is empty to its
    # right, so the label goes there, with a short leader from the dot.
    (fx, fy), fang = point_along(pts, 0.55)
    rad = math.radians(fang)
    tick_x, tick_y = fx + 16 * math.cos(rad), fy + 16 * math.sin(rad)
    lx, ly = fx + 18, fy + 4
    molde = pts[-1]      # north end: Molde ferjekai
    furneset = pts[0]    # south end: Furneset ferjekai
    # --- chips: TWO, outlined, qualifier IN the pill. Amber-filled pills
    # competed with the name (round 4); "49 tools used" alone overclaimed
    # (qualifier "of 154 listed" was only in the footer); "35% fault
    # caught" was unanchored — it is the offshore proof: a plan 35%
    # longer than the solver's objective, caught by the gates.
    chips = [
        (40, 214, "49 tools used · of 154 listed"),
        (266, 278, "4 gates · caught a 35% longer plan"),
    ]
    chip_svg = "".join(
        f'<rect x="{x}" y="158" width="{w}" height="30" rx="15" fill="{c["panel"]}" '
        f'stroke="{c["amber_fill"]}" stroke-width="1.5"/>'
        f'<text x="{x + w // 2}" y="178" font-family="sans-serif" font-size="12.5" '
        f'font-weight="bold" fill="{c["ink"]}" text-anchor="middle">{esc(t)}</text>'
        for x, w, t in chips
    )
    # --- gates: ONE stepped bar, not seven identical buttons (round 4:
    # they read as keyboard keys). Seven segments, rising heights,
    # bottom-aligned at y=260, one continuous progression. Definition
    # line is full-contrast ink at 12px, never tiny grey.
    gate_bar = ""
    for i in range(7):
        h = 22 + i * 2  # 22..34
        x = 40 + i * 82
        gate_bar += (
            f'<rect x="{x}" y="{260 - h}" width="78" height="{h}" rx="3" '
            f'fill="{c["amber_fill"]}"/>'
            f'<text x="{x + 39}" y="{260 - h // 2 + 4}" font-family="sans-serif" '
            f'font-size="12" font-weight="bold" fill="{c["gate_text"]}" '
            f'text-anchor="middle">G{i}</text>'
        )
    gate_bar += (
        f'<rect x="40" y="260" width="574" height="2" fill="{c["line"]}"/>'
    )
    # --- coastline: real OSM coastline, faint, clipped to the map box,
    # drawn BEFORE the route so the route sits on top. Same projection.
    bx, by, bw, bh = MAP_BOX
    coast_svg = "".join(
        f'<path d="{d}" fill="none" stroke="{c["coast"]}" stroke-width="1" opacity="0.55"/>'
        for d in coast_d
    )
    # --- route: 3px stroke (3.5px in light — the thin brown line washed
    # out on cream in round 4). Vertex dots on all 18 vertices.
    vertex_dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="{c["amber_fill"]}" '
        f'stroke="{c["bg"]}" stroke-width="1"/>'
        for x, y in pts[1:-1]
    )
    logos = "".join(
        f'<image href="{logo_uri(slug, c["logo"])}" '
        f'x="{40 + j * 38}" y="112" width="28" height="28"/>'
        for j, slug in enumerate(["python", "blender"])
    )
    # Round 5: 1px #3a2f1d outer stroke kept — the dark hero/systems bled
    # into GitHub dark (#0d0b07 vs #0d1117) with no edge (round 3).
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="320" viewBox="0 0 900 320" role="img" aria-label="Arshad Abbasia — real ferry route, proof chips, gates G0-G6">
<rect width="900" height="320" fill="{c["bg"]}" stroke="#3a2f1d" stroke-width="1"/>
<text x="40" y="54" font-family="sans-serif" font-size="40" font-weight="bold" fill="{c["ink"]}">{esc(profile["name"])}</text>
<text x="40" y="82" font-family="sans-serif" font-size="14" fill="{c["amber"]}">{esc(profile["tagline"])}</text>
<text x="40" y="108" font-family="sans-serif" font-size="12.5" fill="{c["muted"]}">paper · solve · simulate · gates · film, on real Norwegian maps</text>
{logos}
<text x="126" y="132" font-family="sans-serif" font-size="11" fill="{c["muted"]}">Python · Blender — the stack that runs</text>
{chip_svg}
<text x="40" y="214" font-family="sans-serif" font-size="12" font-weight="bold" fill="{c["ink"]}">GATES G0–G6 — schema · baseline · feasibility · closed-loop · provenance · offline · straddle</text>
{gate_bar}
<text x="40" y="296" font-family="sans-serif" font-size="13" font-weight="bold" fill="{c["ink"]}">reproduce first, pictures last — no number reaches a film, a post, or a table until it has passed a gate</text>
<rect x="660" y="12" width="220" height="296" rx="8" fill="{c["panel"]}" stroke="{c["line"]}"/>
<text x="676" y="32" font-family="monospace" font-size="10" letter-spacing="1" fill="{c["muted"]}">REAL ROUTE · OSM REF 33</text>
<clipPath id="mapclip"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}"/></clipPath>
<g clip-path="url(#mapclip)">{coast_svg}</g>
<path d="{path_d}" fill="none" stroke="{c["amber"]}" stroke-width="{c["route_w"]}" stroke-linejoin="round" stroke-linecap="round"/>
{vertex_dots}
<circle cx="{molde[0]:.1f}" cy="{molde[1]:.1f}" r="5" fill="{c["amber_fill"]}" stroke="{c["bg"]}" stroke-width="1.5"/>
<circle cx="{furneset[0]:.1f}" cy="{furneset[1]:.1f}" r="5" fill="{c["amber_fill"]}" stroke="{c["bg"]}" stroke-width="1.5"/>
<circle cx="{fx:.1f}" cy="{fy:.1f}" r="5" fill="{c["amber_fill"]}" stroke="{c["bg"]}" stroke-width="1.5"/>
<line x1="{fx:.1f}" y1="{fy:.1f}" x2="{tick_x:.1f}" y2="{tick_y:.1f}" stroke="{c["ink"]}" stroke-width="2.5" stroke-linecap="round"/>
<line x1="{fx + 5:.1f}" y1="{fy:.1f}" x2="{lx - 2:.1f}" y2="{ly:.1f}" stroke="{c["muted"]}" stroke-width="1"/>
<text x="{lx:.1f}" y="{ly:.1f}" font-family="sans-serif" font-size="9.5" font-weight="bold" fill="{c["ink"]}">FERRY</text>
<text x="{molde[0] - 10:.1f}" y="{molde[1] + 4:.1f}" font-family="sans-serif" font-size="10" font-weight="bold" fill="{c["ink"]}" text-anchor="end">MOLDE</text>
<text x="{furneset[0] + 10:.1f}" y="{furneset[1] + 4:.1f}" font-family="sans-serif" font-size="10" font-weight="bold" fill="{c["ink"]}">FURNESET</text>
<line x1="676" y1="252" x2="692" y2="252" stroke="{c["amber"]}" stroke-width="{c["route_w"]}" stroke-linecap="round"/>
<text x="698" y="256" font-family="sans-serif" font-size="10" fill="{c["muted"]}">open-water leg · 6.9 km</text>
<text x="676" y="286" font-family="sans-serif" font-size="10.5" fill="{c["ink"]}">Molde – Furneset · {route["length_km"]} km · {route["duration"]}</text>
<text x="676" y="302" font-family="sans-serif" font-size="10" fill="{c["muted"]}">OSM ferry route ref 33 · {route["vertices"]} vertices</text>
</svg>
"""


def systems_svg(systems, counts, light=False):
    c = LIGHT if light else DARK
    rows = []
    y = 36
    # Round 5: NO icons at all. Rounds 2-4 proved every drawn mark reads
    # as a doodle at row scale (paper plane, worm, tripod, target) and
    # none is a true logo. The proof number carries the row; the text
    # moves left to x=42 where the mark used to sit.
    for i, s in enumerate(systems, 1):
        line1, line2 = wrap_two_lines(s["short"])
        in_prog = bool(s.get("in_progress"))
        if in_prog:
            # In-progress is INTENTIONAL now: dashed AMBER border + amber
            # outline pill (round 4: grey bar/icon/text + outline-only
            # pill read as dead/broken, not in progress).
            panel = c["panel"]
            bar = c["amber_fill"]
            name_fill = c["ink"]
            title_fill = c["amber"]
            border = (
                f' stroke="{c["amber_fill"]}" stroke-width="1.5" '
                f'stroke-dasharray="6 4"'
            )
            proof = (
                f'<rect x="648" y="{y + 16}" width="212" height="30" rx="15" '
                f'fill="none" stroke="{c["amber_fill"]}" stroke-width="1.5"/>'
                f'<text x="754" y="{y + 36}" font-family="sans-serif" font-size="12" '
                f'font-weight="bold" fill="{c["amber"]}" text-anchor="middle">IN PROGRESS</text>'
            )
            status = (
                f'<rect x="648" y="{y + 54}" width="212" height="24" rx="12" '
                f'fill="none" stroke="{c["amber_fill"]}" stroke-width="1.5"/>'
                f'<text x="754" y="{y + 70}" font-family="sans-serif" font-size="10.5" '
                f'fill="{c["amber"]}" text-anchor="middle">{esc(s["status"])}</text>'
            )
        else:
            panel = c["panel"]
            bar = c["amber_fill"]
            name_fill = c["ink"]
            title_fill = c["amber"]
            border = f' stroke="{c["line"]}"'
            proof = (
                f'<rect x="648" y="{y + 16}" width="212" height="30" rx="15" fill="{c["amber_fill"]}"/>'
                f'<text x="754" y="{y + 36}" font-family="sans-serif" font-size="12.5" font-weight="bold" fill="{c["gate_text"]}" text-anchor="middle">{esc(s["proof_number"])}</text>'
            )
            status = (
                f'<rect x="648" y="{y + 54}" width="212" height="24" rx="12" fill="{c["chip_bg"]}"/>'
                f'<text x="754" y="{y + 70}" font-family="sans-serif" font-size="10.5" fill="{c["chip_text"]}" text-anchor="middle">{esc(s["status"])}</text>'
            )
        rows.append(
            f'<rect x="20" y="{y}" width="860" height="104" rx="6" fill="{panel}"{border}/>'
            f'<rect x="20" y="{y}" width="6" height="104" fill="{bar}"/>'
            f'<text x="42" y="{y + 32}" font-family="sans-serif" font-size="16" font-weight="bold" fill="{name_fill}">{i}. {esc(s["name"])}</text>'
            f'<text x="42" y="{y + 54}" font-family="sans-serif" font-size="12.5" fill="{title_fill}">{esc(s["title"])}</text>'
            f'<text x="42" y="{y + 76}" font-family="sans-serif" font-size="11.5" fill="{c["muted"]}">{esc(line1)}</text>'
            f'<text x="42" y="{y + 92}" font-family="sans-serif" font-size="11.5" fill="{c["muted"]}">{esc(line2)}</text>'
            f'{proof}'
            f'{status}'
        )
        y += 116
    footer_y = y + 8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="676" viewBox="0 0 900 676" role="img" aria-label="Five systems, one proof number in every row">
<rect width="900" height="676" fill="{c["bg"]}" stroke="#3a2f1d" stroke-width="1"/>
<text x="20" y="24" font-family="sans-serif" font-size="12" font-weight="bold" letter-spacing="1" fill="{c["ink"]}">THE SYSTEMS — ONE PROOF NUMBER IN EVERY ROW</text>
{''.join(rows)}
<text x="20" y="{footer_y + 18}" font-family="sans-serif" font-size="12" font-weight="bold" fill="{c["ink"]}">5 systems · {counts['offshore_used']} tools used in offshore · {counts['nora_wired']} wired in NORA · gates 0–4 + G0–G6</text>
<text x="20" y="{footer_y + 38}" font-family="sans-serif" font-size="10.5" fill="{c["muted"]}">10 public repos · as of {counts['as_of']} — the work is the argument, not the star count</text>
</svg>
"""


def logo_row(logos):
    # Fault 10: the Python logo headed 7 of 9 sections. Section logos are
    # now per-section and distinctive; Python is banned here outright —
    # it already appears once, in the hero stack row.
    if "python" in logos:
        raise ValueError(
            "section logos must not include python — it headed 7 of 9 "
            f"sections in round 2: {logos!r}"
        )
    parts = []
    for slug in logos:
        parts.append(
            f'<img src="https://cdn.simpleicons.org/{slug}/e8a33d" width="28" '
            f'title="{slug}" alt="{slug} logo" />'
        )
    return " ".join(parts)


def readme(data):
    p = data["profile"]
    c = data["honest_counts"]
    lines = []
    lines.append(f"# {p['name']}")
    lines.append("")
    lines.append(f"**{p['tagline']}**")
    lines.append("")
    lines.append("I build working systems for transport and logistics — not slideware. "
                 "Each one below runs end to end, on real Norwegian geography and data "
                 "where it claims to, and says plainly where it does not.")
    lines.append("")
    lines.append(f"> **Rule I work by:** {p['rule']}")
    lines.append("")
    lines.append('<picture>')
    lines.append('  <source media="(prefers-color-scheme: dark)" srcset="assets/hero.svg" />')
    lines.append('  <img alt="Arshad Abbasia — real ferry route, proof chips, gates G0-G6" src="assets/hero-light.svg" />')
    lines.append("</picture>")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Systems at a glance")
    lines.append("")
    lines.append("Five systems, one proof number each. The full story of each is under "
                 "The systems below; the tools behind them are in the nine Tools sections.")
    lines.append("")
    lines.append('<picture>')
    lines.append('  <source media="(prefers-color-scheme: dark)" srcset="assets/systems.svg" />')
    lines.append('  <img alt="Five systems, one proof number in every row" src="assets/systems-light.svg" />')
    lines.append("</picture>")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## The systems")
    lines.append("")
    for i, s in enumerate(data["systems"], 1):
        lines.append(f"### {i}. {s['title']}")
        extra = ""
        if s.get("extra_url"):
            extra = f" · [{s['extra_url_label']}]({s['extra_url']})"
        lines.append(f"**[`{s['name']}`]({s['url']})**{extra}")
        lines.append("")
        lines.append(f"- **What it does:** {s['what']}")
        lines.append(f"- **What runs:** {s['runs']}")
        lines.append(f"- **What proves it:** {s['proof']}")
        lines.append("")
    lines.append("## Also in the portfolio")
    lines.append("")
    lines.append("| Repo | What it is |")
    lines.append("|---|---|")
    for r in data["also_in_portfolio"]:
        lines.append(f"| [{r['name']}]({r['url']}) | {r['what']} |")
    lines.append("")
    lines.append("`claude-mcp-servers` is **not** listed as a system: it holds a LICENSE only.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Tools — the sections")
    lines.append("")
    lines.append("Only tools actually used — wired, tested, or installed in a catalog row, "
                 "a pyproject, or a run. Scouted tools are labelled scouted, never listed as used.")
    lines.append("")
    for sec in data["tools_sections"]:
        lines.append(f"### {sec['title']}")
        lines.append("")
        if sec.get("logos"):
            lines.append(logo_row(sec["logos"]))
            lines.append("")
        lines.append(sec["job"])
        lines.append("")
        lines.append(f"**Tools:** {sec['tools']}")
        lines.append("")
        lines.append(f"**Proof:** {sec['proof']} See [{sec['repo'].split('/')[-1]}]({sec['repo']}).")
        if sec.get("scouted"):
            lines.append("")
            lines.append(f"*Scouted, not used: {sec['scouted']}.*")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Molde, computed on the real map")
    lines.append("")
    lines.append("Plates from the PhD engine, built from the real OpenStreetMap network — "
                 "not a stock photo. Full plates and the proposal in "
                 "[`computational_Logistics`](https://github.com/Astheno-sphere/computational_Logistics).")
    lines.append("")
    # Round 5: NO plate in the hero slot (round 4: cropped plate still
    # dwarfed the hero and its caption was builder meta-commentary).
    # All four plates live here, in a 2x2 table, in portfolio voice.
    # Round 5 fix: TWO separate tables, with a blank line between them.
    # The round-4 code put the second header+separator directly after
    # the first table's image row with no blank line, so markdown parsed
    # it as one table with a literal "--- | ---" data row — GitHub would
    # have rendered the same broken table as the preview did.
    pl = data["plates"]
    lines.append("| Freight pinch points | Where the detour goes |")
    lines.append("|---|---|")
    lines.append(
        f"| ![{pl[0]['alt']}]({pl[0]['url']}) "
        f"| ![{pl[1]['alt']}]({pl[1]['url']}) |"
    )
    lines.append("")
    lines.append("| Five-minute depot | Shortest loop, VRP |")
    lines.append("|---|---|")
    lines.append(
        f"| ![{pl[2]['alt']}]({pl[2]['url']}) "
        f"| ![{pl[3]['alt']}]({pl[3]['url']}) |"
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## How I work")
    lines.append("")
    lines.append("- **Reproduce, don't retype.** A paper's table is a target to hit, not a quote to paste. When a reproduction fails, the failure is the finding.")
    lines.append("- **One contract, many tools.** The trajectory in offshore, `report.json` in NORA, the claim ledger in the thesis: one table everything shares.")
    lines.append("- **Gates, not vibes.** Four corrector gates in the studio, G0–G6 in NORA, gated patches and a concordance check in the thesis.")
    lines.append("- **Honest labels.** Synthetic, illustrative, attested-not-proven, scouted-not-wired — the qualifier stays attached to the number.")
    lines.append("- **Think before coding, simplest change, surgical edits.** The Karpathy four, applied to every repo here.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## Honest counts — {c['as_of']}")
    lines.append("")
    lines.append(f"- **{c['public_repos']} public repos, {c['stars_total']} stars total, {c['followers']} followers.** This profile is early. The work above is the argument, not the star count.")
    lines.append(f"- **Offshore tool catalog:** {c['offshore_listed']} entries listed, **{c['offshore_used']} used ({c['offshore_used_split']})**, {c['offshore_scouted']} scouted.")
    lines.append(f"- **NORA tool catalog:** {c['nora_rows']} rows, **{c['nora_wired']} wired**, {c['nora_candidate']} candidate, {c['nora_watch']} watch, {c['nora_parked']} parked.")
    lines.append(f"- **Knowledge-bank:** {c['knowledge_bank_skills']} harvested skills + {c['knowledge_bank_mcp']} harvested MCP servers — a search library, not a stack.")
    lines.append("- **What is still synthetic:** the PhD prototype's behaviour and parameters; NORA's demo numbers; the thesis counts. Each repo says so in its own README.")
    lines.append("- **What is still open:** the NORA live-data split, the offshore film's validated report, and the PhD's survey and calibration. Open is stated, not hidden.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Find me")
    lines.append("")
    lines.append(f"- LinkedIn: [arshad-abbasiaa]({p['linkedin']})")
    lines.append(f"- ORCID: [0000-0001-9461-9442]({p['orcid']})")
    lines.append(f"- Thesis demo: [trfhimolde.streamlit.app]({p['thesis_demo']})")
    lines.append("")
    lines.append("<!-- Generated by generate.py from systems.yaml. Do not hand-edit: edit systems.yaml and re-run. -->")
    return "\n".join(lines) + "\n"


def main():
    data = yaml.safe_load((ROOT / "systems.yaml").read_text())
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "hero.svg").write_text(hero_svg(data["profile"], data["route"]))
    (ROOT / "assets" / "hero-light.svg").write_text(hero_svg(data["profile"], data["route"], light=True))
    (ROOT / "assets" / "systems.svg").write_text(
        systems_svg(data["systems"], data["honest_counts"])
    )
    (ROOT / "assets" / "systems-light.svg").write_text(
        systems_svg(data["systems"], data["honest_counts"], light=True)
    )
    text = readme(data)
    n = text.count("\n")
    if n > 300:
        print(f"WARNING: README is {n} lines (>300)", file=sys.stderr)
    (ROOT / "README.md").write_text(text)
    print(f"wrote assets/hero.svg, assets/hero-light.svg, assets/systems.svg, assets/systems-light.svg, README.md ({n} lines)")


if __name__ == "__main__":
    main()
