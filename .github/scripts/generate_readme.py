#!/usr/bin/env python3

import os
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import quote
from PIL import Image


BADGE_BG = "30363d"
BADGE_ACCENT = "7c6ff7"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".bmp", ".tif", ".tiff"}
ROOT = Path(__file__).resolve().parents[2]
README_DIR = ROOT / ".github"
README_FILE = README_DIR / "README.md"
REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "kharkwalsuraj/wallpapers")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")


@dataclass
class StructImg:
    name: str
    source: Path
    dimension: tuple[int, int]


def format_size(size: int) -> str:
    """Format a file size using binary units."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.1f}{unit}" if unit != "B" else f"{size}B"
        size /= 1024

    return f"{size:.1f}TB"


def badge(key: str, value: str) -> str:
    """Generate a Shields.io badge."""
    label = quote(key.replace("-", "--"), safe="")
    message = quote(value.replace("-", "--"), safe="")

    return (
        f"<img src='https://img.shields.io/badge/"
        f"{label}-{message}-{BADGE_ACCENT}"
        f"?style=for-the-badge&amp;labelColor={BADGE_BG}' "
        f"alt='{escape(key)}: {escape(value, quote=True)}'>"
    )


def preview_url(path: Path) -> str:
    """Return an image path relative to .github/README.md."""
    relative = os.path.relpath(path, start=README_DIR)
    return quote(relative.replace(os.sep, "/"), safe="/")


def download_url(path: Path) -> str:
    """Direct raw download URL for a single image (no archive, no history)."""
    image_path = quote(path.relative_to(ROOT).as_posix(), safe="/")
    branch = quote(BRANCH, safe="")
    return (
        f"https://github.com/{REPOSITORY}/raw/refs/heads/"
        f"{branch}/{image_path}?download=1"
    )


def wallpaper(image: StructImg) -> str:
    """Generate one full-width wallpaper entry: image, then name, then size."""
    width, height = image.dimension
    dimensions = f"{width} × {height}"
    size = format_size(image.source.stat().st_size)
    name = escape(image.name, quote=True)
    source = preview_url(image.source)
    download = download_url(image.source)

    return (
        f"<p align='center'><a href='{download}'>"
        f"<img src='{source}' alt='{name}' width='100%' "
        "style='display:block;width:100%;height:auto;border:0;'>"
        "</a></p>"
        f"<p align='center'>{name}<br>"
        f"<code>{dimensions}</code>&nbsp;·&nbsp;<code>{size}</code></p>"
    )


def gallery(images: list[StructImg]) -> str:
    """Generate a vertical gallery with one wallpaper per row."""
    if not images:
        return "<p>No wallpapers found.</p>"

    return "\n".join(wallpaper(image) for image in images)


# Find wallpapers. No conversion — files are read as-is for their dimensions.
images = []

for file in ROOT.rglob("*"):
    if not file.is_file():
        continue

    relative_parts = file.relative_to(ROOT).parts

    if any(part in {".git", ".github"} for part in relative_parts):
        continue

    if file.suffix.lower() not in IMAGE_EXTENSIONS:
        continue

    try:
        with Image.open(file) as image:
            dimensions = image.size
    except (OSError, ValueError):
        print(f"Skipping invalid image: {file}")
        continue

    images.append(StructImg(name=file.name, source=file, dimension=dimensions))


# Calculate repository content size, excluding .git and .github.
file_bytes = sum(
    file.stat().st_size
    for file in ROOT.rglob("*")
    if file.is_file()
    and not any(part in {".git", ".github"} for part in file.relative_to(ROOT).parts)
)

# Generate Readme
README_DIR.mkdir(parents=True, exist_ok=True)
content = "\n\n".join((
    "<div align='center'>"
    "<h1>Wallpapers</h1>"
    "<p>A curated collection of high-resolution wallpapers.</p>"
    "</div>",

    "<div align='center'>"
    f"{badge('Repository Size', format_size(file_bytes))} "
    f"{badge('Wallpapers', str(len(images)))}"
    "</div>",

    "<h2 align='center'>Gallery</h2>",

    gallery(images),
))

README_FILE.write_text(content + "\n", encoding="utf-8")

print(f"README generated: {README_FILE}")
print(f"Wallpapers: {len(images)}")
print(f"Repository content size: {format_size(file_bytes)}")
