#!/usr/bin/env python3
"""Assemble Reading Room from the two readers' static build outputs."""

import argparse
import re
import shutil
from pathlib import Path


def link_to_room(page, home):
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
    page.write_text(markup, encoding="utf-8")


def assemble(retention, atlas, output):
    # Publish both the original reading URLs and the nested novel reader.
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(retention, output)
    nested = output / "retention-line"
    shutil.copytree(retention, nested)
    for folder, home in ((output, "./"), (nested, "../")):
        for page in folder.glob("*.html"):
            link_to_room(page, home)
    shutil.copyfile(Path(__file__).with_name("index.html"), output / "index.html")
    shutil.copytree(atlas, output / "atlas")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retention", required=True, type=Path)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assemble(args.retention, args.atlas, args.output)
