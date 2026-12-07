"""Candidate files for the same three text styles in raster and TGS output."""
import os
from pathlib import Path

WINDOWS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
MAC = Path("/System/Library/Fonts/Supplemental")
ASSETS = Path(__file__).resolve().parents[2] / "assets" / "fonts"


def style_files(dejavu, liberation, windows, mac, bundled=None):
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu") / dejavu,
        Path("/usr/share/fonts/truetype/liberation") / liberation,
        Path("/usr/share/fonts/truetype/liberation2") / liberation,
        WINDOWS / windows,
        MAC / mac,
    ]
    if bundled:
        candidates.append(ASSETS / bundled)
    return [str(p) for p in candidates]


SYSTEM_FONTS = {
    "bold_sans": style_files("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "Poppins-ExtraBold.ttf"),
    "serif": style_files("DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf", "timesbd.ttf", "Times New Roman Bold.ttf"),
    "mono": style_files("DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf", "consolab.ttf", "Courier New Bold.ttf", "RubikMonoOne-Regular.ttf"),
}


def preferred_path(style):
    files = SYSTEM_FONTS[style]
    return next((p for p in files if os.path.isfile(p)), files[0])
