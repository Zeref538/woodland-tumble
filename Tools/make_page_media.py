"""Packs the game's own art into docs/media for the download page. Run from the repo root."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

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


if __name__ == "__main__":
    save(Image.open(ART / "Arcade/BattleBackdrop.png"), "hero.webp", quality=82)
    logo = Image.open(ART / "Arcade/TitleLogo.png")
    save(logo.crop(logo.getbbox()), "logo.webp", 900, quality=88)
    brush = Image.open(ART / "Arcade/BrushBand.png")
    save(brush.crop(brush.getbbox()), "brush.webp", 900, quality=80)
    for index, arena in enumerate(ARENAS):
        picture = Image.open(ART / "Arcade/Maps" / f"{arena}.png")
        save(picture, f"arena-{index}.webp", 1280, quality=78)
        save(picture, f"arena-{index}-s.webp", 224, quality=80)
    icons = Image.new("RGBA", (96 * 3, 96 * len(FIGHTERS)))
    for row, name in enumerate(FIGHTERS):
        face = Image.open(ART / "SelectionV10/Portraits" / f"{name}.png").convert("RGBA")
        save(face.crop(face.getbbox()), f"face-{name.lower()}.webp", 192, quality=84)
        for column, skill in enumerate(("Punch", "Kick", "Special")):
            icon = Image.open(ART / "UI/SkillIcons" / name / f"{skill}.png").convert("RGBA")
            icons.paste(icon.resize((96, 96), Image.LANCZOS), (column * 96, row * 96))
    save(icons, "icons.webp", quality=86)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda name: save(sheet(name), f"{name.lower()}.webp", quality=84), FIGHTERS))
    for name, shot in {"select": "CharacterSelect", "arena": "StageSelect", "fall": "Fall", "fight": "HUD"}.items():
        save(Image.open(f"Documentation/RuneRumble-{shot}.png").convert("RGB"), f"shot-{name}.webp", quality=82)
    social = Image.open(ART / "Arcade/BattleBackdrop.png").convert("RGB").crop((0, 0, 1672, 878)).resize((1200, 630), Image.LANCZOS)
    badge = logo.crop(logo.getbbox()).resize((520, 334), Image.LANCZOS)
    social.paste(badge, (50, 148), badge)
    social.save(OUT / "social.jpg", quality=86)
