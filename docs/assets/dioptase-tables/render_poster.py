#!/usr/bin/env python3
"""Draw all-benchmarks.svg, the poster with every setup and context size, from the text tables of README.md.

Run by render_tables.py. The poster shows the middle of a range; the text tables keep the ranges.
"""
import math
from html import escape

import render_tables as t

W, PAD, INK, SOFT, DIM = 960, 24, "#f0f6fc", "#9fb3a8", "#8b949e"
LINE_GREEN, LINE_BLUE, LINE_GREY = "#10b981", "#0ea5e9", "#94a3b8"
# column in the text table, heading on the poster, width, decimals, lower is better, bar
COLS = [(3, "Writing tok/s", 72, 0, False, True), (None, "Against Strata", 60, 1, False, False),
        (4, "Step ms", 64, 2, True, True), (5, "8K prefill tok/s", 74, 0, False, True),
        (6, "Prefill, longest", 74, 0, False, True), (7, "First token s", 66, 1, True, True),
        (8, "Writing after it", 76, 0, False, True), (9, "Engine VRAM MiB", 84, 0, True, True),
        (10, "Free RAM GiB", 70, 1, False, True)]
HALF = {"32K, sweep": (3, 4, 5), "32K, too big": (4,)}   # drawn side by side with these columns only
PANELS = {
    "32K": ("32K context", "longest prompt about 30K tokens"),
    "64K": ("64K context", "longest prompt about 59K tokens"),
    "128K": ("128K context", "longest prompt about 122K tokens"),
    "256K": ("256K context", "longest prompt about 245K tokens"),
    "512K": ("512K context", "longest prompt about 492K tokens"),
    "32K, sweep": ("Settings sweep", "32K, 20 December"),
    "32K, too big": ("When the experts do not fit", "32K, 20 December, DFlash2"),
}


def table(src, start):
    at = [i for i, l in enumerate(src) if l.startswith(start)]
    if len(at) != 1:
        raise SystemExit(f"poster: expected one table starting with {start!r}, found {len(at)}")
    out = []
    for l in src[at[0]:]:
        if not l.startswith("|"):
            break
        out.append([c.strip() for c in l.strip().strip("|").split("|")])
    return out[2:]


def bounds(cell):
    """Low, middle and high of a cell, or None when it was not measured."""
    v = t.value(cell)
    if v is None:
        return None
    lo, *rest = [float(x) for x in t.clean(cell).replace(",", "").replace("~", "").split("–")]
    return lo, v, rest[0] if rest else lo


def fmt(v, d):
    return f"{v + 1e-9:,.{d}f}"


def tile(x, y, w, big, unit, label, note):
    o = t.rect(x, y, w, 92, "#111a20", 10, 'stroke="#1f2e2a"')
    o += t.text(x + 14, y + 24, label, 12, SOFT, weight=600)
    o += (f'<text x="{x + 14:.1f}" y="{y + 56:.1f}" class="f" font-size="29" font-weight="800" fill="{INK}">{escape(big)}'
          f'<tspan font-size="14" font-weight="600" fill="{SOFT}" dx="6">{escape(unit)}</tspan></text>\n')
    return o + t.text(x + 14, y + 78, note, 11.5, "#7cf5a8", weight=600)


def chart(x, y, w, h, title, sub, top, step, series, dots=(), below=()):
    """Lines over prompt length. series: name, colour, points (tokens, low, middle, high), dashed."""
    o = t.rect(x, y, w, h, "#111a20", 10, 'stroke="#1f2e2a"')
    o += t.text(x + 14, y + 25, title, 14, INK, weight=700) + t.text(x + 14, y + 42, sub, 11.5, DIM)
    lx = x + 14
    for name, colour, _, dashed in series:
        o += f'<line x1="{lx:.1f}" y1="{y + 59}" x2="{lx + 18:.1f}" y2="{y + 59}" stroke="{colour}" stroke-width="2.5" stroke-linecap="round"{" stroke-dasharray=\"5 4\"" if dashed else ""}/>\n'
        o += t.text(lx + 24, y + 63, name, 11.5, "#c9d1d9")
        lx += 24 + t.width(name, 11.5) + 20
    x0, x1, y0, y1 = x + 50, x + w - 28, y + h - 30, y + 82
    px = lambda n: x0 + (x1 - x0) * (math.log2(n) - 11) / 8
    py = lambda v: y0 - (y0 - y1) * v / top
    for v in range(0, top + 1, step):
        o += f'<line x1="{x0}" y1="{py(v):.1f}" x2="{x1}" y2="{py(v):.1f}" stroke="{"#33414b" if v == 0 else "#1f2a33"}"/>\n'
        o += t.text(x0 - 8, py(v) + 4, f"{v:,}", 10.5, DIM, "m", anchor="end")
    for k in range(9):
        o += t.text(px(2 ** (11 + k)), y0 + 17, f"{2 ** (k + 1)}K", 10.5, DIM, "m", anchor="middle")
    for name, colour, pts, dashed in series:
        band = [(px(n), py(hi)) for n, lo, v, hi in pts] + [(px(n), py(lo)) for n, lo, v, hi in reversed(pts)]
        o += f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in band)}" fill="{colour}" fill-opacity=".16"/>\n'
        o += f'<polyline points="{" ".join(f"{px(n):.1f},{py(v):.1f}" for n, _, v, _ in pts)}" fill="none" stroke="{colour}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"{" stroke-dasharray=\"5 4\"" if dashed else ""}/>\n'
        for n, _, v, _ in pts:
            o += f'<circle cx="{px(n):.1f}" cy="{py(v):.1f}" r="4" fill="{colour}" stroke="#111a20" stroke-width="2"/>\n'
        peak = max(pts, key=lambda p: p[2])
        for n, _, v, _ in {peak, pts[-1]}:
            o += t.text(px(n), py(v) + (20 if name in below else -10), fmt(v, 0), 12, INK, "m", 700, "middle")
    for n, v, name in dots:
        o += f'<circle cx="{px(n):.1f}" cy="{py(v):.1f}" r="4.5" fill="{LINE_GREY}" stroke="#111a20" stroke-width="2"/>\n'
        o += t.text(px(n) + 11, py(v) + 4, f"{name} {fmt(v, 0)}", 11.5, "#c9d1d9")
    return o


def main(src):
    rows = table(src, "| Context | Setup | Run")
    strata = next(t.value(r[3]) for r in rows if r[1].startswith("Strata"))
    find = lambda ctx, name: next(r for r in rows if r[0] == ctx and t.plain(r[1]).startswith(name))
    daily, far = find("32K", "Daily setup"), find("512K", "Daily setup")
    server, first = find("128K", "Daily server"), find("32K", "Strata")

    sizes = {"~2K": 2048, "~4K": 4096, "~8K": 8192, "~16K": 16384, "~30K": 30000, "~122K": 122200, "~245K": 245000, "~492K": 492000}
    pre = [(sizes[r[0]], *bounds(r[2] if r[0] != "~492K" else r[3])) for r in table(src, "| Prefill, tok/s | 32K") if r[0] in sizes]
    wri = [(sizes[r[0]], *bounds(r[5] if r[0] != "~492K" else r[6])) for r in table(src, "| Prompt | First token, 32K") if r[0] in sizes]
    long = next(r for r in table(src, "| Setup † | ~66 tokens") if t.plain(r[0]) == "128K, MTP, all experts")
    mtp = [(n, *bounds(c)) for n, c in zip((3900, 31500, 58900, 122200), long[2:])]
    none = next(r for r in table(src, "| Setup † | Short prompt, tok") if r[0].startswith("No draft"))
    plain = [(n, *bounds(c)) for n, c in zip((3900, 28600), none[2:4])]

    order = list(dict.fromkeys(r[0] for r in rows))
    assert order == list(PANELS), order
    RH, HH, GAP = 35, 42, 12
    y = 74
    tiles_y, y = y, y + 92 + GAP
    charts_y, CH = y, 268
    y += CH + GAP
    body_y = y
    height = lambda p: HH + RH * sum(r[0] == p for r in rows) + 8
    H = body_y + sum(height(p) + GAP for p in order if p not in HALF) + max(map(height, HALF)) + PAD

    title, sub = "All benchmarks on one card", "Qwen4-35B-A3B SC117 UD-IQ4_XS · RX 7900 XTX 24 GB on Windows 11 · 20 and 21 December 2026"
    alt = (f"Poster with every benchmark: writing speed, step time, prefill, first token, video memory and free RAM for {len(rows)} runs "
           "from 32K to 512K context. The same numbers follow as text.")
    o = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">
<defs>
  <style>.f {{ font-family: {t.SANS}; }} .m {{ font-family: {t.MONO}; font-variant-ligatures: none; }}</style>
  <clipPath id="rc"><rect width="{W}" height="{H}" rx="14"/></clipPath>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#111622"/></linearGradient>
  <linearGradient id="line" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0b6634"/><stop offset=".55" stop-color="#22b060"/><stop offset="1" stop-color="#7cf5a8"/></linearGradient>
  <radialGradient id="gl" cx=".14" cy="0" r=".6"><stop offset="0" stop-color="#22b060" stop-opacity=".2"/><stop offset="1" stop-color="#22b060" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#rc)">
'''
    o += t.rect(0, 0, W, H, "url(#bg)") + t.rect(0, 0, W, 900, "url(#gl)") + t.rect(0, 0, W, 3.5, "url(#line)") + "</g>\n"
    o += t.rect(.6, .6, W - 1.2, H - 1.2, "none", 13.5, 'stroke="#2a3241" stroke-width="1.2"')
    o += t.text(PAD, 38, title, 22, INK, weight=800) + t.text(PAD, 58, sub, 12.5, DIM)

    tw = (W - 2 * PAD - 3 * GAP) / 4
    ratio = lambda a, b: a / b
    tiles = [
        (fmt(t.value(daily[3]), 0), "tok/s", "Writing, daily setup", f"{ratio(t.value(daily[3]), strata):.1f}× Strata 0.1.85, same PC"),
        (fmt(t.value(server[5]), 0), "tok/s", "Prefill, 8K prompt", f"{ratio(t.value(server[5]), t.value(first[5])):.0f}× Strata 0.1.85, same PC"),
        ("512K", "context", "Longest context, 24 GB card", f"~492K tokens read in {far[7]} s"),
        ("30 of 30", "", "Hidden facts found, 32K to 512K", "three of them in ~492K tokens"),
    ]
    for i, (big, unit, label, note) in enumerate(tiles):
        o += tile(PAD + i * (tw + GAP), tiles_y, tw, big, unit, label, note)
    cw = (W - 2 * PAD - GAP) / 2
    o += chart(PAD, charts_y, cw, CH, "Prefill by prompt length", "tok/s, higher is better · each step to the right doubles the prompt", 8000, 2000,
               [("Daily setup", LINE_GREEN, pre, False)],
               [(8192, t.value(find("32K", "Windows branch")[5]), "Branch template"), (8192, t.value(first[5]), "Strata 0.1.85")])
    o += chart(PAD + cw + GAP, charts_y, cw, CH, "Writing by prompt length", "tok/s, higher is better · band: the spread between 2 starts", 330, 100,
               [("Daily setup", LINE_GREEN, wri, False), ("MTP, all experts", LINE_BLUE, mtp, False), ("No draft model", LINE_GREY, plain, True)], below=("Daily setup", "No draft model"))

    peak = {c[0]: max(t.value(r[c[0]]) or 0 for r in rows) for c in COLS if c[0]}

    def panel(p, x0, y, w, cols):
        mine = [r for r in rows if r[0] == p]
        first_w = w - 24 - sum(c[2] for c in cols)
        o = t.rect(x0, y, w, HH + RH * len(mine) + 8, "#10171d", 10, 'stroke="#1f2e2a"')
        name, note = PANELS[p]
        o += t.text(x0 + 14, y + 20, name, 14.5, "#7cf5a8", weight=800) + t.text(x0 + 14, y + 35, note, 10.5, DIM)
        x, best = x0 + 12 + first_w, {}
        for col, label, cwid, dec, low, bar in COLS:
            if col:
                vals = [fmt(t.value(r[col]), dec) for r in mine if t.value(r[col]) is not None]
                assert not vals or (col, label, cwid, dec, low, bar) in cols, ("column left out", p, label)
                best[col] = (min if low else max)(vals, key=lambda s: float(s.replace(",", ""))) if len(vals) > 1 else None
                for r in mine:   # the green dots in the text table have to agree
                    v = t.value(r[col])
                    assert (t.DOT in r[col]) == (v is not None and fmt(v, dec) == best[col]), ("best mark", p, r[1], label, best[col])
        for col, label, cwid, dec, low, bar in cols:
            words = t.wrap(label, 10.5, cwid - 12, bold=True)
            for k, s in enumerate(words):
                o += t.text(x + cwid - 8, y + 27.5 + (k - (len(words) - 1) / 2) * 13, s, 10.5, SOFT, weight=600, anchor="end")
            x += cwid
        y += HH
        for r in mine:
            o += f'<line x1="{x0 + 12:.1f}" y1="{y}" x2="{x0 + w - 12:.1f}" y2="{y}" stroke="#1f2a33"/>\n'
            label, strong = t.plain(r[1]), r[1].startswith("**")
            colour = t.GREEN if label.startswith("Daily server") else t.arm(label)[0] or t.GREY
            o += t.rect(x0 + 14, y + 8, 4, RH - 16, colour, 2)
            o += t.text(x0 + 26, y + 16, label, 12.5, INK, weight=700 if strong else 500) + t.text(x0 + 26, y + 29, t.plain(r[2]), 10, DIM)
            assert t.width(label, 12.5, bold=strong) < first_w - 12, label
            x = x0 + 12 + first_w
            for col, _, cwid, dec, low, bar in cols:
                v = t.value(r[col]) if col else (t.value(r[3]) or 0) / strata or None
                right = x + cwid - 8
                if v is None:
                    o += t.text(right, y + 20, "—", 12.5, "#465260", "m", anchor="end")
                elif not col:
                    o += t.text(right, y + 20, f"{v:.1f}×", 12.5, "#aeb8c2", "m", 500, "end")
                else:
                    win = fmt(v, dec) == best[col]
                    if win:
                        o += t.rect(x + 4, y + 3.5, cwid - 6, RH - 7, "#0d2f20", 6, 'stroke="#22b060"')
                    o += t.text(right, y + 18.5, fmt(v, dec), 13, "#7cf5a8" if win else "#dbe3ea", "m", 700 if win else 500, "end")
                    full = cwid - 18
                    o += t.rect(x + 10, y + 24, full, 3, "#1f2937", 1.5) + t.rect(x + 10, y + 24, full * v / peak[col], 3, colour, 1.5)
                x += cwid
            y += RH
        return o

    y = body_y
    for p in order:
        if p not in HALF:
            o += panel(p, PAD, y, W - 2 * PAD, COLS)
            y += height(p) + GAP
    left, right = HALF
    o += panel(left, PAD, y, cw, [c for c in COLS if c[0] in HALF[left]])
    rx = PAD + cw + GAP
    o += panel(right, rx, y, cw, [c for c in COLS if c[0] in HALF[right]])
    ky, kh = y + height(right) + GAP, height(left) - height(right) - GAP
    o += t.rect(rx, ky, cw, kh, "#10171d", 10, 'stroke="#1f2e2a"')
    o += t.text(rx + 14, ky + 20, "How to read this card", 13, "#7cf5a8", weight=800)
    o += t.rect(rx + 14, ky + 29, 34, 17, "#0d2f20", 5, 'stroke="#22b060"') + t.text(rx + 31, ky + 41.5, "best", 10.5, "#7cf5a8", weight=700, anchor="middle")
    o += t.text(rx + 56, ky + 42, "of its block. Lower is better for step, first token and VRAM.", 11, "#aeb8c2")
    o += t.text(rx + 14, ky + 60, "A number is the middle of its starts, the text version has the ranges.", 11, "#aeb8c2")
    o += t.text(rx + 14, ky + 77, "Bars start at zero, one scale per column for the whole card.", 11, "#aeb8c2")
    lx = rx + 14
    for name, c in (("DFlash2 drafter", t.GREEN), ("MTP drafter", t.BLUE), ("Reference", t.GREY)):
        o += t.rect(lx, ky + 86, 10, 10, c, 3) + t.text(lx + 16, ky + 95, name, 11, "#c9d1d9")
        lx += 16 + t.width(name, 11) + 14
    o += t.text(lx, ky + 95, "— not measured", 11, DIM)
    assert kh >= 104, kh
    (t.OUT / "all-benchmarks.svg").write_text(o + "</svg>\n", encoding="utf-8")
    print("all-benchmarks.svg")
    return alt
