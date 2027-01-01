"""
Generator for Props-coding's GitHub Profile README — Hand-Drawn Ink & 3-Frame Line Boiling theme.
Run `python generate.py` to regenerate README.md, header.svg, tiles/*.svg, stack.svg, stack-narrow.svg, and preview.html.
"""

import base64
import math
import random
from pathlib import Path

OUT_DIR = Path(__file__).parent
TILES_DIR = OUT_DIR / "tiles"
TILES_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

GITHUB_USER = "Props-coding"
HEADER_EYEBROW = "PROPS  ·  PROPS-CODING  ·  INDEPENDENT BUILDER"
HEADER_LINES = ["Small worlds,", "useful tools."]

PROJECTS = [
    {
        "slug": "porchlight",
        "title": "Porchlight",
        "repo": f"https://github.com/{GITHUB_USER}/cozy-simulator",
        "meta": "WEB · JAVASCRIPT · 3D · VOICE",
        "desc": [
            "A browser hangout for friends in a shared house,",
            "where each room decides what you hear.",
        ],
        "badge": "v0.92",
        "scene": "porchlight",
        "seed": 11,
    },
    {
        "slug": "twitch-drops-miner",
        "title": "TwitchDropsMiner",
        "repo": f"https://github.com/{GITHUB_USER}/TwitchDropsMiner",
        "meta": "WINDOWS · LINUX · PYTHON",
        "desc": [
            "Maintained fork for AFK Twitch drop mining with",
            "SmartBox sign-in and live campaign refresh.",
        ],
        "badge": "updated",
        "scene": "miner",
        "seed": 22,
    },
    {
        "slug": "trampler-builder",
        "title": "Trampler Builder",
        "repo": f"https://github.com/{GITHUB_USER}/trampler-builder",
        "meta": "WEB · HTML · JAVASCRIPT",
        "desc": [
            "Interactive Trampler deck and loadout planner",
            "built for SAND: Raiders of Sophie.",
        ],
        "badge": "web",
        "scene": "trampler",
        "seed": 33,
    },
    {
        "slug": "localworkshop",
        "title": "LocalWorkshop",
        "repo": f"https://github.com/{GITHUB_USER}/LocalWorkshop",
        "meta": "WINDOWS · MACOS · LINUX · RUST · TAURI",
        "desc": [
            "A Steam Workshop manager for games outside the",
            "Steam client, with 1-click subscribe & deploy.",
        ],
        "badge": "v2.0.0",
        "scene": "workshop",
        "seed": 44,
    },
]

STACK_ROW_1 = [
    ("RUST", "rust"),
    ("TAURI", "tauri"),
    ("PYTHON", "python"),
    ("JAVASCRIPT", "js"),
    ("HTML / CSS", "html"),
]
STACK_ROW_2 = [
    ("JAVA", "java"),
    ("C#", "csharp"),
    ("PLAYWRIGHT", "playwright"),
    ("STEAMCMD", "steam"),
    ("GITHUB ACTIONS", "actions"),
]

# ---------------------------------------------------------------------------
# Palette & Line-Boiling CSS (3 frames @ ~5 fps using stepped keyframes)
# ---------------------------------------------------------------------------

BG = "#11100e"
INK = "#f3ede2"
INK_SUB = "#aba294"
AMBER = "#e8a254"

FONT_SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
FONT_SERIF = "Georgia,'Times New Roman',Baskerville,serif"
FONT_MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# 0.60s cycle / 3 frames = 200ms per frame (5 fps classic hand-drawn boil)
BOIL_STYLE = """<style>
.f1{animation:b1 .6s steps(1,end) infinite}
.f2{animation:b2 .6s steps(1,end) infinite;opacity:0}
.f3{animation:b3 .6s steps(1,end) infinite;opacity:0}
@keyframes b1{0%{opacity:1}33.33%{opacity:0}100%{opacity:0}}
@keyframes b2{0%{opacity:0}33.33%{opacity:1}66.66%{opacity:0}100%{opacity:0}}
@keyframes b3{0%{opacity:0}66.66%{opacity:1}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.f1{animation:none;opacity:1}.f2,.f3{animation:none;opacity:0}}
</style>"""


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def iso(x: float, y: float, z: float, ox: float, oy: float, s: float = 1.0):
    px = ox + (x - y) * 0.866 * s
    py = oy + (x + y) * 0.5 * s - z * s
    return px, py


# ---------------------------------------------------------------------------
# Hand-Drawn Ink Primitives (wobbly strokes, corner overshoots, hatching)
# ---------------------------------------------------------------------------

def wobble_line(x1, y1, x2, y2, rng: random.Random, amp=1.35, segs=None, overshoot=1.2) -> str:
    """Return an organic hand-inked SVG path from (x1,y1) to (x2,y2)."""
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1e-3:
        return ""
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux

    # Slight pen overshoot at ends
    ov1 = rng.uniform(-0.3, overshoot)
    ov2 = rng.uniform(-0.3, overshoot)
    sx, sy = x1 - ux * ov1, y1 - uy * ov1
    ex, ey = x2 + ux * ov2, y2 + uy * ov2

    if segs is None:
        segs = max(2, min(10, int(dist / 16)))

    pts = []
    for k in range(segs + 1):
        t = k / segs
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t
        # Taper wobble slightly at endpoints while still boiling endpoints a bit
        end_w = 0.55 if (k == 0 or k == segs) else 1.0
        off = rng.uniform(-amp, amp) * end_w
        pts.append((px + nx * off, py + ny * off))

    # Build smooth quadratic curve through midpoints
    d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    if len(pts) == 2:
        d.append(f"L{pts[1][0]:.1f},{pts[1][1]:.1f}")
    else:
        for i in range(1, len(pts) - 1):
            mx = (pts[i][0] + pts[i + 1][0]) / 2
            my = (pts[i][1] + pts[i + 1][1]) / 2
            d.append(f"Q{pts[i][0]:.1f},{pts[i][1]:.1f} {mx:.1f},{my:.1f}")
        d.append(f"L{pts[-1][0]:.1f},{pts[-1][1]:.1f}")
    return " ".join(d)


def sketch_line(x1, y1, x2, y2, rng, stroke=INK, op=0.82, sw=1.3, amp=1.3, double=False, overshoot=1.2) -> str:
    d1 = wobble_line(x1, y1, x2, y2, rng, amp=amp, overshoot=overshoot)
    out = f'<path d="{d1}" fill="none" stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    if double:
        d2 = wobble_line(x1, y1, x2, y2, rng, amp=amp * 1.15, overshoot=overshoot * 0.8)
        out += f'<path d="{d2}" fill="none" stroke="{stroke}" stroke-opacity="{op*0.42:.2f}" stroke-width="{sw*0.75:.2f}" stroke-linecap="round"/>'
    return out


def sketch_poly(pts, rng, closed=True, stroke=INK, op=0.82, sw=1.3, amp=1.2, fill="none", fill_op=1.0, double=False) -> str:
    out = []
    if fill != "none":
        pstr = " ".join(f"{x + rng.uniform(-0.8,0.8):.1f},{y + rng.uniform(-0.8,0.8):.1f}" for x, y in pts)
        out.append(f'<polygon points="{pstr}" fill="{fill}" fill-opacity="{fill_op:.2f}" stroke="none"/>')
    n = len(pts)
    limit = n if closed else n - 1
    for i in range(limit):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        out.append(sketch_line(x1, y1, x2, y2, rng, stroke=stroke, op=op, sw=sw, amp=amp, double=double))
    return "".join(out)


def sketch_circle(cx, cy, r, rng, stroke=INK, op=0.8, sw=1.3, amp=1.1, steps=22, fill="none", fill_op=1.0, turns=1.05) -> str:
    """Hand-inked wobbly circle with slight pen overlap at start/end."""
    pts = []
    total = int(steps * turns) + 1
    for k in range(total):
        ang = (k / steps) * math.tau
        rad = r + rng.uniform(-amp, amp)
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(1, len(pts) - 1):
        mx = (pts[i][0] + pts[i + 1][0]) / 2
        my = (pts[i][1] + pts[i + 1][1]) / 2
        d.append(f"Q{pts[i][0]:.1f},{pts[i][1]:.1f} {mx:.1f},{my:.1f}")
    d.append(f"L{pts[-1][0]:.1f},{pts[-1][1]:.1f}")
    fill_attr = f'fill="{fill}" fill-opacity="{fill_op:.2f}"' if fill != "none" else 'fill="none"'
    return f'<path d="{" ".join(d)}" {fill_attr} stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="{sw:.2f}" stroke-linecap="round"/>'


def sketch_round_rect(x, y, w, h, rx, rng, stroke=INK, op=0.32, sw=1.25, amp=1.25) -> str:
    """Hand-drawn rounded card frame (4 wobbly sides + organic corners)."""
    pts = [
        (x + rx, y),
        (x + w - rx, y),
        (x + w, y + rx),
        (x + w, y + h - rx),
        (x + w - rx, y + h),
        (x + rx, y + h),
        (x, y + h - rx),
        (x, y + rx),
    ]
    out = []
    # 4 straight-ish edges with hand wobble
    edges = [(0, 1), (2, 3), (4, 5), (6, 7)]
    for i, j in edges:
        x1, y1 = pts[i]
        x2, y2 = pts[j]
        out.append(sketch_line(x1, y1, x2, y2, rng, stroke=stroke, op=op, sw=sw, amp=amp, overshoot=0.4))
    # 4 hand-drawn curved corners
    corners = [
        (pts[1], (x + w, y), pts[2]),
        (pts[3], (x + w, y + h), pts[4]),
        (pts[5], (x, y + h), pts[6]),
        (pts[7], (x, y), pts[0]),
    ]
    for p0, ctrl, p1 in corners:
        jx, jy = rng.uniform(-amp * 0.7, amp * 0.7), rng.uniform(-amp * 0.7, amp * 0.7)
        d = f"M{p0[0]:.1f},{p0[1]:.1f} Q{ctrl[0]+jx:.1f},{ctrl[1]+jy:.1f} {p1[0]:.1f},{p1[1]:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')
    return "".join(out)


def boil_frames(render_fn, base_seed: int) -> str:
    """Render 3 distinct jittered frames wrapped in .f1/.f2/.f3 for 5fps line boiling."""
    out = []
    for idx, cls in enumerate(("f1", "f2", "f3")):
        rng = random.Random(base_seed * 97 + idx * 131 + 7)
        out.append(f'<g class="{cls}">{render_fn(rng, idx)}</g>')
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Hand-Drawn Boiling Scenes
# ---------------------------------------------------------------------------

def header_sketch_frame(rng: random.Random, frame_idx: int) -> str:
    parts = []
    # Hand-inked outer panel border (boils!)
    parts.append(sketch_round_rect(3, 3, 1194, 334, 24, rng, stroke=INK, op=0.28, sw=1.35, amp=1.35))

    # Sketchy amber underline beneath "useful tools."
    parts.append(sketch_line(78, 268, 392, 267, rng, stroke=AMBER, op=0.82, sw=2.1, amp=1.6, double=True, overshoot=2.0))

    # Right side: Hand-inked isometric topographic ridge/hill sketchbook drawing
    ox, oy = 878.0, 184.0
    nx, ny = 13, 11
    sx, sy = 22.0, 19.0

    def height_fn(i: int, j: int) -> float:
        u = (i - nx / 2) / 3.0
        v = (j - ny / 2) / 2.8
        p1 = 68.0 * math.exp(-((u - 0.3) ** 2 + (v + 0.15) ** 2) * 0.72)
        p2 = 34.0 * math.exp(-((u + 1.1) ** 2 + (v - 0.5) ** 2) * 1.05)
        return p1 + p2 + 4.0 * math.sin(u * 2.0) * math.cos(v * 1.7)

    grid = []
    for j in range(ny):
        row = []
        for i in range(nx):
            z = height_fn(i, j)
            px, py = iso((i - nx / 2) * sx, (j - ny / 2) * sy, z, ox, oy, 1.0)
            # Subtle per-frame vertex boil
            row.append((px + rng.uniform(-0.9, 0.9), py + rng.uniform(-0.9, 0.9), z))
        grid.append(row)

    # Cross-lines (lighter ink)
    for i in range(0, nx, 2):
        pts = [(grid[j][i][0], grid[j][i][1]) for j in range(ny)]
        d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"] + [f"L{x:.1f},{y:.1f}" for x, y in pts[1:]]
        parts.append(f'<path d="{" ".join(d)}" fill="none" stroke="{INK}" stroke-opacity=".16" stroke-width="0.9" stroke-linecap="round"/>')

    # Primary hand-inked ridge contours
    for j in range(ny):
        pts = [(grid[j][i][0], grid[j][i][1]) for i in range(nx)]
        max_z = max(grid[j][i][2] for i in range(nx))
        is_crest = max_z > 52
        stroke = AMBER if is_crest else INK
        op = 0.78 if is_crest else (0.24 + 0.34 * (j / ny))
        sw = 1.45 if is_crest else 1.05
        d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
        for k in range(1, len(pts) - 1):
            mx = (pts[k][0] + pts[k + 1][0]) / 2
            my = (pts[k][1] + pts[k + 1][1]) / 2
            d.append(f"Q{pts[k][0]:.1f},{pts[k][1]:.1f} {mx:.1f},{my:.1f}")
        d.append(f"L{pts[-1][0]:.1f},{pts[-1][1]:.1f}")
        parts.append(f'<path d="{" ".join(d)}" fill="none" stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')

    # Peak sketch marker + loose handwritten-style leader arrow
    px, py, _ = grid[5][7]
    parts.append(sketch_circle(px, py, 6.5, rng, stroke=AMBER, op=0.85, sw=1.3, amp=0.9, steps=12))
    parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.5" fill="{AMBER}"/>')
    parts.append(sketch_line(px + 2, py - 7, px + 8, py - 34, rng, stroke=AMBER, op=0.65, sw=1.0, amp=0.8))
    parts.append(f'<text x="{px+12:.1f}" y="{py-28:.1f}" fill="{AMBER}" fill-opacity=".82" font-family="{FONT_MONO}" font-size="10.5" letter-spacing="1.0">props.sketch</text>')

    return "".join(parts)


def scene_porchlight_sketch(cx: float, cy: float, rng: random.Random, frame_idx: int) -> str:
    """Hand-inked boiling isometric house with cross-hatched roof & warm glowing porchlight."""
    ox, oy = cx, cy + 20
    s = 23.0
    parts = []

    def pt(x, y, z=0):
        return iso(x, y, z, ox, oy, s)

    w_x, w_y, h_wall, h_ridge = 1.0, 0.85, 0.98, 1.72

    # Loose ground sketch lines
    a, b = pt(-1.45, 1.25), pt(1.55, 1.25)
    c, d = pt(1.35, -1.2), pt(1.35, 1.3)
    parts.append(sketch_line(a[0], a[1], b[0], b[1], rng, stroke=INK, op=0.20, sw=0.9, amp=1.0))
    parts.append(sketch_line(c[0], c[1], d[0], d[1], rng, stroke=INK, op=0.20, sw=0.9, amp=1.0))

    # Walls
    left_wall = [pt(-w_x, w_y, 0), pt(w_x, w_y, 0), pt(w_x, w_y, h_wall), pt(-w_x, w_y, h_wall)]
    right_wall = [pt(w_x, -w_y, 0), pt(w_x, w_y, 0), pt(w_x, w_y, h_wall), pt(w_x, 0, h_ridge), pt(w_x, -w_y, h_wall)]
    parts.append(sketch_poly(left_wall, rng, stroke=INK, op=0.68, sw=1.25, amp=1.0, fill="#161411", fill_op=0.9))
    parts.append(sketch_poly(right_wall, rng, stroke=INK, op=0.85, sw=1.35, amp=1.0, fill="#1a1714", fill_op=0.9))

    # Roof with sketchy ink hatching lines along the slope
    roof_front = [pt(-w_x - 0.1, w_y + 0.12, h_wall - 0.06), pt(w_x + 0.1, w_y + 0.12, h_wall - 0.06), pt(w_x + 0.1, 0, h_ridge), pt(-w_x - 0.1, 0, h_ridge)]
    roof_back = [pt(-w_x - 0.1, -w_y - 0.12, h_wall - 0.06), pt(w_x + 0.1, -w_y - 0.12, h_wall - 0.06), pt(w_x + 0.1, 0, h_ridge), pt(-w_x - 0.1, 0, h_ridge)]
    parts.append(sketch_poly(roof_back, rng, stroke=INK, op=0.42, sw=1.1, amp=0.9, fill="#141210", fill_op=0.9))
    parts.append(sketch_poly(roof_front, rng, stroke=INK, op=0.88, sw=1.4, amp=1.0, fill="#171512", fill_op=0.95, double=True))
    # Pen hatching strokes on front roof
    for t in (0.2, 0.4, 0.6, 0.8):
        hx = -w_x + t * (2 * w_x)
        h1, h2 = pt(hx, 0.1, h_ridge - 0.08), pt(hx, w_y + 0.02, h_wall + 0.02)
        parts.append(sketch_line(h1[0], h1[1], h2[0], h2[1], rng, stroke=INK, op=0.24, sw=0.85, amp=0.8, overshoot=0.3))

    # Warm glowing windows
    for wx0, wx1 in [(-0.62, -0.18), (0.18, 0.62)]:
        win = [pt(wx0, w_y, 0.36), pt(wx1, w_y, 0.36), pt(wx1, w_y, 0.72), pt(wx0, w_y, 0.72)]
        parts.append(sketch_poly(win, rng, stroke=AMBER, op=0.82, sw=1.1, amp=0.65, fill=AMBER, fill_op=0.20))

    # Glowing doorway + warm amber porch light spill
    door = [pt(w_x, -0.22, 0), pt(w_x, 0.22, 0), pt(w_x, 0.22, 0.64), pt(w_x, -0.22, 0.64)]
    spill = [pt(w_x, -0.22, 0), pt(w_x, 0.22, 0), pt(w_x + 0.75, 0.55, 0), pt(w_x + 0.75, -0.55, 0)]
    parts.append(sketch_poly(spill, rng, stroke=AMBER, op=0.0, sw=0, amp=0.5, fill=AMBER, fill_op=0.16))
    parts.append(sketch_poly(door, rng, stroke=AMBER, op=0.92, sw=1.25, amp=0.7, fill=AMBER, fill_op=0.28))

    # Porchlight rays (hand-drawn boiling light ticks around the lamp)
    lx, ly = pt(w_x + 0.04, 0, 0.80)
    parts.append(f'<circle cx="{lx + rng.uniform(-0.5,0.5):.1f}" cy="{ly + rng.uniform(-0.5,0.5):.1f}" r="3.2" fill="{AMBER}"/>')
    ray_offset = frame_idx * 12
    for deg in range(0, 360, 60):
        a = math.radians(deg + ray_offset)
        r1, r2 = 6.5, 12.5 + rng.uniform(-1.5, 2.0)
        parts.append(sketch_line(lx + math.cos(a) * r1, ly + math.sin(a) * r1, lx + math.cos(a) * r2, ly + math.sin(a) * r2, rng, stroke=AMBER, op=0.75, sw=1.1, amp=0.5, overshoot=0.2))

    return "".join(parts)


def scene_miner_sketch(cx: float, cy: float, rng: random.Random, frame_idx: int) -> str:
    """Hand-inked boiling isometric loot-drop crate with hovering amber reward crystal."""
    ox, oy = cx, cy + 26
    s = 22.0
    parts = []

    def pt(x, y, z=0):
        return iso(x, y, z, ox, oy, s)

    # Subtle ground shadow/sketch lines
    g1, g2 = pt(-1.35, 1.15), pt(1.35, 1.15)
    g3, g4 = pt(1.15, -1.25), pt(1.15, 1.25)
    parts.append(sketch_line(g1[0], g1[1], g2[0], g2[1], rng, stroke=INK, op=0.18, sw=0.9, amp=0.9))
    parts.append(sketch_line(g3[0], g3[1], g4[0], g4[1], rng, stroke=INK, op=0.18, sw=0.9, amp=0.9))

    # Crate body: x in [-0.85, 0.85], y in [-0.85, 0.85], z in [0, 1.05]
    b = 0.85
    h = 1.05
    # Back interior rim of open crate
    back_rim = [pt(-b, -b, h), pt(b, -b, h), pt(b, b, h), pt(-b, b, h)]
    parts.append(sketch_poly(back_rim, rng, stroke=INK, op=0.45, sw=1.0, amp=0.8, fill="#141210", fill_op=0.95))

    # Open crate flaps folded outward slightly
    flap_back_l = [pt(-b, -b, h), pt(b, -b, h), pt(b, -b - 0.52, h + 0.36), pt(-b, -b - 0.52, h + 0.36)]
    flap_back_r = [pt(-b, -b, h), pt(-b, b, h), pt(-b - 0.52, b, h + 0.36), pt(-b - 0.52, -b, h + 0.36)]
    parts.append(sketch_poly(flap_back_l, rng, stroke=INK, op=0.52, sw=1.1, amp=0.85, fill="#161411", fill_op=0.9))
    parts.append(sketch_poly(flap_back_r, rng, stroke=INK, op=0.52, sw=1.1, amp=0.85, fill="#161411", fill_op=0.9))

    # Visible front-left and front-right faces of crate
    left_face = [pt(-b, b, 0), pt(b, b, 0), pt(b, b, h), pt(-b, b, h)]
    right_face = [pt(b, -b, 0), pt(b, b, 0), pt(b, b, h), pt(b, -b, h)]
    parts.append(sketch_poly(left_face, rng, stroke=INK, op=0.72, sw=1.25, amp=0.95, fill="#171512", fill_op=0.95))
    parts.append(sketch_poly(right_face, rng, stroke=INK, op=0.88, sw=1.35, amp=0.95, fill="#1b1814", fill_op=0.95, double=True))

    # Pen cross-hatching on the darker left face
    for t in (0.22, 0.45, 0.68):
        p1, p2 = pt(-b + t * 2 * b, b, 0.12), pt(-b + t * 2 * b, b, h - 0.12)
        parts.append(sketch_line(p1[0], p1[1], p2[0], p2[1], rng, stroke=INK, op=0.22, sw=0.85, amp=0.6, overshoot=0.2))

    # Diagonal crate brace on right face
    br1, br2 = pt(b, -b + 0.14, 0.14), pt(b, b - 0.14, h - 0.14)
    parts.append(sketch_line(br1[0], br1[1], br2[0], br2[1], rng, stroke=INK, op=0.30, sw=0.95, amp=0.7, overshoot=0.2))

    # Front open flaps folded outward
    flap_front_l = [pt(-b, b, h), pt(b, b, h), pt(b, b + 0.48, h - 0.20), pt(-b, b + 0.48, h - 0.20)]
    flap_front_r = [pt(b, -b, h), pt(b, b, h), pt(b + 0.48, b, h - 0.20), pt(b + 0.48, -b, h - 0.20)]
    parts.append(sketch_poly(flap_front_l, rng, stroke=INK, op=0.78, sw=1.2, amp=0.85, fill="#181613", fill_op=0.95))
    parts.append(sketch_poly(flap_front_r, rng, stroke=INK, op=0.85, sw=1.25, amp=0.85, fill="#1c1915", fill_op=0.95))

    # Glowing amber loot-drop crystal / gem hovering out of the open crate (gentle bob across boil frames)
    bob = [0.0, 0.08, 0.03][frame_idx]
    cz = h + 0.88 + bob
    top_pt = pt(0, 0, cz + 0.56)
    bot_pt = pt(0, 0, cz - 0.50)
    mid_l = pt(-0.44, 0.44, cz)
    mid_f = pt(0.44, 0.44, cz)
    mid_r = pt(0.44, -0.44, cz)
    mid_b = pt(-0.44, -0.44, cz)

    # Crystal silhouette fill + crisp amber facets
    parts.append(sketch_poly([top_pt, mid_l, bot_pt, mid_r], rng, stroke=AMBER, op=0.92, sw=1.35, amp=0.65, fill=AMBER, fill_op=0.22))
    parts.append(sketch_line(top_pt[0], top_pt[1], mid_f[0], mid_f[1], rng, stroke=AMBER, op=0.85, sw=1.1, amp=0.5, overshoot=0.2))
    parts.append(sketch_line(mid_f[0], mid_f[1], bot_pt[0], bot_pt[1], rng, stroke=AMBER, op=0.85, sw=1.1, amp=0.5, overshoot=0.2))
    parts.append(sketch_line(mid_l[0], mid_l[1], mid_f[0], mid_f[1], rng, stroke=AMBER, op=0.75, sw=1.0, amp=0.4, overshoot=0.2))
    parts.append(sketch_line(mid_f[0], mid_f[1], mid_r[0], mid_r[1], rng, stroke=AMBER, op=0.75, sw=1.0, amp=0.4, overshoot=0.2))

    # Subtle upward drop-motion / sparkle ticks around the hovering loot crystal
    for sx, sy, sz in [(-0.75, 0.2, cz + 0.25), (0.72, -0.35, cz + 0.42), (0.15, -0.78, cz - 0.15)]:
        sp = pt(sx, sy, sz)
        r_t = 3.8 + rng.uniform(-0.6, 0.8)
        parts.append(sketch_line(sp[0] - r_t, sp[1], sp[0] + r_t, sp[1], rng, stroke=AMBER, op=0.72, sw=1.0, amp=0.3, overshoot=0.1))
        parts.append(sketch_line(sp[0], sp[1] - r_t, sp[0], sp[1] + r_t, rng, stroke=AMBER, op=0.72, sw=1.0, amp=0.3, overshoot=0.1))

    return "".join(parts)


def scene_trampler_sketch(cx: float, cy: float, rng: random.Random, frame_idx: int) -> str:
    """Hand-inked boiling mechanical walker / deck sketch for Trampler Builder."""
    ox, oy = cx, cy + 4
    s = 22.0
    parts = []

    def pt(x, y, z=0):
        return iso(x, y, z, ox, oy, s)

    # Loose ground sketch lines
    for k in (-1.2, 0.0, 1.2):
        a, b = pt(k, -1.4, -0.9), pt(k, 1.4, -0.9)
        parts.append(sketch_line(a[0], a[1], b[0], b[1], rng, stroke=INK, op=0.14, sw=0.85, amp=0.9))

    # 4 articulated walker legs
    for lx, ly in [(-0.9, -0.7), (0.9, -0.7), (0.9, 0.7), (-0.9, 0.7)]:
        hip = pt(lx, ly, 0.25)
        knee = pt(lx * 1.38, ly * 1.28, -0.15)
        foot = pt(lx * 1.22, ly * 1.18, -0.9)
        parts.append(sketch_line(hip[0], hip[1], knee[0], knee[1], rng, stroke=INK, op=0.68, sw=1.3, amp=0.9))
        parts.append(sketch_line(knee[0], knee[1], foot[0], foot[1], rng, stroke=INK, op=0.68, sw=1.3, amp=0.9))
        parts.append(sketch_circle(knee[0], knee[1], 2.4, rng, stroke=AMBER, op=0.85, sw=1.0, amp=0.4, steps=8, fill=BG, fill_op=1.0))

    # Main upper deck chassis
    top_deck = [pt(-1.05, -0.8, 0.65), pt(1.05, -0.8, 0.65), pt(1.05, 0.8, 0.65), pt(-1.05, 0.8, 0.65)]
    bot_deck = [pt(-1.05, -0.8, 0.22), pt(1.05, -0.8, 0.22), pt(1.05, 0.8, 0.22), pt(-1.05, 0.8, 0.22)]
    parts.append(sketch_poly(bot_deck, rng, stroke=INK, op=0.40, sw=1.0, amp=0.9, fill="#161411", fill_op=0.9))
    parts.append(sketch_poly(top_deck, rng, stroke=INK, op=0.88, sw=1.35, amp=1.0, fill="#191714", fill_op=0.95, double=True))
    for a, b in zip(top_deck, bot_deck):
        parts.append(sketch_line(a[0], a[1], b[0], b[1], rng, stroke=INK, op=0.50, sw=1.0, amp=0.7))

    # Highlighted amber bridge module
    bridge = [pt(-0.35, -0.45, 1.05), pt(0.35, -0.45, 1.05), pt(0.35, 0.25, 1.05), pt(-0.35, 0.25, 1.05)]
    bridge_b = [pt(-0.35, -0.45, 0.65), pt(0.35, -0.45, 0.65), pt(0.35, 0.25, 0.65), pt(-0.35, 0.25, 0.65)]
    parts.append(sketch_poly(bridge, rng, stroke=AMBER, op=0.90, sw=1.25, amp=0.8, fill=AMBER, fill_op=0.18))
    for a, b in zip(bridge, bridge_b):
        parts.append(sketch_line(a[0], a[1], b[0], b[1], rng, stroke=AMBER, op=0.68, sw=1.0, amp=0.6))

    return "".join(parts)


def scene_workshop_sketch(cx: float, cy: float, rng: random.Random, frame_idx: int) -> str:
    """Hand-inked boiling hub-and-nodes deployment diagram for LocalWorkshop."""
    parts = []
    hub = (cx - 34, cy)
    targets = [(cx + 34, cy - 34), (cx + 38, cy), (cx + 34, cy + 34)]

    parts.append(sketch_circle(cx, cy, 52, rng, stroke=INK, op=0.14, sw=0.95, amp=1.3, steps=22))

    # Hand-drawn connecting curves with animated moving dot along each path
    for idx, (tx, ty) in enumerate(targets):
        mx = (hub[0] + tx) / 2 + rng.uniform(-1.5, 1.5)
        my = (hub[1] + ty) / 2 + rng.uniform(-1.5, 1.5)
        d = f"M{hub[0]+16:.1f},{hub[1]:.1f} Q{mx:.1f},{ty:.1f} {tx-13:.1f},{ty:.1f}"
        parts.append(f'<path d="{d}" fill="none" stroke="{AMBER}" stroke-opacity=".75" stroke-width="1.35" stroke-dasharray="4 5" stroke-dashoffset="{-frame_idx*3}" stroke-linecap="round"/>')
        # Hand-drawn target box
        parts.append(sketch_round_rect(tx - 12, ty - 10, 24, 20, 4, rng, stroke=INK, op=0.72, sw=1.15, amp=0.8))
        parts.append(f'<circle cx="{tx + rng.uniform(-0.5,0.5):.1f}" cy="{ty + rng.uniform(-0.5,0.5):.1f}" r="2.2" fill="{INK}" fill-opacity=".85"/>')

    # Central hub box
    parts.append(sketch_round_rect(hub[0] - 16, hub[1] - 16, 32, 32, 6, rng, stroke=AMBER, op=0.90, sw=1.45, amp=0.9))
    parts.append(sketch_round_rect(hub[0] - 8, hub[1] - 8, 16, 16, 2, rng, stroke=INK, op=0.65, sw=1.0, amp=0.6))
    parts.append(f'<circle cx="{hub[0] + rng.uniform(-0.5,0.5):.1f}" cy="{hub[1] + rng.uniform(-0.5,0.5):.1f}" r="2.8" fill="{AMBER}"/>')
    return "".join(parts)


SCENES = {
    "porchlight": scene_porchlight_sketch,
    "miner": scene_miner_sketch,
    "trampler": scene_trampler_sketch,
    "workshop": scene_workshop_sketch,
}

# ---------------------------------------------------------------------------
# Monochrome Vector Tech Icons (16x16)
# ---------------------------------------------------------------------------

def tech_icon(kind: str, x: float, y: float) -> str:
    c = INK
    op = ".82"
    icons = {
        "python": f'<path d="M8 1C4.5 1 4.8 2.5 4.8 2.5V4.4H8.2V5H3.5C3.5 5 1 4.7 1 8.1C1 11.5 3.1 11.3 3.1 11.3H4.4V9.6C4.4 9.6 4.3 7.5 6.5 7.5H9.8C9.8 7.5 11.6 7.5 11.6 5.7V2.7C11.6 2.7 11.9 1 8 1ZM6.2 2.1A.7.7 0 1 1 6.2 3.5A.7.7 0 1 1 6.2 2.1Z" fill="{c}" fill-opacity="{op}"/><path d="M8 15C11.5 15 11.2 13.5 11.2 13.5V11.6H7.8V11H12.5C12.5 11 15 11.3 15 7.9C15 4.5 12.9 4.7 12.9 4.7H11.6V6.4C11.6 6.4 11.7 8.5 9.5 8.5H6.2C6.2 8.5 4.4 8.5 4.4 10.3V13.3C4.4 13.3 4.1 15 8 15ZM9.8 13.9A.7.7 0 1 1 9.8 12.5A.7.7 0 1 1 9.8 13.9Z" fill="{c}" fill-opacity=".55"/>',
        "js": f'<rect x="1.5" y="1.5" width="13" height="13" rx="2" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.3"/><text x="8" y="11.5" text-anchor="middle" fill="{c}" fill-opacity="{op}" font-family="{FONT_MONO}" font-size="7.5" font-weight="700">JS</text>',
        "html": f'<path d="M2.2 2L3.3 13L8 14.5L12.7 13L13.8 2H2.2ZM11.5 5.6H6.1L6.3 7.5H11.3L10.8 11.6L8 12.4L5.2 11.6L5 9.5H6.5L6.6 10.5L8 10.9L9.4 10.5L9.6 8.9H4.9L4.4 4.1H11.6L11.5 5.6Z" fill="{c}" fill-opacity="{op}"/>',
        "rust": f'<circle cx="8" cy="8" r="5.6" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.3" stroke-dasharray="2.1 1.4"/><circle cx="8" cy="8" r="2.6" fill="none" stroke="{AMBER}" stroke-opacity=".88" stroke-width="1.2"/><circle cx="8" cy="8" r="0.9" fill="{c}" fill-opacity="{op}"/>',
        "tauri": f'<circle cx="5.2" cy="10.6" r="2.1" fill="{c}" fill-opacity="{op}"/><circle cx="10.8" cy="5.4" r="2.1" fill="{AMBER}"/><path d="M5.2 6.8A4.2 4.2 0 0 1 9.5 3.1M10.8 9.2A4.2 4.2 0 0 1 6.5 12.9" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.25" stroke-linecap="round"/>',
        "fastapi": f'<circle cx="8" cy="8" r="6.5" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.3"/><path d="M8.8 3.6L5.2 8.6H8L7.2 12.4L10.8 7.4H8L8.8 3.6Z" fill="{AMBER}"/>',
        "java": f'<path d="M4.5 11.8C4.5 11.8 3.5 12.4 5.2 12.7C7.2 13 8.8 13 11.2 12.5C11.2 12.5 11.9 12.9 12.7 13.2C7.4 15.2 1.2 13.1 4.5 11.8Z" fill="{c}" fill-opacity="{op}"/><path d="M8.6 2C9.8 3.8 6.8 5.2 7.8 7.1C8.3 8 9.2 8.5 9.2 8.5C7.6 7.5 6.4 6.2 7.1 4.8C7.7 3.6 8.6 2 8.6 2ZM10.8 4.4C11.4 5.6 9.6 6.7 10.1 8.1C9.1 7.2 8.9 6.2 9.6 5.4C10.1 4.9 10.8 4.4 10.8 4.4Z" fill="{c}" fill-opacity="{op}"/><path d="M4 9.6H11.4C12.8 9.6 13.2 11.2 11.6 11.5" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.2" stroke-linecap="round"/>',
        "csharp": f'<path d="M8 1.4L13.7 4.7V11.3L8 14.6L2.3 11.3V4.7L8 1.4Z" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.3"/><text x="8" y="10.8" text-anchor="middle" fill="{c}" fill-opacity="{op}" font-family="{FONT_MONO}" font-size="7" font-weight="700">C#</text>',
        "playwright": f'<circle cx="5.5" cy="8.5" r="3.6" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.2"/><circle cx="10.8" cy="7.2" r="3.6" fill="none" stroke="{AMBER}" stroke-opacity=".85" stroke-width="1.2"/><circle cx="4.6" cy="8" r=".7" fill="{c}"/><circle cx="6.4" cy="8" r=".7" fill="{c}"/><circle cx="9.9" cy="6.7" r=".7" fill="{AMBER}"/><circle cx="11.7" cy="6.7" r=".7" fill="{AMBER}"/>',
        "steam": f'<circle cx="8" cy="8" r="6.5" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.3"/><circle cx="10.2" cy="6.2" r="2.1" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.2"/><circle cx="5.4" cy="10.4" r="1.4" fill="{c}" fill-opacity="{op}"/><line x1="6.6" y1="9.5" x2="8.7" y2="7.7" stroke="{c}" stroke-opacity="{op}" stroke-width="1.3"/>',
        "sqlite": f'<ellipse cx="8" cy="4.2" rx="5.2" ry="2.2" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.2"/><path d="M2.8 4.2V11.8C2.8 13 5.1 14 8 14C10.9 14 13.2 13 13.2 11.8V4.2" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.2"/><path d="M2.8 8C2.8 9.2 5.1 10.2 8 10.2C10.9 10.2 13.2 9.2 13.2 8" fill="none" stroke="{c}" stroke-opacity=".45" stroke-width="1"/>',
        "actions": f'<circle cx="8" cy="8" r="6.4" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="1.3"/><polygon points="6.6,5 11.6,8 6.6,11" fill="{c}" fill-opacity="{op}"/>',
    }
    return f'<g transform="translate({x:.1f},{y:.1f})">{icons[kind]}</g>'


# ---------------------------------------------------------------------------
# SVG Builders
# ---------------------------------------------------------------------------

def build_header() -> str:
    w, h = 1200, 340
    frames = boil_frames(header_sketch_frame, base_seed=7)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(HEADER_EYEBROW)} — {' '.join(HEADER_LINES)}">
{BOIL_STYLE}
<defs>
  <radialGradient id="hg" cx="76%" cy="50%" r="48%">
    <stop offset="0%" stop-color="{AMBER}" stop-opacity=".14"/>
    <stop offset="60%" stop-color="{AMBER}" stop-opacity=".03"/>
    <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="{w}" height="{h}" rx="26" fill="{BG}"/>
<rect width="{w}" height="{h}" rx="26" fill="url(#hg)"/>
{frames}
<text x="80" y="96" fill="{INK}" fill-opacity=".48" font-family="{FONT_MONO}" font-size="13" letter-spacing="2.4">{esc(HEADER_EYEBROW)}</text>
<text x="76" y="180" fill="{INK}" font-family="{FONT_SERIF}" font-size="66" font-weight="400" letter-spacing="-1.4">{esc(HEADER_LINES[0])}</text>
<text x="76" y="250" fill="{INK}" font-family="{FONT_SERIF}" font-size="66" font-weight="400" letter-spacing="-1.4">{esc(HEADER_LINES[1])}</text>
</svg>
"""


def build_tile(proj: dict) -> str:
    w, h = 600, 184
    badge = proj["badge"]
    pill_w = max(68, len(badge) * 8.8 + 26)
    pill_x = 572 - pill_w
    pill_cx = pill_x + pill_w / 2
    title_size = 28 if len(proj["title"]) > 15 else 31

    def render_tile_frame(rng: random.Random, frame_idx: int) -> str:
        frame = sketch_round_rect(2.5, 2.5, w - 5, h - 5, 20, rng, stroke=INK, op=0.26, sw=1.3, amp=1.2)
        pill = sketch_round_rect(pill_x, 64, pill_w, 28, 13, rng, stroke=INK, op=0.45, sw=1.1, amp=0.75)
        scene = SCENES[proj["scene"]](102, 92, rng, frame_idx)
        return frame + pill + scene

    frames = boil_frames(render_tile_frame, base_seed=proj["seed"])

    desc_lines = proj["desc"]
    desc_svg = ""
    if len(desc_lines) >= 1:
        desc_svg += f'\n<text x="200" y="126" fill="{INK_SUB}" font-family="{FONT_SANS}" font-size="16">{esc(desc_lines[0])}</text>'
    if len(desc_lines) >= 2:
        desc_svg += f'\n<text x="200" y="148" fill="{INK_SUB}" font-family="{FONT_SANS}" font-size="16">{esc(desc_lines[1])}</text>'

    aria = f"{proj['title']}: {' '.join(desc_lines)}"
    gid = f"gl_{proj['slug']}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(aria)}">
{BOIL_STYLE}
<defs>
  <radialGradient id="{gid}" cx="17%" cy="50%" r="42%">
    <stop offset="0%" stop-color="{AMBER}" stop-opacity=".12"/>
    <stop offset="65%" stop-color="{AMBER}" stop-opacity=".02"/>
    <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="{w}" height="{h}" rx="22" fill="{BG}"/>
<rect width="{w}" height="{h}" rx="22" fill="url(#{gid})"/>
{frames}
<text x="200" y="45" fill="{INK}" fill-opacity=".46" font-family="{FONT_MONO}" font-size="11.5" letter-spacing="1.5">{esc(proj['meta'])}</text>
<text x="200" y="90" fill="{INK}" font-family="{FONT_SERIF}" font-size="{title_size}" font-weight="400" letter-spacing="-0.4">{esc(proj['title'])}</text>{desc_svg}
<text id="version" x="{pill_cx:.1f}" y="82.5" text-anchor="middle" fill="{INK}" fill-opacity=".86" font-family="{FONT_MONO}" font-size="12.5">{esc(badge)}</text>
</svg>
"""


def render_stack_row(items, y_center: float, width: int, gap: float) -> str:
    widths = [16 + 8 + len(label) * 8.6 for label, _ in items]
    total = sum(widths) + gap * (len(items) - 1)
    x = (width - total) / 2
    parts = []
    for (label, kind), item_w in zip(items, widths):
        parts.append(tech_icon(kind, x, y_center - 8))
        parts.append(
            f'<text x="{x + 24:.1f}" y="{y_center + 4.5:.1f}" fill="{INK}" fill-opacity=".78" '
            f'font-family="{FONT_MONO}" font-size="13" letter-spacing="1.4">{esc(label)}</text>'
        )
        x += item_w + gap
    return "\n".join(parts)


def build_stack(wide: bool = True) -> str:
    all_names = [n for n, _ in STACK_ROW_1 + STACK_ROW_2]
    aria = ", ".join(all_names)
    if wide:
        w, h = 1200, 124
        rows = render_stack_row(STACK_ROW_1, 44, w, gap=46) + "\n" + render_stack_row(STACK_ROW_2, 84, w, gap=42)
        seed = 88
    else:
        w, h = 600, 184
        all_items = STACK_ROW_1 + STACK_ROW_2
        rows = (
            render_stack_row(all_items[:3], 46, w, gap=28)
            + "\n"
            + render_stack_row(all_items[3:7], 94, w, gap=24)
            + "\n"
            + render_stack_row(all_items[7:], 142, w, gap=28)
        )
        seed = 89

    frames = boil_frames(
        lambda rng, idx: sketch_round_rect(2.5, 2.5, w - 5, h - 5, 20, rng, stroke=INK, op=0.26, sw=1.3, amp=1.2),
        base_seed=seed,
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(aria)}">
{BOIL_STYLE}
<rect width="{w}" height="{h}" rx="22" fill="{BG}"/>
{frames}
{rows}
</svg>
"""


def build_readme() -> str:
    all_names = [n for n, _ in STACK_ROW_1 + STACK_ROW_2]
    lines = [
        '<p align="center">',
        f'<a href="https://github.com/{GITHUB_USER}"><img src="header.svg" alt="{esc(HEADER_EYEBROW)} — {" ".join(HEADER_LINES)}" width="100%"></a>',
        '<!-- projects:start -->',
    ]
    for p in PROJECTS:
        alt = esc(f"{p['title']}: {' '.join(p['desc'])}")
        src = f"tiles/{p['slug']}.svg"
        lines.append(
            f'<a href="{p["repo"]}"><picture>'
            f'<source media="(min-width: 1280px)" srcset="{src}" width="419">'
            f'<img src="{src}" alt="{alt}" width="100%">'
            f'</picture></a>'
        )
    lines.extend([
        '<!-- projects:end -->',
        f'<picture><source media="(min-width: 768px)" srcset="stack.svg"><img src="stack-narrow.svg" alt="{esc(", ".join(all_names))}" width="100%"></picture>',
        '</p>',
        '',
    ])
    return "\n".join(lines)


def main():
    header_svg = build_header()
    (OUT_DIR / "header.svg").write_text(header_svg, encoding="utf-8")
    tile_svgs = {}
    for p in PROJECTS:
        svg = build_tile(p)
        tile_svgs[p["slug"]] = svg
        (TILES_DIR / f"{p['slug']}.svg").write_text(svg, encoding="utf-8")
    stack_svg = build_stack(wide=True)
    (OUT_DIR / "stack.svg").write_text(stack_svg, encoding="utf-8")
    (OUT_DIR / "stack-narrow.svg").write_text(build_stack(wide=False), encoding="utf-8")
    (OUT_DIR / "README.md").write_text(build_readme(), encoding="utf-8")

    def to_data_uri(svg_text: str) -> str:
        b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
        return f"data:image/svg+xml;base64,{b64}"

    preview_html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>{GITHUB_USER} — Hand-Drawn Line Boil Preview</title>
<style>
  body {{
    margin: 0;
    padding: 32px;
    background: #0d1117;
    display: flex;
    justify-content: center;
  }}
  .gh-card {{
    width: 896px;
    padding: 24px;
    background: #0d1117;
    border: 1px solid #30363d;
    border-radius: 6px;
    box-sizing: border-box;
  }}
  .tile-row {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 10px 0;
  }}
  .tile-row img, .gh-card > img {{
    width: 100%;
    height: auto;
    display: block;
  }}
</style>
</head>
<body>
  <div class="gh-card">
    <img src="{to_data_uri(header_svg)}" style="margin-bottom:10px;">
    <div class="tile-row">
      {"".join(f'<img src="{to_data_uri(tile_svgs[p["slug"]])}">' for p in PROJECTS)}
    </div>
    <img src="{to_data_uri(stack_svg)}" style="margin-top:10px;">
  </div>
</body>
</html>
"""
    (OUT_DIR / "preview.html").write_text(preview_html, encoding="utf-8")
    print("Generated Hand-Drawn Line-Boiling README in", OUT_DIR)


if __name__ == "__main__":
    main()
