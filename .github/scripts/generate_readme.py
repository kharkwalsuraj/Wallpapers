#!/usr/bin/env python3

import os
from html import escape
from pathlib import Path
from urllib.parse import quote
from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
README_DIR = ROOT / ".github"
README_FILE = README_DIR / "README.md"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".bmp", ".tif", ".tiff"}


def format_size(size: int) -> str:
    """Format a file size using binary units."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.1f}{unit}" if unit != "B" else f"{size}B"
        size /= 1024

    return f"{size:.1f}TB"


# Find wallpapers. No conversion — files are read as-is for their dimensions.
# Each entry is a tuple: (name, source, dimension).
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

    images.append((file.name, file, dimensions))


# Calculate repository content size, excluding .git and .github.
file_bytes = sum(
    file.stat().st_size
    for file in ROOT.rglob("*")
    if file.is_file()
    and not any(part in {".git", ".github"} for part in file.relative_to(ROOT).parts)
)

# GitHub archive URL: snapshot of the branch, no Git history.
zip_url = (
    f"https://github.com/"
    f"{os.environ.get('GITHUB_REPOSITORY', 'kharkwalsuraj/wallpapers')}/archive/refs/heads/"
    f"{os.environ.get('GITHUB_REF_NAME', 'main')}.zip"
)

# Build the gallery: image first, then name + dimensions + size below it.
# Each image links to its own path in the repo; GitHub shows the download button.
entries = []

for name, source_path, dimension in images:
    width, height = dimension
    name_escaped = escape(name, quote=True)
    source = quote(os.path.relpath(source_path, start=README_DIR).replace(os.sep, "/"), safe="/")

    entries.append(
        f"<p align='center'><a href='{source}'>"
        f"<img src='{source}' alt='{name_escaped}' width='100%' "
        "style='display:block;width:100%;height:auto;border:0;'>"
        "</a></p>"
        f"<p align='center'>{name_escaped}<br>"
        f"<code>{width} × {height}</code>&nbsp;·&nbsp;"
        f"<code>{format_size(source_path.stat().st_size)}</code></p>"
    )

# Generate Readme
README_DIR.mkdir(parents=True, exist_ok=True)
content = "\n\n".join((
    "<div align='center'>"
    "<h1>Wallpapers</h1>"
    "<p>A curated collection of high-resolution wallpapers.</p>"
    "</div>",

    "<div align='center'>"
    f"<a href='{zip_url}'>"
    f"<img src='https://img.shields.io/badge/"
    f"Repository_Size-{quote(format_size(file_bytes), safe='')}-7c6ff7"
    "?style=for-the-badge&amp;labelColor=30363d' alt='Repository Size'>"
    "</a> "
    f"<a href='{zip_url}'>"
    f"<img src='https://img.shields.io/badge/"
    f"Wallpapers-{len(images)}-7c6ff7"
    "?style=for-the-badge&amp;labelColor=30363d' alt='Wallpapers'>"
    "</a>"
    "</div>",

    "<h2 align='center'>Gallery</h2>",

    "\n".join(entries) if entries else "<p>No wallpapers found.</p>",
))

README_FILE.write_text(content + "\n", encoding="utf-8")

print(f"README generated: {README_FILE}")
print(f"Wallpapers: {len(images)}")
print(f"Repository content size: {format_size(file_bytes)}")
