"""Remove the empty bottom margin from the paired 2D/3D plates."""

import argparse
from pathlib import Path

from PIL import Image, ImageChops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=Path, help="Folder with the previous version's figures.")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for number in (36, 37, 38, 39, 40, 41, 43, 45, 46):
        source, = args.originals.glob(f"图{number}*.png")
        with Image.open(source) as original:
            rgb = original.convert("RGB")
            bottom = round(rgb.height * .92)
            trim = rgb.crop((0, bottom, rgb.width, rgb.height))
            delta = ImageChops.difference(trim, Image.new("RGB", trim.size, "white"))
            if max(upper for _, upper in delta.getextrema()) > 5:
                raise ValueError(f"Non-white pixels in bottom margin of {source.name}")
            rgb.crop((0, 0, rgb.width, bottom)).save(args.output / source.name, dpi=(320, 320))


if __name__ == "__main__":
    main()
