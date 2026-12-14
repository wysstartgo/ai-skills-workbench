#!/usr/bin/env python3
"""Prompt selector and face-lock builder for the 20 Taiwanese Youth Cinema scenes."""

from __future__ import annotations

import argparse
import random
import sys
from typing import List

FACE_LOCK_PREFIX = "Keep the same young East Asian woman's face and natural features from the reference photo."

SCENES = [
    {
        "id": 1,
        "slug": "soymilk-stall-dawn",
        "zh": "豆浆店热气晨光",
        "period": "dawn",
        "lens": "35mm",
        "stock": "soft-grain 35mm dawn cinema stock",
        "prompt": (
            "Thick steam diffuses chilly dawn sky light and a single bare warm bulb across an early-morning Taipei sidewalk "
            "breakfast stall with red plastic stools where a young East Asian woman is blowing gently across a metal spoon of "
            "steaming soy milk, tilts her head down with heavy-lidded eyes and pursed lips with drowsy, unhurried softness. "
            "Dressed in a boxy heather-gray sweatshirt and loose corduroy trousers, photographed with an eye-level 35mm lens "
            "softened by kitchen steam on soft-grain 35mm dawn cinema stock."
        ),
    },
    {
        "id": 2,
        "slug": "rooftop-laundry",
        "zh": "天台晾衣",
        "period": "dawn",
        "lens": "50mm",
        "stock": "35mm Eastman cinema film",
        "prompt": (
            "Reaching on tiptoe to clip a damp white shirt onto a bamboo pole, a young East Asian woman tilts her head slightly "
            "right gazing upward at brooding clouds, showing pensive, distant longing. Wearing a washed white cotton shirt and "
            "loose khaki trousers at a weathered Taipei sheet-metal rooftop beside rusted water tanks, captured via a 50mm "
            "cinema prime lens on grainy 35mm Eastman cinema film as humid teal-gray overcast daylight wraps wet concrete in quiet tension."
        ),
    },
    {
        "id": 3,
        "slug": "scooter-helmet-strap",
        "zh": "机车扣安全帽",
        "period": "dusk",
        "lens": "85mm",
        "stock": "coarse-grain 35mm cinema negative",
        "prompt": (
            "At the pillion seat of a parked scooter in a narrow Taipei lane, a young East Asian woman is fastening the chin "
            "strap of a retro white half-shell scooter helmet, ducks her chin slightly stealing an evasive glance at the side "
            "mirror with shy, fluttering nervousness. Her pale floral cotton dress paired with a vintage white scooter helmet "
            "catches warm tungsten arcade glow colliding with humid blue-green dusk, rendered on coarse-grain 35mm cinema "
            "negative via an 85mm shallow-depth cinema lens."
        ),
    },
    {
        "id": 4,
        "slug": "comic-rental-shop",
        "zh": "漫画租书店",
        "period": "indoor",
        "lens": "50mm",
        "stock": "warm-green 1990s 35mm movie stock",
        "prompt": (
            "In a vintage ringer tee worn under baggy denim overalls, a young East Asian woman is flipping plastic-wrapped rental "
            "manga inside a cramped shop aisle at crowded wooden aisles inside a 1990s Taipei comic rental shop, tilts her head "
            "playfully keeping her gaze glued to illustrated pages with a suppressed, amused grin. Flickering greenish fluorescent "
            "tubes cast muted shadows across colorful spines, captured on warm-green 1990s 35mm movie stock through a 50mm lens "
            "framing through narrow wooden shelves."
        ),
    },
    {
        "id": 5,
        "slug": "window-morning-glory",
        "zh": "窗台拨弄爬藤",
        "period": "dawn",
        "lens": "65mm",
        "stock": "Kodak 5247 cinema film",
        "prompt": (
            "Exposed on Kodak 5247 cinema film using a 65mm lens shooting past blurred iron grilles, this candid frame finds a "
            "young East Asian woman at a narrow second-floor Taipei apartment casement window, twirling a creeping morning-glory "
            "vine around rusted window ironwork. Holds a pure 90-degree profile gazing toward neighboring clotheslines with "
            "wistful, preoccupied tenderness, wearing a faded mint cotton tank top and simple plastic hairclip while muggy "
            "overcast afternoon light softly sculpts her cheek and bare shoulder."
        ),
    },
    {
        "id": 6,
        "slug": "corner-store-cooler",
        "zh": "柑仔店冰柜挑汽水",
        "period": "indoor",
        "lens": "35mm",
        "stock": "1990s 35mm movie stock",
        "prompt": (
            "In a pale-yellow cotton tee and floral cotton midi skirt, a young East Asian woman is sliding open a misted glass "
            "cooler door to reach marble soda at a cramped 1990s Taipei neighborhood corner grocery, tilts her head furrowing her "
            "brows playfully across chilled rows with indecisive, amused curiosity. Cold cyan-white fridge glow lights her face "
            "against dim warm shelves, captured on authentic 1990s 35mm movie stock through a 35mm side-front cinema lens."
        ),
    },
    {
        "id": 7,
        "slug": "afternoon-classroom",
        "zh": "午后教室",
        "period": "indoor",
        "lens": "50mm",
        "stock": "humid-tone 35mm cinema film",
        "prompt": (
            "Framed with a 50mm window-side lens past blurred desks at a scarred wooden high school desk under a slowly spinning "
            "ceiling fan, a young East Asian woman is resting one cheek on her forearm while idly tapping a pencil on a textbook, "
            "gazes sideways out wooden windows at swaying banyan leaves with listless, drowsy drift. A white cotton school blouse "
            "and navy pleated skirt gleams as diffused humid afternoon window light washes pale green classroom walls on humid-tone "
            "35mm cinema film."
        ),
    },
    {
        "id": 8,
        "slug": "shaved-ice-parlor",
        "zh": "冰果室红豆冰",
        "period": "indoor",
        "lens": "35mm",
        "stock": "Fuji 500T cinema stock",
        "prompt": (
            "Greenish overhead fluorescent tubes clash softly with rainy street daylight across a formica table inside a 1990s "
            "Taipei fruit parlor where a young East Asian woman is stirring melting red-bean shaved ice with a stainless spoon, "
            "angles her head down 45 degrees staring into swirling syrup with a wistful, hurt pout. Dressed in a faded blue "
            "striped cotton tee with a canvas satchel strap across her chest, photographed with a 35mm booth-level cinema lens "
            "on Fuji 500T cinema stock."
        ),
    },
    {
        "id": 9,
        "slug": "bubble-tea-booth",
        "zh": "泡沫红茶店摇碎冰",
        "period": "indoor",
        "lens": "85mm",
        "stock": "warm-teal 1990s 35mm cinema stock",
        "prompt": (
            "Exposed on warm-teal 1990s 35mm cinema stock using an 85mm lens framed past warm wooden booth slats, this candid "
            "frame finds a young East Asian woman at a cozy wooden booth inside a 1990s Taipei bubble-tea parlor, swirling "
            "clinking ice inside a tall glass of frothy black tea. Lowers her chin slightly peeking across the table sideways "
            "with a teasing, secretly delighted smirk, wearing a fine brown gingham cotton shirt and small digital wristwatch "
            "while warm amber wall sconces merge with damp overcast blue-gray daylight."
        ),
    },
    {
        "id": 10,
        "slug": "record-store-headphones",
        "zh": "唱片行大耳机",
        "period": "indoor",
        "lens": "50mm",
        "stock": "grainy 35mm indie-film stock",
        "prompt": (
            "Mid-motion at a cluttered 1990s Ximending independent record store, a young East Asian woman is pressing one hand "
            "over foam Walkman headphones beside album shelves, lifts her chin 15 degrees with half-closed eyes swaying gently "
            "and revealing absorbed, melodic warmth. Photographed via a 50mm angled lens past cassette racks on grainy 35mm "
            "indie-film stock, a faded oversized denim jacket over a striped cotton tee stands out as greenish overhead tubes "
            "mix with warm reflections off colorful posters."
        ),
    },
    {
        "id": 11,
        "slug": "railway-crossing-dusk",
        "zh": "平交道栅栏",
        "period": "dusk",
        "lens": "50mm",
        "stock": "grainy 35mm movie film",
        "prompt": (
            "At a 1990s Taipei suburban railway level crossing at blue-hour dusk, a lowered yellow-and-black striped crossing "
            "barrier gate lies strictly parallel to the steel train tracks, separating the asphalt road from the railway line. "
            "Standing safely on the road side in front of the lowered barrier with one hand resting on her vintage commuter bicycle "
            "handlebars, a young East Asian woman turns her head in profile looking down the parallel railway tracks with quiet "
            "anticipation, wearing a rolled-sleeve pale-blue cotton shirt and beige cotton midi skirt as red crossing warning lights "
            "glow softly against heavy teal-gray dusk clouds on grainy 35mm movie film."
        ),
    },
    {
        "id": 12,
        "slug": "tamsui-riverbank",
        "zh": "淡水河堤",
        "period": "dusk",
        "lens": "50mm",
        "stock": "teal-green 35mm cinema stock",
        "prompt": (
            "Twirling a green foxtail grass stem slowly between her fingers, a young East Asian woman angles her head 45 degrees "
            "toward hazy apartments across the water, showing vague, sighing melancholy. Wearing a faded burgundy striped "
            "long-sleeve tee and baggy washed jeans at a grassy Taipei riverside embankment overlooking gray blocks, captured via "
            "a low 50mm riverside lens on teal-green 35mm cinema stock as brooding teal-gray pre-typhoon clouds hang low over "
            "restless wind."
        ),
    },
    {
        "id": 13,
        "slug": "old-cinema-ticket-booth",
        "zh": "老戏院售票口",
        "period": "dusk",
        "lens": "50mm",
        "stock": "warm-teal 35mm cinema film",
        "prompt": (
            "Caught mid-moment at the tiled lobby entrance of an old 1990s Taipei cinema, a young East Asian woman is bracing "
            "fingertips on a worn marble ticket ledge beside painted posters, tilts her head up 25 degrees scanning hand-lettered "
            "showtimes and expressing eager, bright anticipation. Styled in a slate-blue cotton shirt, dark khaki midi skirt, "
            "and canvas sling, shot on warm-teal 35mm cinema film with a 50mm eye-level theater lobby lens under warm backlit "
            "poster boxes glowing against damp slate-blue twilight."
        ),
    },
    {
        "id": 14,
        "slug": "banyan-lane-alley-cat",
        "zh": "巷口、榕树、猫",
        "period": "dawn",
        "lens": "50mm",
        "stock": "warm-gray 35mm cinema stock",
        "prompt": (
            "Surrounded by a damp red-brick Taipei lane shaded by sprawling banyan roots, a young East Asian woman is crouching "
            "beneath hanging banyan roots coaxing a stray alley cat, bows her head 35 degrees smiling tenderly toward the pavement "
            "with gentle, relieved warmth. A low 50mm street-level lens on warm-gray 35mm cinema stock preserves a pale-yellow "
            "gingham shirt, wide washed jeans, and canvas tote beneath soft humid overcast daylight wrapping mossy bark and cotton fabric."
        ),
    },
    {
        "id": 15,
        "slug": "vhs-video-rental",
        "zh": "录像带店",
        "period": "indoor",
        "lens": "50mm",
        "stock": "green-tinted 35mm cinema stock",
        "prompt": (
            "Pale greenish overhead tubes glint off rows of plastic cassette cases across a cramped 1990s Taipei neighborhood "
            "video rental shop where a young East Asian woman is sliding a chunky plastic videotape case off crowded fluorescent "
            "shelves, tilts her head slightly reading the faded VHS back cover with thoughtful, film-lover absorption. Dressed in "
            "a slouchy pale-gray sweatshirt, straight dark jeans, and canvas bag, photographed with a 50mm lens down narrow video "
            "aisles on green-tinted 35mm cinema stock."
        ),
    },
    {
        "id": 16,
        "slug": "night-market-goldfish",
        "zh": "夜市捞金鱼",
        "period": "night",
        "lens": "35mm",
        "stock": "high-speed grainy 35mm film",
        "prompt": (
            "At a shallow glowing goldfish trough at a 1990s Taipei night market, a young East Asian woman is guiding a fragile "
            "paper scoop slowly beneath darting goldfish, bows her head intently with the tip of her tongue peeking out with "
            "fierce, playful concentration. Her boxy white cotton tee under faded denim shortalls catches warm hanging bulb "
            "reflections dancing off greenish water onto her cheeks, rendered on high-speed grainy 35mm film via a high-angle 35mm candid lens."
        ),
    },
    {
        "id": 17,
        "slug": "wheel-cake-cart",
        "zh": "夜市红豆饼",
        "period": "night",
        "lens": "85mm",
        "stock": "Kodak Vision3 500T",
        "prompt": (
            "In a chunky brown knit cardigan, white cotton tee, and plaid scarf, a young East Asian woman is splitting a freshly "
            "griddled red-bean wheel cake in cool evening mist at a steaming 1990s Taipei sidewalk wheel-cake cart at night, "
            "glances brightly toward the camera blowing steam off hot custard with warm, playful delight. Warm amber bulb light "
            "cuts vividly through humid twilight mist, captured on Kodak Vision3 500T night film through an 85mm close-up night-market lens."
        ),
    },
    {
        "id": 18,
        "slug": "night-overpass-mesh",
        "zh": "夜天桥",
        "period": "night",
        "lens": "50mm",
        "stock": "Kodak Vision3 500T",
        "prompt": (
            "Mid-motion at a mesh-enclosed pedestrian overpass above evening Taipei avenues, a young East Asian woman is gripping "
            "damp wire mesh atop a quiet Taipei evening overpass, holds a 75-degree profile watching rivers of headlights below "
            "and revealing contemplative, urban wistfulness. Photographed via a 50mm lens softening flowing night headlights on "
            "Kodak Vision3 500T cinema film, a loose navy corduroy jacket over a white tee and straight jeans stands out as warm "
            "red-and-white traffic bokeh glows beneath damp blue-green twilight."
        ),
    },
    {
        "id": 19,
        "slug": "rainy-night-bus",
        "zh": "夜间公交",
        "period": "night",
        "lens": "50mm",
        "stock": "Kodak 500T",
        "prompt": (
            "Sickly greenish cabin fluorescent tubes mingle with warm wet streetlamp smears across a rattling late-night Taipei "
            "commuter bus in steady rain where a young East Asian woman is pressing her forehead lightly against a misted window "
            "hugging a bookbag, lets her gaze sink toward passing amber taillights outside with fragile, drained exhaustion. "
            "Dressed in a slouchy navy knit cardigan over a white collared shirt, photographed with a 50mm interior bus lens on Kodak 500T night cinema stock."
        ),
    },
    {
        "id": 20,
        "slug": "scooter-pillion-breeze",
        "zh": "机车后座",
        "period": "dusk",
        "lens": "50mm",
        "stock": "35mm motion-blurred dusk cinema stock",
        "prompt": (
            "Through a 50mm side-tracking dusk lens on 35mm motion-blurred dusk cinema stock, a young East Asian woman is riding "
            "pillion on a scooter gliding down a lamp-lit Taipei boulevard at humid blue hour. Closes her eyes softly leaning "
            "into humid evening wind, radiating relieved, tender freedom, clad in a fluttering pale-blue cotton shirt and retro "
            "white half-helmet while warm streetlamp streaks and cool teal twilight wash grainy film."
        ),
    },
]


def find_scene(selector: str) -> dict:
    """Resolve scene by 1-based numeric ID or partial slug/Chinese title."""
    if selector.isdigit():
        num = int(selector)
        for s in SCENES:
            if s["id"] == num:
                return s
    low = selector.lower()
    for s in SCENES:
        if low in s["slug"] or selector in s["zh"]:
            return s
    raise KeyError(selector)


def format_prompt(scene: dict, face_lock: bool, extra: str, aspect: str) -> str:
    """Assemble final English prompt with optional face lock, extra notes, and aspect ratio."""
    parts = []
    if face_lock:
        parts.append(FACE_LOCK_PREFIX)
    parts.append(scene["prompt"])
    if extra:
        parts.append(extra.strip().rstrip(".") + ".")
    if aspect:
        parts.append(f"Aspect ratio {aspect}.")
    return " ".join(parts)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Taiwanese Youth Cinema 20-Scene Prompt CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List available 1990s Taipei cinema scenes")
    p_list.add_argument("--period", default="all", choices=["all", "dawn", "indoor", "dusk", "night"])

    p_build = sub.add_parser("build", help="Render an English image prompt for a scene")
    p_build.add_argument("--scene", required=True, help="Scene number 1..20 or slug/title keyword")
    p_build.add_argument("--face-lock", action="store_true", help="Prepend reference photo face-lock line")
    p_build.add_argument("--extra", default="", help="Optional custom hair/glasses/mood detail")
    p_build.add_argument("--aspect", default="", help="Optional aspect ratio note e.g. 3:4 or 16:9")

    p_rand = sub.add_parser("random", help="Pick a random scene prompt")
    p_rand.add_argument("--face-lock", action="store_true")
    p_rand.add_argument("--aspect", default="")

    args = parser.parse_args(argv)

    if args.cmd == "list":
        for s in SCENES:
            if args.period == "all" or s["period"] == args.period:
                print(f"{s['id']:02d} | {s['period']:6s} | {s['lens']:4s} | {s['zh']} ({s['slug']}) — {s['stock']}")
        return 0

    if args.cmd == "build":
        try:
            sc = find_scene(args.scene)
        except KeyError:
            print(f"Scene not found: {args.scene}", file=sys.stderr)
            return 2
        print(f"# {sc['id']:02d}｜{sc['zh']} ({sc['lens']}, {sc['stock']})\n")
        print(format_prompt(sc, args.face_lock, args.extra, args.aspect))
        return 0

    if args.cmd == "random":
        sc = random.choice(SCENES)
        print(f"# {sc['id']:02d}｜{sc['zh']} ({sc['lens']}, {sc['stock']})\n")
        print(format_prompt(sc, args.face_lock, "", args.aspect))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
