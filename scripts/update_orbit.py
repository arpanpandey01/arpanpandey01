#!/usr/bin/env python3
"""Generate a slow, data-driven GitHub solar-system animation for arpanpandey01."""
from __future__ import annotations

import math
import os
from collections import Counter
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

USERNAME = os.getenv("GITHUB_USERNAME", "arpanpandey01")
TOKEN = os.getenv("GITHUB_TOKEN")
OUT = Path("assets/arpan-orbit.gif")
SIZE = 520
FRAMES = 48
FRAME_MS = 220  # 10.56-second loop; deliberately slow.
BG = (5, 9, 17)
CYAN = (91, 220, 238)
WHITE = (225, 237, 245)
MUTED = (94, 122, 143)

session = requests.Session()
session.headers.update({"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
if TOKEN:
    session.headers["Authorization"] = f"Bearer {TOKEN}"


def get_json(url: str):
    response = session.get(url, timeout=25)
    response.raise_for_status()
    return response.json()


def load_font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def collect_data():
    repos = get_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated")
    repos = [r for r in repos if not r.get("fork") and not r.get("archived")]
    totals = Counter()
    repo_languages = {}
    for repo in repos:
        try:
            languages = get_json(repo["languages_url"])
        except requests.RequestException:
            languages = {}
        repo_languages[repo["name"]] = languages
        totals.update(languages)

    events = get_json(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100")
    pushes = [e for e in events if e.get("type") == "PushEvent"]
    pushes.sort(key=lambda e: e.get("created_at", ""), reverse=True)
    return repos, totals, repo_languages, pushes[:5]


def language_planets(repos, totals, repo_languages):
    # Prioritize actual languages used in the user's repositories.
    ordered = [name for name, _ in totals.most_common() if name]
    if not ordered:
        ordered = ["C++", "Python", "C", "SQL"]
    palette = {
        "C++": (76, 153, 255), "Python": (255, 196, 91), "C": (191, 203, 214),
        "Java": (242, 126, 91), "JavaScript": (245, 218, 91), "TypeScript": (79, 153, 235),
        "HTML": (238, 119, 82), "CSS": (111, 157, 244), "Jupyter Notebook": (225, 137, 67),
        "SQL": (101, 211, 190), "Shell": (135, 194, 139), "Go": (94, 202, 218),
        "Rust": (205, 150, 113),
    }
    result = []
    for lang in ordered[:5]:
        related = [r["name"] for r in repos if repo_languages.get(r["name"], {}).get(lang, 0) > 0]
        weight = totals.get(lang, 0)
        radius = 12 + min(8, int(math.sqrt(max(weight, 1)) / 100))
        result.append({"name": lang, "repos": related[:4], "radius": radius, "color": palette.get(lang, (150, 170, 190))})
    return result


def star_field():
    # Deterministic sparse stars, intentionally irregular rather than patterned.
    import random
    rng = random.Random(31)
    points = []
    for _ in range(42):
        x, y = rng.randint(14, SIZE - 14), rng.randint(14, SIZE - 14)
        if math.hypot(x - SIZE / 2, y - SIZE / 2) > 105:
            points.append((x, y, rng.choice([1, 1, 2])))
    return points


def draw_planet(draw, cx, cy, radius, color):
    # Soft halo + shaded body, using layered circles.
    draw.ellipse((cx-radius-5, cy-radius-5, cx+radius+5, cy+radius+5), fill=(12, 28, 40))
    draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=color)
    draw.ellipse((cx-radius*0.55, cy-radius*0.72, cx+radius*0.55, cy+radius*0.42),
                 fill=tuple(min(255, int(c*1.12)) for c in color))
    draw.arc((cx-radius, cy-radius, cx+radius, cy+radius), 205, 335, fill=(235, 246, 250), width=1)


def draw_frame(index, planets, pushes, stars):
    im = Image.new("RGB", (SIZE, SIZE), BG)
    draw = ImageDraw.Draw(im)
    # Very subtle central radial haze.
    for r in range(112, 0, -8):
        alpha = int(10 * (1 - r / 120))
        col = (5 + alpha // 3, 13 + alpha, 22 + alpha * 2)
        draw.ellipse((SIZE/2-r, SIZE/2-r, SIZE/2+r, SIZE/2+r), fill=col)

    for x, y, s in stars:
        draw.ellipse((x-s, y-s, x+s, y+s), fill=(46, 73, 91))

    cx = cy = SIZE // 2
    # Orbit paths: distinct radii and slightly elliptical geometry.
    orbit_radii = [112, 150, 188, 226, 258]
    for i, planet in enumerate(planets):
        rx = orbit_radii[i]
        ry = int(rx * 0.72)
        draw.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), outline=(24, 43, 57), width=1)

    # Planets and their repository moons.
    for i, planet in enumerate(planets):
        rx = orbit_radii[i]
        ry = int(rx * 0.72)
        phase = (index / FRAMES) * 2 * math.pi * (1 if i % 2 == 0 else -1) + i * 1.1
        px = cx + math.cos(phase) * rx
        py = cy + math.sin(phase) * ry
        radius = planet["radius"]
        draw_planet(draw, int(px), int(py), radius, planet["color"])

        moons = planet["repos"]
        moon_count = len(moons)
        for m in range(min(moon_count, 4)):
            ma = phase * 2.8 + m * (2 * math.pi / max(1, min(4, moon_count)))
            mx = px + math.cos(ma) * (radius + 10)
            my = py + math.sin(ma) * (radius + 8)
            draw.ellipse((mx-2.2, my-2.2, mx+2.2, my+2.2), fill=(190, 211, 224))

        # Language label sits near planet, with no cluttering connector.
        font = load_font(10, True)
        meta_font = load_font(8)
        label = planet["name"]
        label_w = draw.textbbox((0, 0), label, font=font)[2]
        tx = px + radius + 7
        if tx + label_w + 4 > SIZE - 8:
            tx = px - radius - label_w - 7
        ty = py - 10
        draw.text((int(tx), int(ty)), label, font=font, fill=(174, 198, 212))
        repo_text = f"{len(moons)} repo" if len(moons) == 1 else f"{len(moons)} repos"
        draw.text((int(tx), int(ty + 12)), repo_text, font=meta_font, fill=(91, 124, 144))

    # Centre: temporary AP avatar mark only. No ARPAN.OS text.
    draw.ellipse((cx-49, cy-49, cx+49, cy+49), fill=(10, 20, 31), outline=(69, 178, 199), width=2)
    draw.ellipse((cx-41, cy-41, cx+41, cy+41), outline=(34, 75, 91), width=1)
    ap_font = load_font(29, True)
    bbox = draw.textbbox((0, 0), "AP", font=ap_font)
    draw.text((cx-(bbox[2]-bbox[0])/2, cy-(bbox[3]-bbox[1])/2-4), "AP", font=ap_font, fill=WHITE)

    # Recent pushes: faint comet streaks on outer paths. Number depends on recent PushEvents.
    comet_count = min(5, len(pushes))
    for j in range(comet_count):
        event_phase = (index / FRAMES) * 2 * math.pi + j * 2 * math.pi / max(1, comet_count)
        radius = 245 + j * 3
        x = cx + math.cos(event_phase) * radius
        y = cy + math.sin(event_phase) * radius * 0.72
        dx, dy = -math.sin(event_phase), math.cos(event_phase) * 0.72
        draw.line((x-dx*17, y-dy*17, x, y), fill=(42, 143, 170), width=2)
        draw.ellipse((x-3, y-3, x+3, y+3), fill=(145, 238, 248))

    # Small footer labels are part of the interface, not a brand wordmark.
    small = load_font(10)
    draw.text((20, SIZE-25), "LANGUAGES / ORBITAL SYSTEM", font=small, fill=MUTED)
    draw.text((SIZE-119, SIZE-25), f"RECENT PUSHES  {len(pushes)}", font=small, fill=MUTED)
    return im


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    try:
        repos, totals, repo_languages, pushes = collect_data()
        planets = language_planets(repos, totals, repo_languages)
    except requests.RequestException as exc:
        raise SystemExit(f"GitHub API request failed: {exc}")

    stars = star_field()
    frames = [draw_frame(i, planets, pushes, stars) for i in range(FRAMES)]
    frames[0].save(
        OUT, save_all=True, append_images=frames[1:],
        duration=FRAME_MS, loop=0, optimize=True, disposal=2
    )
    print(f"Generated {OUT} using {len(planets)} language planets and {len(pushes)} recent push events.")


if __name__ == "__main__":
    main()
