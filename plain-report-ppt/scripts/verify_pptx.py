#!/usr/bin/env python3
"""Verify a delivered .pptx: fonts == only expected font, all sz >= min_pt.

Usage:
    python verify_pptx.py path/to/deck.pptx [--font 微软雅黑] [--min-pt 18]

Exit code 0 on pass, 1 on violation, 2 on file/zip error.
"""
import argparse
import os
import re
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
import zipfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--font", default="微软雅黑")
    ap.add_argument("--min-pt", type=float, default=18.0)
    args = ap.parse_args()

    if not os.path.exists(args.pptx) or not zipfile.is_zipfile(args.pptx):
        print(f"ERROR: not a valid pptx: {args.pptx}")
        return 2

    fonts = set()
    sizes = []
    missing_font_runs = 0
    slide_count = 0
    with zipfile.ZipFile(args.pptx) as z:
        for name in z.namelist():
            if re.match(r"ppt/slides/slide\d+\.xml$", name):
                slide_count += 1
                s = z.read(name).decode("utf-8", "ignore")
                fonts.update(re.findall(r'typeface="([^"]+)"', s))
                sizes += [int(x) / 100.0 for x in re.findall(r'\bsz="(\d+)"', s)]

    bad_fonts = sorted(f for f in fonts if f != args.font)
    min_sz = min(sizes) if sizes else 0
    small = [sz for sz in sizes if sz < args.min_pt - 1e-6]
    ok = (not bad_fonts) and (not small) and slide_count > 0
    print({
        "ok": ok,
        "slides": slide_count,
        "fonts": sorted(fonts),
        "bad_fonts": bad_fonts,
        "min_pt": min_sz,
        "small_run_count": len(small),
    })
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
