"""Generate the SVG artwork used by the profile README (banner, cards, divider).

Usage (no dependencies, Python 3.8+):
    python tools/build_assets.py            # writes into ./assets
    python tools/build_assets.py some/dir   # writes somewhere else

Output layout:
    banner/{light,dark}.svg
    cards/{nn,ml,ai,ag,rag,vggt}-{light,dark}.svg
    divider.svg

After pushing changed images, GitHub may keep showing the old ones for up to ~5 minutes
(raw.githubusercontent.com caches them; a ?v= query does not help because the /raw/ redirect drops it).
Wait a few minutes, then hard-refresh (Ctrl+F5).
"""
import sys, os
import xml.dom.minidom as md
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets")
for sub in ("banner", "cards"):
    os.makedirs(os.path.join(out, sub), exist_ok=True)
FONT = "font-family=\"'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif\""
ORANGE, PEACH, WHITE = "#F8B64C", "#FDDFCB", "#FFFFFF"
EYE_INK = "#1a1a1a"

THEMES = {
 "light": dict(ink="#1a1a1a", bg="#E6E2E1", card="#F4F1EF", title="#1a1a1a", sub="#3a3a3a", sub2="#555555", edge=0.45),
 "dark":  dict(ink="#D0D7DE", bg="#161b22", card="#1c222b", title="#F0F6FC", sub="#AEB8C4", sub2="#9DA7B3", edge=0.35),
}

# ---------- pixel cats ----------
EX, PX = 66, 5
TEMPLATE = [
".KK........KK.", ".KBK......KBK.", ".KBBKKKKKKBBK.", "KBBBBBBBBBBBBK",
"KBBBBBBBBBBBBK", "KBBBBBBBBBBBBK", "KBBBBBBBBBBBBK", "KBBBMMBBMMBBBK",
"KBBBBMMMMBBBBK", ".KBBBBBBBBBBK.", ".KBBBBBBBBBBK.", ".KBBBBBBBBBBK.",
]
STRIPES = [(3,4),(3,6),(3,7),(3,9),(4,6),(4,7),(6,1),(6,12),(7,1),(7,12)]
DORANGE = "#E8902A"
CATS = [
 dict(base=ORANGE, dark=DORANGE, muz="#FFFFFF", nose="#F08A8A", eye=EYE_INK, d=STRIPES, tail="right"),
 dict(base="#FFFFFF", dark="#E4E0E0", muz="#FFFFFF", nose="#F4A0A8", eye=EYE_INK, d=[(1,2),(1,11)], tail="left"),
 dict(base="#F3E3C8", dark="#7A5A48", muz="#7A5A48", nose="#4a3328", eye="#2F7FD1",
      d=[(1,2),(2,2),(2,3),(1,11),(2,10),(2,11)] + [(r,c) for r in (4,5,6) for c in (5,6,7,8)] + [(3,6),(3,7)], tail="right"),
 dict(base="#55555F", dark="#3a3a44", muz="#55555F", nose="#F08A8A", eye="#F5D142", d=[], sleep=True),
 dict(base="#FFFFFF", dark="#3a3a44", muz="#FFFFFF", nose="#F08A8A", eye=EYE_INK,
      d=[(1,11),(2,10),(2,11)] + [(r,c) for r in (3,4,5) for c in (9,10,11,12)] + [(3,8)],
      o=[(1,2),(2,2),(2,3)] + [(r,c) for r in (3,4) for c in (1,2,3,4)] + [(5,1),(5,2)] + [(9,10),(10,10),(10,11),(11,2),(11,3)], tail="left"),
 dict(base="#3a3a44", dark="#3a3a44", muz="#FFFFFF", nose="#F08A8A", eye="#5BC27A", d=[], tail="right",
      w=[(3,6),(3,7),(4,6),(4,7),(5,6),(5,7),(6,6),(6,7)] + [(r,c) for r in (9,10,11) for c in (5,6,7,8)]),
 dict(base="#A9B3BF", dark="#838E9B", muz="#FFFFFF", nose="#F08A8A", eye=EYE_INK, d=STRIPES, tail="left"),
]
for _i, _sp in enumerate(CATS):
    if _i not in (0, 4): _sp.pop("tail", None)   # only two cats keep a tail
CATS[1]["twitch"] = "right"; CATS[5]["twitch"] = "left"; CATS[6]["peek"] = True; CATS[1]["shades"] = True; CATS[0]["mustache"] = True; CATS[3]["sprout"] = True; CATS[4]["look"] = True
XS = [60, 176, 296, 414, 536, 656, 782]
EYES = [(5,3),(5,10)]

def anim_translate(values, keytimes, dur, begin):
    v = ";".join(f"{x} {y}" for x, y in values)
    k = ";".join(f"{t:g}" for t in keytimes)
    return (f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" '
            f'values="{v}" keyTimes="{k}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>')

def cat_svg(spec, x0, idx, T):
    ink = "#1a1a1a"   # cats keep the original dark outline in both themes
    grid = [list(r) for r in TEMPLATE]
    for r, c in spec.get("d", []):
        if grid[r][c] == "B": grid[r][c] = "D"
    for r, c in spec.get("o", []):
        if grid[r][c] == "B": grid[r][c] = "O"
    for r, c in spec.get("w", []):
        if grid[r][c] in "BDM": grid[r][c] = "M"
    pal = {"K": ink, "B": spec["base"], "D": spec["dark"], "M": spec["muz"], "O": ORANGE}
    tail, ear, rest = [], [], []
    t = spec.get("tail")
    if t:
        tx = 14 if t == "right" else -2
        piv_x = (tx + 1.5) * PX
        piv_y = 11 * PX
        sign = 1 if t == "right" else -1
        tail.append(
            f'<g><rect x="{tx*PX}" y="{5*PX}" width="{3*PX}" height="{7*PX}" fill="{ink}"/>'
            f'<rect x="{(tx+1)*PX}" y="{6*PX}" width="{PX}" height="{6*PX}" fill="{spec["base"]}"/>'
            f'<animateTransform attributeName="transform" type="rotate" values="0 {piv_x} {piv_y};{14*sign} {piv_x} {piv_y};0 {piv_x} {piv_y};{-5*sign} {piv_x} {piv_y};0 {piv_x} {piv_y}" '
            f'keyTimes="0;0.25;0.5;0.75;1" dur="2.6s" begin="{idx*0.4:.1f}s" repeatCount="indefinite"/></g>')
    twitch = spec.get("twitch")
    for r, row in enumerate(grid):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch == ".":
                c += 1; continue
            e = c
            while e + 1 < len(row) and row[e+1] == ch: e += 1
            rect = f'<rect x="{c*PX}" y="{r*PX}" width="{(e-c+1)*PX}" height="{PX}" fill="{pal[ch]}"/>'
            if twitch and r <= 1 and ((twitch == "right" and c >= 9) or (twitch == "left" and c <= 4)):
                ear.append(rect)
            else:
                rest.append(rect)
            c = e + 1
    rest.append(f'<rect x="{6*PX}" y="{7*PX}" width="{2*PX}" height="{PX}" fill="{spec["nose"]}"/>')
    if spec.get("mustache"):   # handlebar moustache: two strokes flanking the nose, splaying down like the character for eight
        for (mx, my, mw) in [(4, 7, 2), (8, 7, 2), (3, 8, 3), (8, 8, 3)]:
            rest.append(f'<rect x="{mx*PX}" y="{my*PX}" width="{mw*PX}" height="{PX}" fill="#1a1a1a"/>')
    eye_rects = []
    if spec.get("shades"):   # pixel sunglasses instead of eyes
        SH = "#1a1a1a"; GL = "#7d8590"
        for (cx, cy, w, h, col) in [(2,5,4,2,SH),(8,5,4,2,SH),(3,7,2,1,SH),(9,7,2,1,SH),(6,5,2,1,SH),
                                    (3,5,1,1,GL),(9,5,1,1,GL),(4,6,1,1,"#4a515b"),(10,6,1,1,"#4a515b")]:
            eye_rects.append(f'<rect x="{cx*PX}" y="{cy*PX}" width="{w*PX}" height="{h*PX}" fill="{col}"/>')
    for j, (r, c) in enumerate([] if spec.get("shades") else EYES):
        y = r*PX; h = 2*PX
        if spec.get("sleep"):
            rest.append(f'<rect x="{c*PX}" y="{y+PX+PX//2}" width="{PX}" height="{PX//2}" fill="{EYE_INK}"/>')
            continue
        begin = f"{(idx*0.7 + j*0.02) % 4:.2f}s"
        eye_rects.append(
            f'<rect x="{c*PX}" y="{y}" width="{PX}" height="{h}" fill="{spec["eye"]}">'
            f'<animate attributeName="height" values="{h};{h};{PX//2};{h}" keyTimes="0;0.93;0.96;1" dur="4s" begin="{begin}" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{y};{y};{y+h-PX//2};{y}" keyTimes="0;0.93;0.96;1" dur="4s" begin="{begin}" repeatCount="indefinite"/>'
            f'</rect>')
    if spec.get("look"):   # eyes follow the signal pulses: down-left -> down -> down-right -> back
        rest.append("<g>" + "".join(eye_rects) + anim_translate(
            [(0,0),(-PX,PX),(0,PX),(PX,PX),(0,0)], [0,0.20,0.30,0.40,0.60], 7, 0.5) + "</g>")
    else:
        rest.extend(eye_rects)
    if spec.get("sprout"):   # tiny sprout: two 2-pixel leaves, stem rooted into the head
        LG, ST = "#6FCB7D", "#3A8F4E"
        leaf_tips = "".join(f'<rect x="{c*PX}" y="{-PX}" width="{PX}" height="{PX}" fill="{LG}"/>' for c in (4, 8))
        rest.append("<g>" + leaf_tips + anim_translate([(0,0),(0,PX),(0,0)], [0,0.55,0.62], 5, 0.8) + "</g>")
        for (sr, sc, col) in [(0,5,LG),(0,7,LG),(0,6,ST),(1,6,ST),(2,6,"#8B5A2B")]:   # brown root
            rest.append(f'<rect x="{sc*PX}" y="{sr*PX}" width="{PX}" height="{PX}" fill="{col}"/>')
    out_parts = list(tail)
    if ear:   # ear folds down one pixel a few times, then rests
        dy = PX if twitch else 0
        out_parts.append("<g>" + "".join(ear) + anim_translate(
            [(0,0),(0,dy),(0,0),(0,dy),(0,0)], [0,0.86,0.89,0.92,0.95], 7, 1.5 + idx*0.9) + "</g>")
    out_parts += rest
    inner = "".join(out_parts)
    if spec.get("peek"):   # duck behind the banner, in steps, then pop back up
        ys = [0,10,20,30,40,50,62,50,40,30,20,10,0]
        kts = [0,0.50,0.52,0.54,0.56,0.58,0.60,0.78,0.80,0.82,0.84,0.86,0.88]
        inner = "<g>" + inner + anim_translate([(0,y) for y in ys], kts, 8, 3.0) + "</g>"
    ch_h = len(TEMPLATE)*PX
    g = f'<g transform="translate({x0},{EX+2-ch_h})" shape-rendering="crispEdges">{inner}</g>'
    if spec.get("sleep"):
        zs = ""
        for k, (dx, delay) in enumerate(((0, 0.0), (10, 1.2))):
            zs += (f'<text x="{x0+14*PX+8+dx}" y="{EX+2-ch_h+16}" {FONT} font-size="{14-k*2}" font-weight="800" fill="{T["ink"]}" opacity="0">z'
                   f'<animate attributeName="opacity" values="0;1;0" dur="3s" begin="{delay}s" repeatCount="indefinite"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0 0;6 -9" dur="3s" begin="{delay}s" repeatCount="indefinite"/></text>')
        g += zs
    return g

# ---------- pixel title (arcade-style 5x7 font) ----------
GLYPHS = {
 "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
 "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
 "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
 "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
 "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
 "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
 "n": [".....", ".....", "#.##.", "##..#", "#...#", "#...#", "#...#"],
}

def pixel_text(word, x0, y0, px, color, shadow, cursor=True):
    """Blocky pixel lettering with a drop shadow and a blinking block cursor."""
    def layer(dx, dy, col):
        rects = []
        for i, ch in enumerate(word):
            gx = x0 + i * 6 * px + dx
            for r, row in enumerate(GLYPHS[ch]):
                c = 0
                while c < 5:
                    if row[c] == "#":
                        e = c
                        while e + 1 < 5 and row[e + 1] == "#": e += 1
                        rects.append(f'<rect x="{gx + c*px}" y="{y0 + r*px + dy}" width="{(e-c+1)*px}" height="{px}"/>')
                        c = e + 1
                    else:
                        c += 1
        return f'<g fill="{col}">{"".join(rects)}</g>'
    cx = x0 + len(word) * 6 * px
    cursor_el = (f'<rect x="{cx}" y="{y0 + 6*px}" width="{4*px}" height="{px}" fill="{shadow}">'
              f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    return f'<g shape-rendering="crispEdges">{layer(px // 2, px // 2, shadow)}{layer(0, 0, color)}{cursor_el if cursor else ""}</g>'

# ---------- terminal-style typing line ----------
MONO = "font-family=\"ui-monospace, 'SF Mono', Consolas, 'Courier New', monospace\""

def terminal_line(text, x0, y, color, cw=11, size=18, dur=10.0, start=0.6, step=0.07, clear=0.88):
    """Types `text` one character at a time, holds with a blinking cursor, clears, and loops.
    Every character is placed on a fixed grid, so the timing does not depend on the viewer's font."""
    n = len(text)
    chars = []
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        t_in = (start + i * step) / dur
        fill = ORANGE if i == 0 else color          # the prompt symbol is orange
        esc = {"<": "&lt;", ">": "&gt;", "&": "&amp;"}.get(ch, ch)
        chars.append(f'<text x="{x0 + i*cw}" y="{y}" {MONO} font-size="{size}" font-weight="700" fill="{fill}" opacity="0">{esc}'
                     f'<animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;{t_in:.4f};{clear}" dur="{dur}s" repeatCount="indefinite"/></text>')
    # cursor block: follows the typing, then blinks while the line is complete
    xs = [x0] + [x0 + k * cw for k in range(1, n + 1)] + [x0]
    kts = [0] + [(start + k * step) / dur for k in range(1, n + 1)] + [clear]
    pos = (f'<animate attributeName="x" calcMode="discrete" values="{";".join(str(v) for v in xs)}" '
           f'keyTimes="{";".join(f"{k:.4f}" for k in kts)}" dur="{dur}s" repeatCount="indefinite"/>')
    t_done = (start + n * step) / dur
    blink_t = [0, t_done]; blink_v = [1, 1]
    t = t_done; on = 1
    while t + 0.05 < clear:
        t += 0.05; on = 1 - on
        blink_t.append(t); blink_v.append(on)
    blink_t.append(clear); blink_v.append(1)
    blink = (f'<animate attributeName="opacity" calcMode="discrete" values="{";".join(str(v) for v in blink_v)}" '
             f'keyTimes="{";".join(f"{k:.4f}" for k in blink_t)}" dur="{dur}s" repeatCount="indefinite"/>')
    cursor = (f'<rect x="{x0}" y="{y - size + 3}" width="{cw - 3}" height="{size + 2}" fill="{ORANGE}">{pos}{blink}</rect>')
    return f'<g shape-rendering="crispEdges">{"".join(chars)}{cursor}</g>'

def banner(T):
    ink, bg = T["ink"], T["bg"]
    W, H = 900, 240
    layers = [(560, 4), (650, 5), (740, 5), (830, 3)]
    sp = 38
    nodes = []
    for x, n in layers:
        top = H/2 + 6 - (n-1)*sp/2
        nodes.append([(x, top + i*sp) for i in range(n)])
    edges = [f'<line x1="{p[0]}" y1="{p[1]:.0f}" x2="{q[0]}" y2="{q[1]:.0f}"/>'
             for a, b in zip(nodes, nodes[1:]) for p in a for q in b]
    fills = [ORANGE, WHITE, PEACH]
    circles = []
    k = 0
    for li, layer in enumerate(nodes):
        for (x, y) in layer:
            begin = f"{(li*0.5 + (k % 3)*0.3):.1f}s"
            circles.append(
                f'<circle cx="{x}" cy="{y:.0f}" r="9" fill="{fills[k % 3]}" stroke="{ink}" stroke-width="3.5">'
                f'<animate attributeName="r" values="9;11;9" dur="3s" begin="{begin}" repeatCount="indefinite"/></circle>')
            k += 1
    # signal pulses travelling through the network
    routes = [(0,1,2,0),(2,3,1,2),(1,0,4,1),(3,4,3,0),(0,2,0,1),(2,1,2,2)]
    pulses = []
    for i, rt in enumerate(routes):
        pts = [nodes[l][rt[l]] for l in range(4)]
        d = "M" + " L".join(f"{x},{y:.0f}" for x, y in pts)
        pulses.append(
            f'<circle r="4.5" opacity="0" fill="{ORANGE}" stroke="{ink}" stroke-width="2"><animateMotion dur="2.4s" begin="{i*0.9:.1f}s" repeatCount="indefinite" path="{d}" keyTimes="0;1" calcMode="linear"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="2.4s" begin="{i*0.9:.1f}s" repeatCount="indefinite"/></circle>')
    cats = "\n".join(cat_svg(sp_, XS[i], i, T) for i, sp_ in enumerate(CATS))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+EX}" viewBox="0 0 {W} {H+EX}" role="img" aria-label="Cameron - Neural Networks, Machine Learning, AI">
{cats}
<g transform="translate(0,{EX})">
<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="18" fill="{bg}" stroke="{ink}" stroke-width="4"/>
<g stroke="{ink}" stroke-width="2.2" opacity="{T['edge']}" stroke-linecap="round">{''.join(edges)}</g>
{''.join(circles)}
{''.join(pulses)}
{pixel_text("Cameron", 56, 62, 8, T['title'], ORANGE, cursor=False)}
{terminal_line("$ Neural Networks / Machine Learning / AI", 58, 168, T['sub'])}
</g>
</svg>'''

CARDS = [("nn", "Neural Networks", "Deep learning models", ORANGE),
         ("ml", "Machine Learning", "Learning from data", PEACH),
         ("ai", "Artificial Intelligence", "Intelligent systems", WHITE),
         ("ag", "AI Agent", "Autonomous, tool-using systems", "#9BD3F5"),
         ("rag", "RAG", "Retrieval-augmented generation", "#B7E4C0"),
         ("vggt", "VGGT", "3D geometry from images", "#F3E3C8")]
CARDS = [(k, t, d, ORANGE) for k, t, d, _ in CARDS]   # minimal: one accent colour for every dot

CARD_STYLES = {
 "white": dict(fill="#F4F1EF", stroke="#1a1a1a", title="#1a1a1a", desc="#555555", dot_stroke="#1a1a1a"),
}
def card_style(T, which):
    if which == "white":
        return CARD_STYLES["white"]
    if T is THEMES["dark"]:
        return dict(fill="#1c222b", stroke="#D0D7DE", title="#F0F6FC", desc="#9DA7B3", dot_stroke="#D0D7DE")
    return dict(fill="#1a1a1a", stroke="#1a1a1a", title="#FFFFFF", desc="#CFCFCF", dot_stroke="#F4F1EF")

def card(T, title, desc, c, which):
    st = card_style(T, which)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="280" height="120" viewBox="0 0 280 120" role="img" aria-label="{title}">
<rect x="2" y="2" width="276" height="116" rx="16" fill="{st['fill']}" stroke="{st['stroke']}" stroke-width="3.5"/>
<circle cx="32" cy="38" r="9" fill="{c}" stroke="{st['dot_stroke']}" stroke-width="3.5"/>
<text x="52" y="44" {FONT} font-size="18" font-weight="800" fill="{st['title']}">{title}</text>
<text x="24" y="84" {FONT} font-size="15" font-weight="600" fill="{st['desc']}">{desc}</text>
</svg>'''

def write(rel, text):
    with open(os.path.join(out, rel), "w", encoding="utf-8", newline=chr(10)) as fh:
        fh.write(text)

DIVIDER = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="10" viewBox="0 0 900 10" role="presentation">
<line x1="10" y1="5" x2="890" y2="5" stroke="#F8B64C" stroke-width="5" stroke-linecap="round" stroke-dasharray="0.1 14"/>
</svg>"""

for name, T in THEMES.items():
    write(f"banner/{name}.svg", banner(T))
    for i, (key, title, desc, c) in enumerate(CARDS):
        style = "white" if (i // 3 + i % 3) % 2 == 0 else "black"   # checkerboard: white/black alternate
        write(f"cards/{key}-{name}.svg", card(T, title, desc, c, style))
write("divider.svg", DIVIDER)

for root, _, files in os.walk(out):
    for f in files:
        if f.endswith(".svg"):
            md.parse(os.path.join(root, f))   # fail loudly on malformed SVG
print("wrote", sum(len(fs) for _, _, fs in os.walk(out)), "files to", os.path.abspath(out))
