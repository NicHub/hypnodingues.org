"""Régénère le WOFF2 des icônes. Dépendance : pip install "fonttools[woff]".

Ajoute les codes Unicode voulus à ICONS, puis lance ce script avec Python 3.
"""

from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont


NERD_FONTS_VERSION = "v3.5.1"
ICONS = (
    0xF2DC,  # Font Awesome : snowflake-o
)
FONT_DIR = Path(__file__).resolve().parents[2] / "themes/hypnodingues/static/assets/fonts"
FONT_FAMILY = "Fira Code NF Subset"


def main():
    source = (
        f"https://raw.githubusercontent.com/ryanoasis/nerd-fonts/{NERD_FONTS_VERSION}"
        "/patched-fonts/FiraCode/FiraCodeNerdFont-Regular.ttf"
    )
    with urlopen(source, timeout=30) as response:
        font = TTFont(BytesIO(response.read()), recalcTimestamp=False)

    options = Options()
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 10, 13, 14]
    options.ignore_missing_unicodes = False
    subset = Subsetter(options=options)
    subset.populate(unicodes=ICONS)
    subset.subset(font)

    license_text = (FONT_DIR / "fira-code-OFL.txt").read_text(encoding="utf-8")
    icon_credit = "Font Awesome by Dave Gandy (SIL OFL 1.1, https://fontawesome.com/v4/license/)."
    names = font["name"]
    for name_id, value in {
        0: f"{license_text.splitlines()[0]} {icon_credit}",
        1: FONT_FAMILY,
        3: f"{FONT_FAMILY} Regular {NERD_FONTS_VERSION}",
        4: f"{FONT_FAMILY} Regular",
        6: "FiraCodeNFSubset-Regular",
        10: f"Sous-ensemble de FiraCodeNerdFont-Regular.ttf, Nerd Fonts {NERD_FONTS_VERSION}.",
        13: f"{license_text}\n\n{icon_credit}",
        14: "https://openfontlicense.org/",
    }.items():
        names.removeNames(nameID=name_id)
        names.setName(value, name_id, 3, 1, 0x409)

    font.flavor = "woff2"
    output = FONT_DIR / "fira-code-nf-subset.woff2"
    buffer = BytesIO()
    font.save(buffer)
    output.write_bytes(buffer.getvalue())
    print(f"{output.name} : {len(ICONS)} glyphe(s), {output.stat().st_size} octets.")


if __name__ == "__main__":
    main()
