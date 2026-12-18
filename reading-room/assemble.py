#!/usr/bin/env python3
"""Assemble Reading Room from the two readers' static build outputs."""

import argparse
import hashlib
import os
import re
import shutil
from pathlib import Path


def reader_head(page, output, work):
    room_root = Path(os.path.relpath(output, page.parent))
    scripts = ["reading-progress.js"]
    if work in {"novel", "atlas"}:
        scripts.append("reading-navigation.js")
    includes = "".join(f'<script src="{(room_root / name).as_posix()}" defer></script>' for name in scripts)
    return (
        f'<meta name="reading-room-work" content="{work}">'
        f'{includes}\n</head>'
    )


def link_to_room(page, output, home):
    markup = page.read_text(encoding="utf-8")
    label = "Читальный зал" if page.name.endswith(".ru.html") else "Reading Room"
    markup = re.sub(
        r'<a class="wordmark" href="[^"]+">[^<]+</a>',
        f'<a class="wordmark" href="{home}">{label}</a>',
        markup,
        count=1,
    )
    markup = re.sub(
        r'(<a [^>]*\bdata-room-home href=")[^"]+(")',
        rf'\g<1>{home}\2',
        markup,
    )
    if "<article " in markup:
        work = "novel"
        if page.name.startswith("questionable-sequence."):
            work = "story"
        elif page.name.startswith("nate-soares-interview."):
            work = "interview"
        markup = markup.replace("</head>", reader_head(page, output, work), 1)
    page.write_text(markup, encoding="utf-8")


def publish_figures(destination):
    source = Path(__file__).with_name("figures")
    destination.mkdir(exist_ok=True)
    for image in source.glob("*.webp"):
        shutil.copyfile(image, destination / image.name)

    # These animated WebPs were imported in binary chunks. Verify the
    # original Git blob ID before publishing each reassembled image.
    for name, expected in {
        "1-20.webp": "e8db8e9fc51521a8ede1558aeb9a7d91ff082474",
        "1-23.webp": "fdb3ad872a89051552b1ee58201187b79672607e",
    }.items():
        chunks = sorted((source / "parts").glob(name + ".*"))
        data = b"".join(chunk.read_bytes() for chunk in chunks)
        header = f"blob {len(data)}\0".encode()
        if hashlib.sha1(header + data).hexdigest() != expected:
            raise ValueError(f"Corrupt or missing Atlas figure {name}")
        (destination / name).write_bytes(data)


def assemble(retention, atlas, output):
    # Publish both the original reading URLs and the nested novel reader.
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(retention, output)
    nested = output / "retention-line"
    shutil.copytree(retention, nested)
    for folder, home in ((output, "./"), (nested, "../")):
        for page in folder.glob("*.html"):
            link_to_room(page, output, home)
    for name in ("index.html", "reading-progress.js", "reading-navigation.js", "hungerspelen.html"):
        shutil.copyfile(Path(__file__).with_name(name), output / name)
    shutil.copytree(atlas, output / "atlas")
    publish_figures(output / "atlas" / "figures")
    for page in (output / "atlas" / "chapters").glob("*/*/*/index.html"):
        markup = page.read_text(encoding="utf-8")
        if "ai-safety-atlas.com/_astro/" in markup:
            raise ValueError(f"External Atlas asset in {page}")
        for name in re.findall(r'src="[^"]*/figures/([\d-]+\.webp)"', markup):
            if not (output / "atlas" / "figures" / name).is_file():
                raise FileNotFoundError(f"{page} references missing figure {name}")
        if "data-chapter-article" in markup:
            page.write_text(markup.replace("</head>", reader_head(page, output, "atlas"), 1), encoding="utf-8")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retention", required=True, type=Path)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assemble(args.retention, args.atlas, args.output)
