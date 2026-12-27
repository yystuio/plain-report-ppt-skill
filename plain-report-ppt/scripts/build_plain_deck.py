#!/usr/bin/env python3
"""Generate a plain, non-AI-looking unit-report PPTD deck from a JSON spec.

Usage:
    python build_plain_deck.py spec.json out_dir

spec.json schema:
{
  "title": "蓝碳计量技术方案",
  "subtitle": "——碳储量本底调查与碳汇监测核算",
  "scope": "适用生态系统：红树林 · 海草床 · 滨海盐沼",   # optional
  "unit": "××××××",
  "date": "2026 年 12 月",
  "style": 2,                        # 1..5, see references/styles.md
  "min_font": 18,                    # default 18, never below 18 for body
  "slides": [
    {"title": "一、方案目标与适用范围",
     "paras": [["编制目标：", "建立……"], ["基本原则：", "优先……"]],
     "marginTop": 11}               # optional paragraph gap, default auto
  ]
}

Output: <out_dir>/<slug>.pptd and <out_dir>/pages/*.page
All text uses 微软雅黑 and fontSize >= min_font (>=18). Never pass table styles
with small fonts. Run `kimi-slides check <out_dir> -s all` afterwards.
"""
import json
import math
import os
import re
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import yaml

FONT = "微软雅黑"

STYLES = {
    1: {"primary": "#1F4E79", "text": "#262626", "muted": "#595959", "header": "line", "th_bg": "#1F4E79", "th_fg": "#FFFFFF"},
    2: {"primary": "#1B365D", "text": "#262626", "muted": "#595959", "header": "bar", "th_bg": "#1B365D", "th_fg": "#FFFFFF"},
    3: {"primary": "#262626", "text": "#000000", "muted": "#404040", "header": "thick", "th_bg": "#E7E6E6", "th_fg": "#000000"},
    4: {"primary": "#0F4C5C", "text": "#262626", "muted": "#4A6B74", "header": "vbar", "th_bg": "#0F4C5C", "th_fg": "#FFFFFF"},
    5: {"primary": "#000000", "text": "#1A1A1A", "muted": "#595959", "header": "thin_gray", "th_bg": "#F2F2F2", "th_fg": "#000000"},
}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rich_para(item):
    if isinstance(item, str):
        return f"<p>{item}</p>"
    lead, body = item[0], item[1]
    if lead:
        return f"<p><strong>{esc(lead)}</strong>{esc(body)}</p>"
    return f"<p>{esc(body)}</p>"


def plain_len(s):
    return len(re.sub(r"<[^>]+>", "", s))


def est_h(paras_html, fs, mt, width=864, lh=1.3):
    per_line = max(10, int((width - 16) / fs) - 4)
    h = 0.0
    for i, p in enumerate(paras_html):
        lines = max(1, math.ceil(plain_len(p) / per_line))
        h += lines * fs * lh
        if i > 0:
            h += mt
    return h


def rect(elid, bounds, color):
    return {"elementId": elid, "elementType": "shape", "bounds": bounds,
            "shapeName": "rect", "fill": {"type": "solid", "color": color}}


def text_el(elid, bounds, text, fs, color, bold=False, align=("left", "middle"),
            wrap=False, lh=None, mt=None):
    c = {"text": text, "fontSize": fs, "color": color, "fontFamily": FONT,
         "align": list(align), "wrap": wrap}
    if bold:
        c["bold"] = True
    if lh is not None:
        c["lineHeight"] = lh
    if mt is not None:
        c["marginTop"] = mt
    return {"elementId": elid, "elementType": "text", "bounds": bounds, "content": c}


def header_elements(style, title):
    p = style["primary"]
    kind = style["header"]
    if kind == "bar":
        return [
            rect("topbar", [0, 0, 960, 76], "$primary"),
            text_el("title", [44, 13, 872, 50], title, 27, "#FFFFFF", True),
        ]
    els = []
    if kind == "vbar":
        els.append(rect("vbar", [48, 20, 7, 40], "$primary"))
        els.append(text_el("title", [66, 14, 850, 50], title, 28, "$primary", True))
        els.append(rect("title-rule", [48, 78, 864, 1], "#BFBFBF"))
    elif kind == "thick":
        els.append(text_el("title", [48, 16, 864, 48], title, 28, "$primary", True))
        els.append(rect("rule-1", [48, 74, 864, 4], "$primary"))
        els.append(rect("rule-2", [48, 83, 864, 1.2], "$primary"))
    elif kind == "thin_gray":
        els.append(text_el("title", [48, 16, 864, 48], title, 28, "$primary", True))
        els.append(rect("title-rule", [48, 76, 864, 1.2], "#808080"))
    else:
        els.append(text_el("title", [48, 16, 864, 48], title, 28, "$primary", True))
        els.append(rect("title-rule", [48, 76, 864, 2], "$primary"))
    return els


def build(spec, out_dir):
    style = STYLES[int(spec.get("style", 2))]
    min_font = max(18, int(spec.get("min_font", 18)))
    pages_dir = os.path.join(out_dir, "pages")
    os.makedirs(pages_dir, exist_ok=True)
    for old in os.listdir(pages_dir):
        if old.endswith(".page"):
            os.remove(os.path.join(pages_dir, old))

    page_files = []
    p = style["primary"]
    mt_x = style["muted"]
    # Cover (Style 2 full navy band; others clean white with rule)
    cov_els = []
    if style["header"] == "bar":
        cov_els.append(rect("band", [0, 0, 960, 228], "$primary"))
        cov_els.append(text_el("title", [64, 56, 840, 72], spec["title"], 44, "#FFFFFF", True))
        if spec.get("subtitle"):
            cov_els.append(text_el("subtitle", [64, 142, 840, 44], spec["subtitle"], 24, "#E6EEF7"))
    else:
        cov_els.append(text_el("title", [72, 128, 824, 70], spec["title"], 40, "$primary", True))
        if spec.get("subtitle"):
            cov_els.append(text_el("subtitle", [72, 208, 824, 42], spec["subtitle"], 24, "$muted"))
        if style["header"] == "thick":
            cov_els.append(rect("r1", [72, 272, 816, 4], "$primary"))
            cov_els.append(rect("r2", [72, 283, 816, 1.2], "$primary"))
        else:
            col = "#808080" if style["header"] == "thin_gray" else "$primary"
            cov_els.append(rect("r1", [72, 274, 120, 3], col))
    if spec.get("scope"):
        cov_els.append(text_el("scope", [64, 274, 840, 40], spec["scope"], 20, "$muted"))
    cov_els.append(text_el(
        "info", [64, 344, 840, 120],
        f"<p>汇报单位：{esc(spec.get('unit', '××××××'))}</p><p>日期：{esc(spec.get('date', '2026 年 12 月'))}</p>",
        22, "$text", False, ("left", "top"), True, lh=1.7))
    cov_page = {"pageType": "cover", "background": {"type": "solid", "color": "#FFFFFF"}, "elements": cov_els}
    with open(os.path.join(out_dir, "pages", "p01_cover.page"), "w", encoding="utf-8") as f:
        yaml.safe_dump(cov_page, f, allow_unicode=True, sort_keys=False)
    page_files.append("pages/p01_cover.page")

    for idx, s in enumerate(spec.get("slides", []), start=2):
        paras_html = [rich_para(x) for x in s["paras"]]
        base_mt = int(s.get("marginTop", 10))
        # Try 20pt first for fuller pages, fall back to min_font (>=18)
        candidates = [20, min_font] if min_font < 20 else [min_font]
        chosen_fs, chosen_mt = candidates[-1], base_mt
        for fs in candidates:
            for mt in (base_mt + 2, base_mt, max(4, base_mt - 2)):
                if est_h(paras_html, fs, mt) <= 402:
                    chosen_fs, chosen_mt = fs, mt
                    break
            else:
                continue
            break
        est = est_h(paras_html, chosen_fs, chosen_mt)
        els = header_elements(style, s["title"])
        body_y = 98
        body_h = 414
        els.append(text_el("body", [48, body_y, 864, body_h], "".join(paras_html),
                           chosen_fs, "$text", False, ("left", "top"), True, lh=1.3, mt=chosen_mt))
        page = {"pageType": "content", "background": {"type": "solid", "color": "#FFFFFF"}, "elements": els}
        fn = f"pages/p{idx:02d}_s{idx-1:02d}.page"
        with open(os.path.join(out_dir, fn), "w", encoding="utf-8") as f:
            yaml.safe_dump(page, f, allow_unicode=True, sort_keys=False)
        page_files.append(fn)
        if est > 408:
            print(f"WARN: slide {idx} '{s['title']}' est height {est:.0f} tight; check screenshot or split page")

    # Optional final page
    if spec.get("final_page", True):
        end_els = [
            rect("topline", [0, 0, 960, 16], "$primary"),
            text_el("endtext", [80, 200, 800, 80], "汇报完毕  请批评指正", 40, "$primary", True, ("center", "middle")),
            text_el("endsub", [80, 296, 800, 40], f"《{spec['title']}》", 22, "$muted", False, ("center", "middle")),
            rect("bottomline", [0, 524, 960, 16], "$primary"),
        ]
        end_page = {"pageType": "final", "background": {"type": "solid", "color": "#FFFFFF"}, "elements": end_els}
        with open(os.path.join(out_dir, "pages", "p99_end.page"), "w", encoding="utf-8") as f:
            yaml.safe_dump(end_page, f, allow_unicode=True, sort_keys=False)
        page_files.append("pages/p99_end.page")

    slug = spec.get("slug", "plain_report_deck")
    pptd = {
        "version": "v2",
        "title": spec["title"],
        "size": [960, 540],
        "theme": {
            "colors": {"primary": style["primary"], "text": style["text"], "muted": style["muted"]},
            "textStyles": {
                "h1": {"fontSize": 28, "fontFamily": FONT, "bold": True, "color": "$primary"},
                "body": {"fontSize": 18, "fontFamily": FONT, "color": "$text", "lineHeight": 1.3},
            },
        },
        "pages": page_files,
    }
    pptd_path = os.path.join(out_dir, f"{slug}.pptd")
    with open(pptd_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(pptd, f, allow_unicode=True, sort_keys=False)
    print(json.dumps({"pptd": os.path.abspath(pptd_path), "pages": len(page_files)}, ensure_ascii=False))
    return pptd_path


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    build(spec, os.path.abspath(sys.argv[2]))
