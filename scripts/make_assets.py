"""
make_assets.py -- draws the static SVGs of the profile README.

    python scripts/make_assets.py

Writes assets/header.svg (animated), assets/signal-chain.svg (animated),
assets/now-building.svg (animated) and assets/card-*.svg (project cards with
embedded thumbnails from assets/src/). Needs Pillow for the thumbnails.
The live datasheet is drawn separately by scripts/datasheet.py.
"""
import base64
import io
import math
import os
import textwrap

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "assets")

# ---------------------------------------------------------------- palette
BG0, BG1, PANEL, EDGE = "#0b0f17", "#111826", "#0d1117", "#2a3441"
TEXT, DIM, FAINT = "#e6edf3", "#8b949e", "#4b5563"
COPPER, COPPER_HI = "#e3a04f", "#f5c27a"
CYAN, GREEN, TRACE = "#38d0ff", "#3ddc84", "#1d3b4f"
SANS = "'Segoe UI','Inter','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'DejaVu Sans Mono',monospace"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(name, svg):
    with open(os.path.join(A, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name, f"{len(svg) / 1024:.0f} kB")


def thumb_b64(path, w, h, crop=None):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    # cover-fit
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x0, y0 = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x0, y0, x0 + w, y0 + h))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=78, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def keyed(times, values):
    """SMIL keyTimes/values with duplicate times removed."""
    kt, kv = [], []
    for t, v in zip(times, values):
        t = round(min(max(t, 0), 1), 5)
        if kt and t <= kt[-1]:
            kv[-1] = v
            continue
        kt.append(t)
        kv.append(v)
    if kt[0] != 0:
        kt.insert(0, 0); kv.insert(0, kv[0])
    if kt[-1] != 1:
        kt.append(1); kv.append(kv[-1])
    return ";".join(str(t) for t in kt), ";".join(str(v) for v in kv)


# ================================================================ HEADER
def header():
    """Name, handle, one line, and my nickname sent as a serial bitstream."""
    W, H = 1200, 360
    word = "SIAM"
    # 8N1 frames: idle high, start 0, 8 data bits LSB first, stop 1
    bits = [1, 1]
    for ch in word:
        v = ord(ch)
        bits += [0] + [(v >> k) & 1 for k in range(8)] + [1]
    bits += [1, 1]
    x0, x1, yh, yl = 60, 1140, 262, 300
    bw = (x1 - x0) / len(bits)
    d = f"M{x0} {yh if bits[0] else yl}"
    for k, b in enumerate(bits):
        y = yh if b else yl
        d += f" V{y} H{x0 + (k + 1) * bw:.1f}"
    L = sum(abs((yh if a else yl) - (yh if b else yl)) for a, b in zip(bits, bits[1:])) + (x1 - x0) + 40

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Juhaer Mahtab, siamEEE. The waveform spells SIAM as a serial bitstream.">']
    o.append(f'''<defs>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  <radialGradient id="g1" cx="0.85" cy="0.2" r="0.6"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.13"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx="0.1" cy="1" r="0.55"><stop offset="0" stop-color="{COPPER}" stop-opacity="0.10"/><stop offset="1" stop-color="{COPPER}" stop-opacity="0"/></radialGradient>
  <linearGradient id="wire" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{COPPER}"/><stop offset="0.5" stop-color="{CYAN}"/><stop offset="1" stop-color="#9a8cff"/></linearGradient>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cfe9ff"/></linearGradient>
  <filter id="glow" x="-5%" y="-60%" width="110%" height="220%"><feGaussianBlur stdDeviation="4" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="#07090e"/>
<rect width="{W}" height="{H}" fill="url(#g1)"/>
<rect width="{W}" height="{H}" fill="url(#g2)"/>''')

    o.append(f'<text x="58" y="130" fill="url(#name)" font-family="{SANS}" font-size="84" font-weight="800" letter-spacing="-1.5">Juhaer Mahtab</text>')
    o.append(f'<text x="64" y="176" fill="{DIM}" font-family="{SANS}" font-size="24">I design hardware, <tspan fill="{TEXT}">from the equation to the silicon.</tspan></text>')
    o.append(f'<text x="{x1 - 16}" y="70" fill="{COPPER}" font-family="{MONO}" font-size="18" text-anchor="end">@siamEEE</text>'
             f'<rect x="{x1 - 10}" y="54" width="9" height="20" fill="{GREEN}"><animate attributeName="opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>')

    # byte labels over the data bits
    for i, ch in enumerate(word):
        k0 = 2 + i * 10 + 1
        xc = x0 + (k0 + 4) * bw
        o.append(f'<text x="{xc:.1f}" y="{yh - 16}" fill="{TEXT}" fill-opacity="0.85" font-family="{MONO}" font-size="16" font-weight="700" text-anchor="middle">{ch}</text>')
        o.append(f'<text x="{xc:.1f}" y="{yl + 26}" fill="{FAINT}" font-family="{MONO}" font-size="12" text-anchor="middle">0x{ord(ch):02X}</text>')
        o.append(f'<path d="M{x0 + k0 * bw + 3:.1f} {yh - 10} H{x0 + (k0 + 8) * bw - 3:.1f}" stroke="{EDGE}" stroke-width="1"/>')
    # the waveform: dim trace, then a bright pulse that travels it, then the full draw-in
    o.append(f'<path d="{d}" fill="none" stroke="url(#wire)" stroke-width="2" stroke-opacity="0.35" stroke-linejoin="round"/>')
    o.append(f'<path d="{d}" fill="none" stroke="url(#wire)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" '
             f'stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" filter="url(#glow)">'
             f'<animate attributeName="stroke-dashoffset" values="{L:.0f};0;0;{-L:.0f}" keyTimes="0;0.45;0.8;1" dur="7s" repeatCount="indefinite"/></path>')
    o.append(f'<text x="{x0}" y="{H - 22}" fill="{FAINT}" font-family="{MONO}" font-size="12">8N1 · LSB first</text>')
    o.append(f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="none" stroke="{EDGE}" stroke-width="1.5"/>')
    o.append('</g></svg>')
    write("header.svg", "\n".join(o))


# ================================================================ SIGNAL CHAIN
def signal_chain():
    W, H = 1200, 250
    stages = [
        ("01", "MODEL", ["MATLAB · Simulink", "Python · NumPy", "golden vectors"]),
        ("02", "RTL", ["Verilog", "ModelSim · Icarus", "cocotb testbenches"]),
        ("03", "FPGA", ["Vivado · Gowin EDA", "Vitis HLS", "Catapult HLS"]),
        ("04", "SILICON", ["OpenLane · SKY130", "Innovus · Virtuoso", "KLayout"]),
        ("05", "RF · CIRCUIT", ["CST Studio", "LTspice", "KiCad"]),
        ("06", "ML · EDGE", ["ResNet · YOLO", "INT8 quantization", "ESP32-S3 · TinyML"]),
    ]
    bw, gap, y0, bh = 166, 23, 50, 168
    x0 = (W - (6 * bw + 5 * gap)) / 2
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Toolchain from model to RTL, FPGA, silicon, RF and edge devices">',
         f'<rect width="{W}" height="{H}" rx="18" fill="{PANEL}" stroke="{EDGE}" stroke-width="1.5"/>',
         f'<text x="28" y="30" fill="{DIM}" font-family="{MONO}" font-size="13">// signal chain: one idea, carried from equation to hardware</text>']
    ybus = y0 + bh / 2
    path = f"M{x0 - 14} {ybus} H{x0 + 6 * bw + 5 * gap + 14}"
    o.append(f'<path d="{path}" stroke="{TRACE}" stroke-width="4"/>')
    o.append(f'<path d="{path}" stroke="{CYAN}" stroke-width="4" stroke-linecap="round" stroke-dasharray="40 1400">'
             f'<animate attributeName="stroke-dashoffset" from="1440" to="0" dur="4s" repeatCount="indefinite"/></path>')
    for i, (num, name, tools) in enumerate(stages):
        x = x0 + i * (bw + gap)
        # pins
        for k in range(5):
            px = x + 18 + k * (bw - 36) / 4
            o.append(f'<rect x="{px - 4}" y="{y0 - 8}" width="8" height="9" fill="{COPPER}" opacity="0.8"/>'
                     f'<rect x="{px - 4}" y="{y0 + bh - 1}" width="8" height="9" fill="{COPPER}" opacity="0.8"/>')
        o.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="10" fill="#151c27" stroke="{EDGE}" stroke-width="1.5"/>')
        o.append(f'<circle cx="{x + 14}" cy="{y0 + 14}" r="3.5" fill="{FAINT}"/>')
        o.append(f'<text x="{x + bw - 14}" y="{y0 + 22}" fill="{FAINT}" font-family="{MONO}" font-size="12" text-anchor="end">{num}</text>')
        o.append(f'<text x="{x + bw / 2}" y="{y0 + 54}" fill="{COPPER_HI}" font-family="{MONO}" font-size="17" font-weight="700" text-anchor="middle">{esc(name)}</text>')
        for j, t in enumerate(tools):
            o.append(f'<text x="{x + bw / 2}" y="{y0 + 92 + j * 24}" fill="{TEXT if j == 0 else DIM}" font-family="{SANS}" font-size="14" text-anchor="middle">{esc(t)}</text>')
        # LED that lights as the pulse passes
        o.append(f'<circle cx="{x + bw / 2}" cy="{y0 + bh - 18}" r="4" fill="{GREEN}" opacity="0.2">'
                 f'<animate attributeName="opacity" values="0.2;1;0.2" keyTimes="0;0.5;1" dur="4s" begin="{0.55 + i * 0.58:.2f}s" repeatCount="indefinite"/></circle>')
    o.append("</svg>")
    write("signal-chain.svg", "\n".join(o))


# ================================================================ PROJECT CARDS
def card(fname, ref, title, status, desc, tags, img=None, crop=None, art=None):
    W, H = 800, 450
    tw, th, tx, ty = 300, 240, 470, 96
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}: {esc(desc)}">',
         f'<defs><clipPath id="t"><rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="10"/></clipPath></defs>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>']
    for hx, hy in [(22, 22), (W - 22, 22), (22, H - 22), (W - 22, H - 22)]:
        o.append(f'<circle cx="{hx}" cy="{hy}" r="7" fill="{BG0}" stroke="{COPPER}" stroke-width="2.5" opacity="0.8"/>')
    o.append(f'<text x="48" y="58" fill="{COPPER}" font-family="{MONO}" font-size="16" font-weight="700">{ref}</text>')
    # status pill
    sw = 40 + len(status) * 8.7
    o.append(f'<rect x="{W - 48 - sw}" y="38" width="{sw}" height="28" rx="14" fill="#10261b" stroke="#1f5135"/>'
             f'<circle cx="{W - 48 - sw + 15}" cy="52" r="5" fill="{GREEN}"><animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/></circle>'
             f'<text x="{W - 48 - sw + 27}" y="57" fill="{GREEN}" font-family="{MONO}" font-size="14">{esc(status)}</text>')
    # title (one or two lines)
    lines = textwrap.wrap(title, 21)
    for i, ln in enumerate(lines[:2]):
        o.append(f'<text x="46" y="{112 + i * 36}" fill="{TEXT}" font-family="{SANS}" font-size="29" font-weight="700">{esc(ln)}</text>')
    yd = 112 + len(lines[:2]) * 36 + 10
    for i, ln in enumerate(textwrap.wrap(desc, 37, break_on_hyphens=False)[:7]):
        o.append(f'<text x="48" y="{yd + i * 26}" fill="{DIM}" font-family="{SANS}" font-size="19">{esc(ln)}</text>')
    # thumbnail or drawn art
    o.append(f'<rect x="{tx - 1}" y="{ty - 1}" width="{tw + 2}" height="{th + 2}" rx="11" fill="#0a0e14" stroke="{EDGE}"/>')
    if img:
        o.append(f'<image x="{tx}" y="{ty}" width="{tw}" height="{th}" clip-path="url(#t)" preserveAspectRatio="xMidYMid slice" '
                 f'href="data:image/jpeg;base64,{thumb_b64(img, tw * 2, th * 2, crop)}"/>')
    elif art:
        o.append(art(tx, ty, tw, th))
    # tags
    x = 48
    for t in tags:
        w = 20 + len(t) * 8.6
        o.append(f'<rect x="{x}" y="{H - 66}" width="{w}" height="30" rx="7" fill="#161f2c" stroke="{EDGE}"/>'
                 f'<text x="{x + w / 2}" y="{H - 45.5}" fill="{CYAN}" font-family="{MONO}" font-size="14" text-anchor="middle">{esc(t)}</text>')
        x += w + 10
    o.append(f'<path d="M{W - 210} {H - 30} H{W - 120} L{W - 100} {H - 50} H{W - 48}" fill="none" stroke="{TRACE}" stroke-width="3"/>')
    o.append("</svg>")
    write(fname, "\n".join(o))


def radio_art(x, y, w, h):
    """Equaliser bars + a waveform for the culture-radio card."""
    o = [f'<g clip-path="url(#t)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0e1420"/>']
    n = 18
    for k in range(n):
        bx = x + 18 + k * (w - 36) / n
        hmin, hmax = 14 + (k * 37) % 40, 60 + (k * 53) % 110
        dur = 0.9 + (k % 5) * 0.23
        o.append(f'<rect x="{bx:.1f}" y="{y + h - 30 - hmax}" width="{(w - 36) / n - 5:.1f}" height="{hmax}" rx="3" fill="{COPPER}" opacity="0.85">'
                 f'<animate attributeName="height" values="{hmax};{hmin};{hmax}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{y + h - 30 - hmax};{y + h - 30 - hmin};{y + h - 30 - hmax}" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>')
    pts = " ".join(f"{x + 10 + i * 3:.1f},{y + 40 + 14 * math.sin(i / 5) * math.sin(i / 23):.1f}" for i in range(int((w - 20) / 3)))
    o.append(f'<polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2"/>')
    o.append(f'<text x="{x + w - 14}" y="{y + h - 10}" fill="{DIM}" font-family="{MONO}" font-size="12" text-anchor="end">film → artist → track</text></g>')
    return "".join(o)


def ecg_art(x, y, w, h):
    """Scrolling ECG trace on a grid, with RR intervals marked."""
    o = [f'<g clip-path="url(#t)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0e1420"/>']
    for gx in range(0, w, 20):
        o.append(f'<line x1="{x + gx}" y1="{y}" x2="{x + gx}" y2="{y + h}" stroke="#1a2534" stroke-width="1"/>')
    for gy in range(0, h, 20):
        o.append(f'<line x1="{x}" y1="{y + gy}" x2="{x + w}" y2="{y + gy}" stroke="#1a2534" stroke-width="1"/>')
    base, P = y + h * 0.58, 110
    beat = [(0, 0), (18, 0), (26, -6), (34, 0), (44, 0), (48, 8), (53, -78), (58, 22), (63, 0), (80, 0), (92, -14), (104, 0), (110, 0)]
    pts = []
    for k in range(-1, int(w / P) + 3):
        pts += [(x + k * P + px, base + py) for px, py in beat]
    poly = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    o.append(f'<g><polyline points="{poly}" fill="none" stroke="{GREEN}" stroke-width="2.4" stroke-linejoin="round"/>'
             f'<animateTransform attributeName="transform" type="translate" values="0 0;-{P} 0" dur="1.1s" repeatCount="indefinite"/></g>')
    o.append(f'<text x="{x + 14}" y="{y + 24}" fill="{DIM}" font-family="{MONO}" font-size="12">MIT-BIH · lead MLII</text>')
    o.append(f'<text x="{x + w - 14}" y="{y + h - 12}" fill="{COPPER_HI}" font-family="{MONO}" font-size="12" text-anchor="end">MS-ResNet + RR fusion</text></g>')
    return "".join(o)


def pv_art(x, y, w, h):
    """PV module under thermography: one cell runs hot and gets boxed."""
    o = [f'<g clip-path="url(#t)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0b1018"/>']
    cols, rows, m = 6, 4, 16
    cw, ch = (w - 2 * m) / cols, (h - 2 * m - 20) / rows
    temp = [[0.20, 0.25, 0.22, 0.30, 0.24, 0.21], [0.26, 0.31, 0.28, 0.35, 0.27, 0.23],
            [0.22, 0.28, 0.33, 0.95, 0.38, 0.25], [0.19, 0.23, 0.27, 0.36, 0.26, 0.20]]
    def heat(t):
        stops = [(0, (20, 30, 90)), (0.35, (40, 110, 170)), (0.6, (230, 160, 60)), (1, (255, 240, 200))]
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t <= t1:
                f = (t - t0) / (t1 - t0)
                return "#%02x%02x%02x" % tuple(round(a + (b - a) * f) for a, b in zip(c0, c1))
        return "#fff0c8"
    for r in range(rows):
        for c in range(cols):
            cx0, cy0 = x + m + c * cw, y + m + r * ch
            o.append(f'<rect x="{cx0 + 2:.1f}" y="{cy0 + 2:.1f}" width="{cw - 4:.1f}" height="{ch - 4:.1f}" rx="3" fill="{heat(temp[r][c])}"/>')
            o.append(f'<line x1="{cx0 + cw / 3:.1f}" y1="{cy0 + 4:.1f}" x2="{cx0 + cw / 3:.1f}" y2="{cy0 + ch - 4:.1f}" stroke="#000" stroke-opacity="0.18"/>'
                     f'<line x1="{cx0 + 2 * cw / 3:.1f}" y1="{cy0 + 4:.1f}" x2="{cx0 + 2 * cw / 3:.1f}" y2="{cy0 + ch - 4:.1f}" stroke="#000" stroke-opacity="0.18"/>')
    hx, hy = x + m + 3 * cw, y + m + 2 * ch
    o.append(f'<rect x="{hx - 2:.1f}" y="{hy - 2:.1f}" width="{cw + 4:.1f}" height="{ch + 4:.1f}" fill="none" stroke="{GREEN}" stroke-width="2.5">'
             f'<animate attributeName="opacity" values="1;0.25;1" dur="1.4s" repeatCount="indefinite"/></rect>')
    o.append(f'<text x="{hx:.1f}" y="{hy - 7:.1f}" fill="{GREEN}" font-family="{MONO}" font-size="11">hotspot 0.93</text>')
    o.append(f'<text x="{x + w - 14}" y="{y + h - 10}" fill="{DIM}" font-family="{MONO}" font-size="12" text-anchor="end">EL + IR thermography</text></g>')
    return "".join(o)


# ================================================================ HONORS
def honors():
    W, H = 1200, 330
    items = [
        ("TOP 20", "Siemens EDA HLS Hackathon", "Catapult HLS · 2026"),
        ("ACCEPTED", "ICREST 2027 paper", "FPGA beam control · first author"),
        ("PRESENTED", "IEEE COMPAS 2026 paper", "ECG arrhythmia detection"),
        ("SELECTED", "RISC-V International", "ChampionCHIP eXperience · 2026"),
        ("TOP 1,000", "Ericsson Edge Academia 3.0", "2026"),
        ("SELECTED", "Microchip PolarFire FPGA Contest", "2026 · Track 2, PolarFire SoC"),
    ]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Honors: '
         + "; ".join(f"{a} {b}, {c}" for a, b, c in items) + '">',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>',
         f'<text x="30" y="38" fill="{DIM}" font-family="{MONO}" font-size="13">// honors and selections</text>']
    tw, th, gx, gy, x0, y0 = 368, 120, 18, 18, 30, 56
    for i, (big, line1, line2) in enumerate(items):
        x, y = x0 + (i % 3) * (tw + gx), y0 + (i // 3) * (th + gy)
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="#0a0f15" stroke="{EDGE}"/>')
        o.append(f'<rect x="{x}" y="{y + 18}" width="4" height="{th - 36}" rx="2" fill="{COPPER}"/>')
        o.append(f'<circle cx="{x + tw - 20}" cy="{y + 20}" r="5" fill="{GREEN}">'
                 f'<animate attributeName="opacity" values="1;0.3;1" dur="2.2s" begin="{0.35 * i:.2f}s" repeatCount="indefinite"/></circle>')
        o.append(f'<text x="{x + 22}" y="{y + 46}" fill="{GREEN}" font-family="{MONO}" font-size="26" font-weight="700">{esc(big)}</text>')
        o.append(f'<text x="{x + 22}" y="{y + 76}" fill="{TEXT}" font-family="{SANS}" font-size="17" font-weight="600">{esc(line1)}</text>')
        o.append(f'<text x="{x + 22}" y="{y + 100}" fill="{DIM}" font-family="{SANS}" font-size="15">{esc(line2)}</text>')
    o.append("</svg>")
    write("honors.svg", "\n".join(o))


# ================================================================ NOW BUILDING (capstone, private)
def now_building():
    W, H = 1200, 300
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Now building: neural-network accelerator on the AMD Kria KR260, private repository in progress">',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{PANEL}" stroke="{EDGE}" stroke-width="2" stroke-dasharray="10 6"/>']
    o.append(f'<text x="44" y="56" fill="{COPPER}" font-family="{MONO}" font-size="16" font-weight="700">U0 · CAPSTONE · NOW BUILDING</text>')
    pill = "private · opens with results"
    pw = 44 + len(pill) * 8.7
    o.append(f'<rect x="{W - 40 - pw}" y="34" width="{pw}" height="30" rx="15" fill="#2a2110" stroke="#5c4519"/>'
             f'<circle cx="{W - 40 - pw + 17}" cy="49" r="5" fill="{COPPER_HI}"><animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/></circle>'
             f'<text x="{W - 40 - pw + 30}" y="54" fill="{COPPER_HI}" font-family="{MONO}" font-size="14">{pill}</text>')
    o.append(f'<text x="42" y="104" fill="{TEXT}" font-family="{SANS}" font-size="34" font-weight="700">Neural-Network Accelerator on AMD Kria KR260</text>')
    desc = [
        "INT8 accelerator for real-time engineering-signal inference: fixed-point",
        "datapaths, PS-PL partitioning, AXI/DMA data movement, HLS first and then",
        "hand-written RTL under the same contract, deployed end to end on the board.",
        "Undergraduate capstone. The repository opens with verified results.",
    ]
    for i, ln in enumerate(desc):
        o.append(f'<text x="44" y="{144 + i * 27}" fill="{DIM}" font-family="{SANS}" font-size="18">{esc(ln)}</text>')
    x = 44
    for t in ["Kria KR260", "Vitis HLS", "Verilog RTL", "AXI / DMA", "INT8"]:
        w = 20 + len(t) * 8.6
        o.append(f'<rect x="{x}" y="{H - 62}" width="{w}" height="30" rx="7" fill="#161f2c" stroke="{EDGE}"/>'
                 f'<text x="{x + w / 2}" y="{H - 41.5}" fill="{CYAN}" font-family="{MONO}" font-size="14" text-anchor="middle">{t}</text>')
        x += w + 10
    # systolic PE grid with data pulses
    gx, gy, n, s = 940, 116, 5, 30
    for i in range(n):
        o.append(f'<line x1="{gx - 24}" y1="{gy + i * s + 13}" x2="{gx + n * s - 8}" y2="{gy + i * s + 13}" stroke="{TRACE}" stroke-width="2"/>')
        o.append(f'<line x1="{gx + i * s + 13}" y1="{gy - 24}" x2="{gx + i * s + 13}" y2="{gy + n * s - 8}" stroke="{TRACE}" stroke-width="2"/>')
    for r in range(n):
        for c in range(n):
            d = (r + c) * 0.18
            o.append(f'<rect x="{gx + c * s}" y="{gy + r * s}" width="26" height="26" rx="4" fill="#15202e" stroke="{EDGE}">'
                     f'<animate attributeName="fill" values="#15202e;#1f6f8b;#15202e" keyTimes="0;0.15;0.4" dur="2.6s" begin="{d:.2f}s" repeatCount="indefinite"/></rect>')
    o.append(f'<text x="{gx + n * s / 2 - 8}" y="{gy + n * s + 24}" fill="{DIM}" font-family="{MONO}" font-size="12" text-anchor="middle">INT8 MAC array</text>')
    o.append(f'<text x="{gx - 34}" y="{gy + 18}" fill="{GREEN}" font-family="{MONO}" font-size="12" text-anchor="end">act →</text>')
    o.append(f'<text x="{gx + 13}" y="{gy - 32}" fill="{GREEN}" font-family="{MONO}" font-size="12" text-anchor="middle">w ↓</text>')
    o.append("</svg>")
    write("now-building.svg", "\n".join(o))


if __name__ == "__main__":
    header()
    signal_chain()
    honors()
    now_building()
    src = os.path.join(A, "src")
    card("card-mmwave.svg", "U1 · ICREST 2027", "mmWave Phased-Array FPGA Beam Control", "paper accepted",
         "3- to 6-bit phase control on a 4×4 array at 26.5 GHz: one more bit makes the beam worse for "
         "18–23% of commands. Column-aware error model and a bit-exact Verilog controller, 2904/2904 "
         "vectors on a Tang Nano 9K.",
         ["MATLAB", "Verilog", "GW1NR-9", "CI"], img=os.path.join(src, "mmwave_beam.jpg"), crop=(0, 0, 470, 348))
    card("card-alu.svg", "U2 · SKY130 TAPEOUT", "32-bit ALU on SKY130", "tapeout submitted",
         "Simplified variant of my RV32I low-power ALU study (baseline, clock-gated, operand-isolated). "
         "Eight operations hardened with LibreLane/OpenROAD in one Tiny Tapeout tile; cocotb and "
         "gate-level simulation pass.",
         ["Verilog", "SKY130", "OpenROAD", "cocotb"], img=os.path.join(src, "alu_full.jpg"))
    card("card-ecg.svg", "U3 · IEEE COMPAS 2026", "ECG Arrhythmia Detection", "paper presented",
         "Multi-scale ResNet fused with RR-interval features for beat classification on the MIT-BIH "
         "Arrhythmia Database. Presented at IEEE COMPAS 2026.",
         ["Python", "Deep learning", "MIT-BIH"], art=ecg_art)
    card("card-pv.svg", "U4 · RESEARCH", "Deep Learning for PV Lifecycle Inspection", "manuscript in prep",
         "Dual-modality defect inspection of photovoltaic modules from electroluminescence and infrared "
         "thermography: classification, YOLO localization, Sobel preprocessing and cross-domain adaptation.",
         ["Python", "YOLO", "EL + IR"], art=pv_art)
    card("card-edge.svg", "U5 · EMBEDDED", "ESP32 Edge Vision Inventory", "live demo Dec 2026",
         "One ESP32-S3 camera, two inference paths: on-device INT8 TinyML scene classification and "
         "laptop-GPU YOLO11n detection across 61 component classes, with a browser dashboard over USB.",
         ["ESP-IDF", "TinyML", "YOLO11n", "C/C++"], img=os.path.join(src, "edge_full.jpg"))
    card("card-crosssignal.svg", "U6 · HACKATHON", "CrossSignal · Culture Radio", "live app",
         "Music discovery from the films, games and books you already like. Qloo Insights finds related "
         "artists, the Apple catalog supplies real tracks, and an optional Gemini agent acts as radio host.",
         ["Python", "Streamlit", "Gemini", "Qloo API"], art=radio_art)
