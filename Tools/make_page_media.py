"""Packs the game's own art into docs/media for the download page. Run from the repo root.

For match.mp4 (the page) and gameplay.gif (the README), record a match first (see
Assets/Editor/RecordMatch.cs), then pass the first and last picture to keep. The video
needs ffmpeg on the PATH: python Tools/make_page_media.py 120 398
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

ART = Path("Assets/Art")
OUT = Path("docs/media")
FIGHTERS = "Fern Ember Luna Bram Zephyr Volt Nyx Marin".split()
MOVES = "Idle Punch Kick Special Ultimate".split()
ARENAS = "Forest Moonlit Ember Skyward Stormglass Hollowroot".split()  # same order as the game
LEFT, CELL_W, CELL_H, BELOW = 40, 332, 226, 5  # crop box that holds every pose of every fighter


def save(image, name, width=None, **options):
    if width:
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "WEBP", method=4, **options)


def sheet(fighter):
    """One row per move, ten frames across, every foot on the same line."""
    page = Image.new("RGBA", (CELL_W * 10, CELL_H * len(MOVES)))
    for row, move in enumerate(MOVES):
        for frame in range(10):
            pose = Image.open(ART / "CharactersRework" / fighter / move / f"{frame + 1:02d}.png").convert("RGBA")
            foot = 288 if pose.height == 320 else 233
            box = (LEFT, foot + BELOW - CELL_H, LEFT + CELL_W, foot + BELOW)
            left, top, right, bottom = pose.getbbox()
            assert box[0] <= left and box[1] <= top and right <= box[2] and bottom <= box[3], (fighter, move, frame)
            page.paste(pose.crop(box), (frame * CELL_W, row * CELL_H))
    return page


def gameplay(first, last, width=576):
    """The recorder saves 30 pictures a second. The video keeps them all, the GIF every third."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(first),
                    "-i", "Build/recording/%04d.png", "-frames:v", str(last - first + 1), "-c:v", "libx264",
                    "-crf", "29", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(OUT / "match.mp4")], check=True)
    save(Image.open(f"Build/recording/{first:04d}.png").convert("RGB"), "match.webp", quality=80)
    # One shared palette keeps the GIF's colours steady.
    size = (width, width * 9 // 16)
    frames = [Image.open(f"Build/recording/{i:04d}.png").convert("RGB").resize(size, Image.LANCZOS)
              for i in range(first, last + 1, 3)]
    for before, now in zip(frames, frames[1:]):
        # Pixels that barely changed keep their old colour, which makes the file about 15% smaller.
        change = ImageChops.difference(before, now).split()
        still = ImageChops.lighter(ImageChops.lighter(*change[:2]), change[2]).point(lambda v: 255 * (v <= 10))
        now.paste(before, mask=still)
    sample = frames[:: max(1, len(frames) // 12)]
    strip = Image.new("RGB", (width, size[1] * len(sample)))
    for i, frame in enumerate(sample):
        strip.paste(frame, (0, i * size[1]))
    # Median cut spends nearly every colour on the big blue scene and turns orange hair brown,
    # so 40 more colours come from max coverage, which looks for the extremes.
    scene = strip.quantize(56, method=Image.Quantize.MEDIANCUT).getpalette()[:168]
    bright = strip.quantize(40, method=Image.Quantize.MAXCOVERAGE).getpalette()[:120]
    palette = Image.new("P", (1, 1))
    palette.putpalette(scene + bright)
    frames = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    times = [100] * (len(frames) - 1) + [1200]
    frames[0].save(OUT / "gameplay.gif", save_all=True, append_images=frames[1:], duration=times, loop=0, disposal=1)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        gameplay(int(sys.argv[1]), int(sys.argv[2]))
        sys.exit()
    save(Image.open(ART / "Arcade/BattleBackdrop.png"), "hero.webp", quality=82)
    logo = Image.open(ART / "Arcade/TitleLogo.png")
    save(logo.crop(logo.getbbox()), "logo.webp", 900, quality=88)
    save(Image.open(ART / "Arcade/TitleBackdrop.png").convert("RGB"), "finale.webp", quality=82)
    for index, arena in enumerate(ARENAS):
        save(Image.open(ART / "Arcade/Maps" / f"{arena}.png").convert("RGB"), f"arena-{index}.webp", quality=76)
    for name in FIGHTERS:
        face = Image.open(ART / "SelectionV10/Portraits" / f"{name}.png").convert("RGBA")
        # The square that fits inside the round portrait, so a roster tile has no empty corners.
        edge = round(face.width * 0.15)
        inside = face.crop((edge, edge, face.width - edge, face.height - edge)).convert("RGB")
        save(inside, f"face-{name.lower()}.webp", 420, quality=80)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda name: save(sheet(name), f"{name.lower()}.webp", quality=84), FIGHTERS))
    for name, shot in {"select": "CharacterSelect", "arena": "StageSelect"}.items():
        save(Image.open(f"Documentation/RuneRumble-{shot}.png").convert("RGB"), f"shot-{name}.webp", quality=82)
    social = Image.open(ART / "Arcade/BattleBackdrop.png").convert("RGB").crop((0, 0, 1672, 878)).resize((1200, 630), Image.LANCZOS)
    badge = logo.crop(logo.getbbox()).resize((520, 334), Image.LANCZOS)
    social.paste(badge, (50, 148), badge)
    social.save(OUT / "social.jpg", quality=86)
