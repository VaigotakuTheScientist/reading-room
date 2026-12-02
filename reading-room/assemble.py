#!/usr/bin/env python3
"""Assemble the Reading Room from the two readers' static build outputs."""

import argparse
import re
import shutil
from pathlib import Path


def link_to_room(page, css_class, label):
    markup = page.read_text(encoding="utf-8")
    pattern = rf'<a class="{css_class}" href="[^"]+">[^<]+</a>'
    link = f'<a class="{css_class}" href="../">{label}</a>'
    markup, changed = re.subn(pattern, link, markup, count=1)
    if changed != 1:
        raise ValueError(f"Could not find the homepage wordmark in {page}")
    page.write_text(markup, encoding="utf-8")


def assemble(retention, atlas, output):
    # Preserve the novel's published URLs as well as its new entry point.
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(retention, output)
    shutil.copyfile(Path(__file__).with_name("index.html"), output / "index.html")
    shutil.copytree(retention, output / "retention-line")
    shutil.copytree(atlas, output / "atlas")
    link_to_room(output / "retention-line" / "index.html", "wordmark", "Reading Room")
    link_to_room(output / "retention-line" / "index.ru.html", "wordmark", "Читальный зал")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retention", required=True, type=Path)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assemble(args.retention, args.atlas, args.output)
