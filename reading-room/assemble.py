#!/usr/bin/env python3
"""Assemble Reading Room from the two readers' static build outputs."""

import argparse
import os
import re
import shutil
from pathlib import Path


def progress_script(page, output, work):
    src = Path(os.path.relpath(output / "reading-progress.js", page.parent)).as_posix()
    return (
        f'<meta name="reading-room-work" content="{work}">'
        f'<script src="{src}" defer></script>\n</head>'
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
        markup = markup.replace("</head>", progress_script(page, output, work), 1)
    page.write_text(markup, encoding="utf-8")


def assemble(retention, atlas, output):
    # Publish both the original reading URLs and the nested novel reader.
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(retention, output)
    nested = output / "retention-line"
    shutil.copytree(retention, nested)
    for folder, home in ((output, "./"), (nested, "../")):
        for page in folder.glob("*.html"):
            link_to_room(page, output, home)
    shutil.copyfile(Path(__file__).with_name("index.html"), output / "index.html")
    shutil.copyfile(Path(__file__).with_name("reading-progress.js"), output / "reading-progress.js")
    shutil.copytree(atlas, output / "atlas")
    for page in (output / "atlas" / "chapters").glob("*/*/*/index.html"):
        markup = page.read_text(encoding="utf-8")
        if "data-chapter-article" in markup:
            page.write_text(markup.replace("</head>", progress_script(page, output, "atlas"), 1), encoding="utf-8")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retention", required=True, type=Path)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assemble(args.retention, args.atlas, args.output)
