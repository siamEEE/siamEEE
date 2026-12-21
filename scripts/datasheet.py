"""
datasheet.py -- draws the "datasheet" card with live GitHub numbers.

    python scripts/datasheet.py [output.svg]       (default: assets/datasheet.svg)

Reads public data only: public repositories, stars on non-fork repositories,
followers and contributions in the last year. Set GITHUB_TOKEN to raise the
API rate limit and to read the contribution count through GraphQL; without it
that reading shows "n/a". Runs daily from .github/workflows/profile.yml.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

USER = "siamEEE"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "datasheet.svg")

PANEL, EDGE, BG0 = "#0d1117", "#2a3441", "#0b0f17"
TEXT, DIM, FAINT = "#e6edf3", "#8b949e", "#4b5563"
COPPER, COPPER_HI, CYAN, GREEN = "#e3a04f", "#f5c27a", "#38d0ff", "#3ddc84"
SANS = "'Segoe UI','Inter','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'DejaVu Sans Mono',monospace"


def api(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "siamEEE-profile")
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def readings():
    out = {"repos": "n/a", "stars": "n/a", "followers": "n/a", "contrib": "n/a"}
    try:
        u = api(f"https://api.github.com/users/{USER}")
        out["repos"], out["followers"] = u["public_repos"], u["followers"]
        repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
        out["stars"] = sum(r["stargazers_count"] for r in repos if not r["fork"])
    except Exception as e:                       # keep drawing even if the API is down
        print("REST:", e)
    if os.environ.get("GITHUB_TOKEN"):
        try:
            q = {"query": "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions}}}}",
                 "variables": {"l": USER}}
            d = api("https://api.github.com/graphql", q)
            out["contrib"] = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        except Exception as e:
            print("GraphQL:", e)
    return out


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def draw(r):
    W, H = 1200, 500
    today = dt.date.today().isoformat()
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Datasheet: {r["repos"]} public repositories, {r["stars"]} stars, {r["followers"]} followers">',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>',
         f'<rect x="1" y="1" width="{W - 2}" height="58" rx="20" fill="#121a25"/><rect x="1" y="40" width="{W - 2}" height="20" fill="#121a25"/>',
         f'<line x1="1" y1="60" x2="{W - 1}" y2="60" stroke="{EDGE}" stroke-width="1.5"/>',
         f'<text x="32" y="38" fill="{COPPER_HI}" font-family="{MONO}" font-size="18" font-weight="700">JUHAER MAHTAB</text>',
         f'<text x="196" y="38" fill="{DIM}" font-family="{MONO}" font-size="15">B.Sc. EEE · CGPA 3.93/4.00 · Dhaka, BD</text>',
         f'<text x="{W / 2 + 170}" y="38" fill="{TEXT}" font-family="{SANS}" font-size="20" font-weight="700" letter-spacing="6">DATASHEET</text>',
         f'<circle cx="{W - 186}" cy="32" r="5" fill="{GREEN}"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>',
         f'<text x="{W - 32}" y="38" fill="{DIM}" font-family="{MONO}" font-size="14" text-anchor="end">LIVE · {today}</text>']

    # ---- QFN package with skill pins
    cx, cy, b = 270, 275, 190
    x0, y0 = cx - b / 2, cy - b / 2
    pins = {
        "L": ["Verilog", "C / C++", "Python", "Tcl"],
        "R": ["Vivado", "Vitis HLS", "Catapult", "Gowin EDA"],
        "T": ["OpenLane", "Innovus", "Virtuoso", "KLayout"],
        "B": ["ModelSim", "MATLAB", "CST", "KiCad"],
    }
    step = b / 5
    for k in range(4):
        p = y0 + step * (k + 1)
        o.append(f'<rect x="{x0 - 20}" y="{p - 5}" width="20" height="10" fill="{COPPER}"/>')
        o.append(f'<text x="{x0 - 28}" y="{p + 5}" fill="{TEXT}" font-family="{MONO}" font-size="14" text-anchor="end">{esc(pins["L"][k])}</text>')
        o.append(f'<rect x="{x0 + b}" y="{p - 5}" width="20" height="10" fill="{COPPER}"/>')
        o.append(f'<text x="{x0 + b + 28}" y="{p + 5}" fill="{TEXT}" font-family="{MONO}" font-size="14">{esc(pins["R"][k])}</text>')
        q = x0 + step * (k + 1)
        o.append(f'<rect x="{q - 5}" y="{y0 - 20}" width="10" height="20" fill="{COPPER}"/>')
        o.append(f'<text transform="translate({q + 5} {y0 - 28}) rotate(-50)" fill="{TEXT}" font-family="{MONO}" font-size="14">{esc(pins["T"][k])}</text>')
        o.append(f'<rect x="{q - 5}" y="{y0 + b}" width="10" height="20" fill="{COPPER}"/>')
        o.append(f'<text transform="translate({q - 5} {y0 + b + 30}) rotate(-50)" fill="{TEXT}" font-family="{MONO}" font-size="14" text-anchor="end">{esc(pins["B"][k])}</text>')
    o.append(f'<rect x="{x0}" y="{y0}" width="{b}" height="{b}" rx="10" fill="#1a212c" stroke="#3a4656" stroke-width="2"/>')
    o.append(f'<rect x="{x0 + 34}" y="{y0 + 34}" width="{b - 68}" height="{b - 68}" rx="4" fill="#12181f" stroke="#2a3441"/>')
    o.append(f'<circle cx="{x0 + 18}" cy="{y0 + 18}" r="6" fill="#0b0f17"/>')
    o.append(f'<text x="{cx}" y="{cy - 10}" fill="{COPPER_HI}" font-family="{MONO}" font-size="20" font-weight="700" text-anchor="middle">SIAM</text>')
    o.append(f'<text x="{cx}" y="{cy + 14}" fill="{DIM}" font-family="{MONO}" font-size="13" text-anchor="middle">IC · FPGA</text>')
    o.append(f'<text x="{cx}" y="{cy + 34}" fill="{FAINT}" font-family="{MONO}" font-size="11" text-anchor="middle">AI HARDWARE</text>')

    # ---- characteristics table
    tx, ty = 560, 100
    o.append(f'<text x="{tx}" y="{ty}" fill="{DIM}" font-family="{MONO}" font-size="13" letter-spacing="2">CHARACTERISTICS</text>')
    rows = [
        ("V_CORE", "Focus", "digital IC design, FPGA acceleration"),
        ("N_SI", "Silicon", "RTL-to-GDS on SKY130, low-power ALUs"),
        ("t_NOW", "Building", "INT8 NN accelerator on AMD Kria KR260"),
        ("f_RF", "Signals", "phased-array beam control, ECG, PV"),
        ("I_NEXT", "Interests", "computer architecture, AI hardware"),
    ]
    for i, (sym, par, val) in enumerate(rows):
        y = ty + 34 + i * 34
        o.append(f'<line x1="{tx}" y1="{y + 11}" x2="{W - 40}" y2="{y + 11}" stroke="#1c2430"/>')
        o.append(f'<text x="{tx}" y="{y}" fill="{CYAN}" font-family="{MONO}" font-size="14">{esc(sym)}</text>')
        o.append(f'<text x="{tx + 90}" y="{y}" fill="{DIM}" font-family="{SANS}" font-size="15">{esc(par)}</text>')
        o.append(f'<text x="{tx + 180}" y="{y}" fill="{TEXT}" font-family="{SANS}" font-size="16">{esc(val)}</text>')

    # ---- live readings
    ry = 332
    o.append(f'<text x="{tx}" y="{ry}" fill="{DIM}" font-family="{MONO}" font-size="13" letter-spacing="2">LIVE READINGS</text>')
    meters = [("PUBLIC REPOS", r["repos"]), ("STARS", r["stars"]), ("FOLLOWERS", r["followers"]), ("CONTRIB · 1 YR", r["contrib"])]
    mw, mg = 140, 10
    for i, (lab, val) in enumerate(meters):
        mx = tx + i * (mw + mg)
        o.append(f'<rect x="{mx}" y="{ry + 14}" width="{mw}" height="96" rx="10" fill="#0a0f15" stroke="{EDGE}"/>')
        o.append(f'<text x="{mx + mw / 2}" y="{ry + 66}" fill="{GREEN}" font-family="{MONO}" font-size="34" font-weight="700" text-anchor="middle">{esc(val)}</text>')
        o.append(f'<text x="{mx + mw / 2}" y="{ry + 94}" fill="{DIM}" font-family="{MONO}" font-size="11.5" text-anchor="middle">{esc(lab)}</text>')
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    r = readings()
    print(r)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(draw(r))
    print("wrote", OUT)
