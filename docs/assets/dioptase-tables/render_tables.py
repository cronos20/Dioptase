#!/usr/bin/env python3
"""Draw the Dioptase tables of README.md as SVG cards in the style of the dashboards.

The text tables in README.md are the source: edit a table there, then run
    python3 docs/assets/dioptase-tables/render_tables.py
from the repository root. It also draws the poster, see render_poster.py. A cell marked with a green dot becomes the highlighted cell.
"""
import re
from html import escape, unescape
from pathlib import Path

OUT = Path(__file__).resolve().parent
README = OUT.parents[2] / "README.md"
W, PAD, ROW, FS = 960, 24, 42, 14
SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'
DOT = "\U0001F7E2"
GREY, GREEN, BLUE = "#64748b", "#34d399", "#38bdf8"

# name, start of the header row, title, subtitle, bars ("col", "row" or None), columns with bars,
# rows that start a new ranking group, which match to use when a header occurs twice
TABLES = [
    ("32k", "| Setup | Experts in VRAM | Step", "32K context", "BetterBench median and decode step", "col", (1, 2, 3, 5, 6), ()),
    ("every-start", "| Setup † | Step ms, start 1", "Every start", "32K context, three fresh server starts per setup", "col", (1, 2, 3, 4, 5, 6), ()),
    ("tokens", "| Setup † | Tokens per step | ms", "Tokens per step and a 1,500-token answer", "32K context, average of 3 starts", "col", (1, 2, 3, 4), ()),
    ("prefill-8k", "| Setup, 8K prompt", "Prefill, 8K prompt", "32K context unless named", "col", (2, 3), ()),
    ("prefill-size", "| Prompt, tokens", "Prefill by prompt size", "The daily setup, 8,700 experts", "col", (2, 3), ()),
    ("prefill-long", "| Setup † | Prefill, short", "Prefill and first token at 64K and 128K", "Short prompt: about 66 tokens. Largest prompt: about 58,900 tokens at 64K, about 122,200 at 128K", "col", (1, 2, 3, 4, 5, 6), (3,)),
    ("expert-cap", "| Experts in VRAM | Starts", "Experts on the card", "MTP at 32K", "col", (2, 3, 5), ()),
    ("overflow", "| Run | Over the card", "What happens when they do not fit", "20 December, DFlash2, 32K", "row", (2, 3), ()),
    ("drafter", "| Setup † | Short prompt, tok", "What a drafter adds", "All experts on the card, 32K, 1 start each, writing in tok/s", "col", (1, 2, 3), ()),
    ("long-writing", "| Setup † | ~66 tokens", "Writing speed by prompt size", "tok/s, 64K and 128K ranked separately", "col", (1, 2, 3, 4, 5), (3,)),
    ("long-reading", "| Setup † | Card peak", "Card memory and recall", "Largest prompt: about 58,900 tokens at 64K, about 122,200 at 128K", "col", (1, 2), (3,)),
    ("memory", "| Setup † | Engine VRAM", "Memory", "64K and 128K ranked separately", "col", (1, 2, 3), (3,)),
    ("prompt-size", "| Prompt | ~66 tokens", "Step time against prompt size", "128K, MTP, all experts, 1 start", "row", (1, 2, 3, 4, 5), ()),
    ("context-speed", "| Context | Starts", "Speed at 32K, 256K and 512K", "BetterBench, daily setup, plain build", "col", (2, 3, 4, 5, 6), ()),
    ("context-prefill", "| Prefill, tok/s | 32K", "Prefill at 32K, 256K and 512K", "tok/s by prompt size, daily setup, plain build", "col", (1, 2, 3), ()),
    ("context-prompts", "| Prompt | First token, 32K", "First token and writing by prompt size", "Daily setup at 32K, 256K and 512K", "col", (1, 2, 3, 4, 5, 6), ()),
    ("context-memory", "| Context | Engine VRAM", "Memory at 32K, 256K and 512K", "After the longest prompts, on a PC with 63.7 GiB of RAM", "col", (1, 2, 3, 4, 5, 6), ()),
    ("vision-pictures", "| Picture test | Expected", "Picture tests", "Daily setup with vision, 128K, one start", "col", (4, 5), ()),
    ("vision-speed", "| Reading | Without vision", "Text speed with and without vision", "Daily setup, 128K, one start each", "row", (1, 2), ()),
    ("daily-512k", "| Reading | 128K, vision", "The daily server, 128K against 512K", "Both with vision, plain 8efa7e9 build, one start each", "row", (1, 2), ()),
    ("soak", "| Item | Result", "30 minutes at 128K", "MTP, all experts, 1 start, three repeating coding tasks", None, (), ()),
    ("daily-server", "| Reading | 32K", "The daily server, 32K against 128K", "Plain 8efa7e9 build, desktop apps open, one start each", "row", (1, 2), ()),
    ("checks", "| Setup † | Runs", "Output checks", "Fixed questions and tool calls", None, (), ()),
    ("chosen", "| Setup | Writing, tok/s", "How the daily setup was chosen", "20 December, 32K, 3 starts per row, plain build", "col", (1, 2, 3, 4, 5, 6), ()),
    ("no-gain", "| Change | Starts", "Tried without a gain", "Each change against its control run", "row", (2, 3), ()),
    ("settings", "| Setting | Daily setup", "Windows settings", "What the daily server runs, and what the fastest arm changes", None, (), ()),
    ("progress", "| Step | State", "Progress", "21 December 2026", None, (), ()),
]


def clean(s):
    return unescape(s).replace("\u00a0", " ").replace("**", "").replace("`", "").replace(DOT, "").strip()


def plain(s):
    return re.sub(r"(?<!\w)\*(?!\*)|\*(?!\w)", "", clean(s))


def value(s):
    s = clean(s).split("±")[0].replace(",", "").replace("~", "")
    v = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    return sum(v) / len(v) if v and not s.startswith("—") else None


def width(s, size, mono=False, bold=False):
    return len(s) * size * (0.61 if mono else 0.57 if bold else 0.535)


def wrap(s, size, room, **kw):
    lines = [""]
    for word in s.split(" "):
        trial = (lines[-1] + " " + word).strip()
        if lines[-1] and width(trial, size, **kw) > room:
            lines.append(word)
        else:
            lines[-1] = trial
    return lines


def text(x, y, s, size, fill, cls="f", weight=None, anchor=None, raw=False):
    a = f' font-weight="{weight}"' if weight else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" font-size="{size}"{a} fill="{fill}">{s if raw else escape(s)}</text>\n'


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" {extra}/>\n'


def arm(label):
    if re.search(r"No draft|Strata|template", label):
        return GREY, "url(#ref)"
    if "MTP" in label:
        return BLUE, "url(#mtp)"
    if re.search(r"DFlash2|[Dd]aily setup", label):
        return GREEN, "url(#df2)"
    return None, None


def draw(name, head, rows, title, sub, bars, barcols, breaks):
    n = len(head)
    prose = name in ("settings", "progress")
    lab = [plain(r[0]) for r in rows]
    inner = W - 2 * PAD
    if name == "settings":
        cw = [235, 205, 175, inner - 615]
    elif name == "progress":
        cw = [395, 90, inner - 485]
    else:
        first = min(330, max(170, max(width(x, FS, bold=True) for x in lab + [plain(head[0])]) + 44))
        need = [max([width(clean(r[c]), FS, True) for r in rows] + [width(w, 12, bold=True) for w in clean(head[c]).split()]) + 30 for c in range(1, n)]
        if first + sum(need) > inner:
            first = max(230, inner - sum(need))
        spare = max(0, inner - first - sum(need))
        cap = 250 if n <= 3 else 10 ** 6
        cw = [first] + [min(cap, x + spare / (n - 1)) for x in need]
        if sum(cw) < inner:
            cw[0] += inner - sum(cw)
        assert sum(cw) <= inner + 1, (name, cw)
    xs = [PAD + sum(cw[:c]) for c in range(n)]
    heads = [wrap(plain(h), 12, cw[c] - 24, bold=True) for c, h in enumerate(head)]
    hh = 14 + 15 * max(map(len, heads))
    lines, heights = [], []
    for i, r in enumerate(rows):
        kinds = [dict(mono=(name == "settings" and c < 3), bold=(c == 0)) for c in range(n)]
        cells = [wrap(plain(r[c]), FS - 1 if prose else FS, cw[c] - (44 if c == 0 and not prose else 24), **kinds[c]) if (prose or c == 0) else [clean(r[c])] for c in range(n)]
        lines.append(cells)
        heights.append(max(ROW, 18 + 19 * max(map(len, cells))) if prose else max(ROW, 14 + 19 * len(cells[0])))
    top = 74
    H = top + hh + sum(heights) + 14 * len(breaks) + 20
    has_best = any(DOT in c for r in rows for c in r)
    alt = f"{title}. {sub}. The same table follows as text."
    o = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">
<defs>
  <style>.f {{ font-family: {SANS}; }} .m {{ font-family: {MONO}; font-variant-ligatures: none; }}</style>
  <clipPath id="rc"><rect width="{W}" height="{H}" rx="14"/></clipPath>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#111622"/></linearGradient>
  <linearGradient id="line" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0b6634"/><stop offset=".55" stop-color="#22b060"/><stop offset="1" stop-color="#7cf5a8"/></linearGradient>
  <linearGradient id="best" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22b060"/><stop offset="1" stop-color="#7cf5a8"/></linearGradient>
  <linearGradient id="df2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#059669"/><stop offset="1" stop-color="#34d399"/></linearGradient>
  <linearGradient id="mtp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0284c7"/><stop offset="1" stop-color="#38bdf8"/></linearGradient>
  <linearGradient id="ref" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#475569"/><stop offset="1" stop-color="#64748b"/></linearGradient>
  <radialGradient id="gl" cx=".14" cy="0" r=".7"><stop offset="0" stop-color="#22b060" stop-opacity=".2"/><stop offset="1" stop-color="#22b060" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#rc)">
'''
    o += rect(0, 0, W, H, "url(#bg)") + rect(0, 0, W, H, "url(#gl)") + rect(0, 0, W, 3.5, "url(#line)") + "</g>\n"
    o += rect(.6, .6, W - 1.2, H - 1.2, "none", 13.5, 'stroke="#2a3241" stroke-width="1.2"')
    o += text(PAD, 36, title, 18, "#f0f6fc", weight=800) + text(PAD, 56, sub, 12.5, "#8b949e")
    lx = W - PAD
    legend = []
    if has_best:
        legend.append(("best", None))
    cols = [arm(x)[0] for x in lab] if not prose else []
    legend += [(t, c) for t, c in (("MTP", BLUE), ("DFlash2", GREEN), ("Reference", GREY)) if cols.count(c) and len(set(filter(None, cols))) > 1]
    for t, c in legend:
        w = width(t, 12, bold=True)
        if c:
            lx -= w
            o += text(lx, 35, t, 12, "#c9d1d9") + rect(lx - 16, 25.5, 11, 11, c, 3)
            lx -= 32
        else:
            lx -= w + 22
            o += rect(lx, 21, w + 22, 21, "#0d2f20", 10.5, 'stroke="#22b060"') + text(lx + (w + 22) / 2, 35.5, t, 12, "#7cf5a8", weight=700, anchor="middle")
            lx -= 18
    y = top
    o += rect(PAD - 10, y, W - 2 * PAD + 20, hh, "#141c24", 8)
    for c, hl in enumerate(heads):
        for k, s in enumerate(hl):
            yy = y + hh / 2 + 4.3 + (k - (len(hl) - 1) / 2) * 15
            left = c == 0 or prose
            o += text(xs[c] + 6 if left else xs[c] + cw[c] - 12, yy, s, 12, "#9fb3a8", weight=700, anchor=None if left else "end")
    y += hh
    mx = {}
    for c in barcols:
        vals = [value(r[c]) for r in rows]
        mx[c] = max(v for v in vals if v is not None)
    for i, r in enumerate(rows):
        h = heights[i]
        if i in breaks:
            o += f'<line x1="{PAD}" y1="{y + 7:.1f}" x2="{W - PAD}" y2="{y + 7:.1f}" stroke="#22b060" stroke-opacity=".55" stroke-dasharray="2 5" stroke-linecap="round" stroke-width="2"/>\n'
            y += 14
        elif i:
            o += f'<line x1="{PAD}" y1="{y:.1f}" x2="{W - PAD}" y2="{y:.1f}" stroke="#1f2633"/>\n'
        winner = r[0].startswith("**") and not prose and "Daily setup:**" not in r[0]
        if winner:
            o += rect(PAD - 10, y + 2, W - 2 * PAD + 20, h - 4, "#22b060", 8, 'fill-opacity=".07"')
        colour, fill = arm(lab[i]) if not prose else (None, None)
        x0 = xs[0] + 6
        if colour:
            o += rect(x0, y + h / 2 - 9, 4, 18, colour, 2)
            x0 += 14
        for k, s in enumerate(lines[i][0]):
            yy = y + h / 2 + 4.8 + (k - (len(lines[i][0]) - 1) / 2) * 19
            mono = name == "settings" and rows[i][0].startswith("`")
            o += text(x0, yy, s, FS - 1 if prose else FS, "#7cf5a8" if mono else "#f0f6fc" if winner or prose else "#c9d1d9", "m" if mono else "f", 700 if winner else 600 if prose else 500)
        rowmax = max([value(r[c]) for c in barcols]) if bars == "row" else None
        for c in range(1, n):
            cell = unescape(r[c]).replace("\u00a0", " ")
            if prose:
                if cell in ("✅", "⏳"):
                    s, bg, st, fg = ("done", "#0d2f20", "#22b060", "#7cf5a8") if cell == "✅" else ("next", "#2a190d", "#ea580c", "#fdba74")
                    o += rect(xs[c] + 6, y + h / 2 - 11, 56, 22, bg, 11, f'stroke="{st}"') + text(xs[c] + 34, y + h / 2 + 4.2, s, 12, fg, weight=700, anchor="middle")
                    continue
                for k, s in enumerate(lines[i][c]):
                    yy = y + h / 2 + 4.6 + (k - (len(lines[i][c]) - 1) / 2) * 19
                    mono = name == "settings" and c < 3
                    o += text(xs[c] + 6, yy, s, 12.5 if mono else 13, "#e6edf3" if mono else "#aeb8c2", "m" if mono else "f")
                continue
            right = xs[c] + cw[c] - 12
            v = value(cell) if c in barcols else None
            whole = cell.startswith(DOT) and (cell.count(DOT) == 1) and "/" not in cell.split("**")[-1]
            ty = y + h / 2 + (1.5 if v is not None else 4.8)
            if whole:
                tw = width(clean(cell), FS, True)
                left = xs[c] + 4 if bars == "col" else min(xs[c] + 4 if v is not None else right - tw - 10, right - tw - 10)
                o += rect(left, y + 5, right + 8 - left, h - 10, "#0d2f20", 7, 'stroke="#22b060"')
                o += text(right, ty, clean(cell), FS, "#7cf5a8", "m", 700, "end")
            elif DOT in cell:
                s = re.sub(DOT + r" ?\*\*(.+?)\*\*", lambda m: f'<tspan fill="#7cf5a8" font-weight="700">{m[1]}</tspan>', escape(cell))
                o += text(right, ty, s, FS, "#c9d1d9", "m", anchor="end", raw=True)
            else:
                o += text(right, ty, clean(cell), FS, "#586270" if cell == "—" else "#dbe3ea", "m", 500, "end")
            if v is not None:
                full = cw[c] - 24
                share = v / (rowmax if bars == "row" else mx[c])
                o += rect(xs[c] + 12, y + h - 12.5, full, 3.5, "#1f2937", 1.75)
                o += rect(xs[c] + 12, y + h - 12.5, full * share, 3.5, "url(#best)" if whole else fill or "url(#ref)", 1.75)
        y += h
    (OUT / f"{name}.svg").write_text(o + "</svg>\n", encoding="utf-8")
    return alt


def main():
    src = README.read_text(encoding="utf-8").split("\n## Carnelian")[0].split("\n")
    for name, start, title, sub, bars, cols, breaks in TABLES:
        at = [i for i, l in enumerate(src) if l.startswith(start)]
        if len(at) != 1:
            raise SystemExit(f"{name}: expected one table starting with {start!r}, found {len(at)}")
        body = []
        for l in src[at[0]:]:
            if not l.startswith("|"):
                break
            body.append([c.strip() for c in l.strip().strip("|").split("|")])
        draw(name, body[0], body[2:], title, sub, bars, cols, breaks)
        print(f"{name}.svg")
    import render_poster
    render_poster.main(src)


if __name__ == "__main__":
    main()
