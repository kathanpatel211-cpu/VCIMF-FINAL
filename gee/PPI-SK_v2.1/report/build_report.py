"""
Project report: FRPIM v2.2, Van Punarjeevan Restoration Atlas and VanDrishti portal, Sub-division 2, Sabarkantha.
Writes cover.html and body.html (A4) into a work folder; render_report.js prints them to PDF; this script then
fills the contents page numbers (second pass) and merges cover + body.

Usage: python build_report.py WORK_DIR   (WORK_DIR holds img/ and fonts/)
"""
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
PAGES = json.loads((WORK / "pages.json").read_text()) if (WORK / "pages.json").exists() else {}
FONTS = WORK / "fonts"

# ------------------------------------------------------------------ facts (from the model log and register)
PH = {1: ("Phase 1", "#d7263d"), 2: ("Phase 2", "#f46036"), 3: ("Phase 3", "#fbb13c"), 4: ("Phase 4", "#ffe066"),
      5: ("Phase 5", "#fff6c2"), 6: ("Protected", "#2bb673"), 7: ("Excluded", "#8a978e")}
RANGES = [  # net ha phase 1-5, gross protected, gross excluded, blocks, gross total
    ("Poshina", [992.8, 3413.3, 1811.8, 1685.0, 1535.7], 1305.2, 2097.1, 1682, 13587.4),
    ("RDF Poshina", [682.4, 1738.6, 1766.1, 1758.3, 1029.0], 0.0, 720.5, 1126, 8062.7),
    ("RDF Khedbrahma", [2101.2, 2062.7, 1546.4, 1171.8, 732.3], 1733.9, 859.0, 1375, 10488.3),
    ("Vadali", [247.2, 679.1, 449.5, 690.8, 1837.5], 936.9, 1414.7, 906, 6550.4),
]
W_BASE = {"N1": 25, "N2": 15, "N3": 15, "N4": 15, "N5": 10, "N6": 10, "N7": 5, "N8": 5,
          "F1": 15, "F2": 10, "F3": 5, "F4": 5, "F5": 12, "F6": 7, "F7": 6, "F8": 6, "F9": 4,
          "F10": 8, "F11": 7, "F12": 3, "F13": 7, "F14": 5}
W_FIN = {"N1": 20.83, "N2": 16.07, "N3": 16.07, "N4": 16.07, "N5": 10.71, "N6": 10.71, "N7": 5.36, "N8": 4.17,
         "F1": 15, "F2": 10, "F3": 5, "F4": 5, "F5": 10.61, "F6": 6.19, "F7": 0, "F8": 18.2, "F9": 0,
         "F10": 8, "F11": 7, "F12": 3, "F13": 0, "F14": 12}
WORKS = [  # real 2027-28 advance-work KMLs, RDF Khedbrahma (portal register)
    ("RKB/2027-28/001", "Bavalkathiya Ha. 20 (JICA)", "Kheroj", 21.80, 83.8, 7.3),
    ("RKB/2027-28/002", "Bharmiya Ha. 25 (NPV)", "Digthali", 30.20, 99.1, 0.0),
    ("RKB/2027-28/003", "Bodiyan Talav Ha. 30", "Matoda", 38.29, 57.2, 0.0),
    ("RKB/2027-28/004", "Dharoi Ha. 15 (PERG)", "Dharoi", 21.08, 40.9, 0.0),
    ("RKB/2027-28/005", "Dharoi Ha. 30", "Dharoi", 37.24, 97.7, 0.0),
    ("RKB/2027-28/006", "Digthali Ha. 20", "Digthali", 24.59, 96.0, 3.3),
    ("RKB/2027-28/007", "Digthali Ha. 05", "Digthali", 6.19, 98.8, 0.0),
    ("RKB/2027-28/008", "Ambaigadha Ha. 8 (CAMPA)", "Matoda", 8.43, 95.4, 0.0),
]


def pg(key):
    return str(PAGES.get(key, "–"))


def mk(key):
    return f'<span class="mk">@@{key}@@</span>'


# ------------------------------------------------------------------ small SVG charts
def bar_range_phase():
    W, H, left, top, bh, gap = 760, 250, 130, 26, 30, 18
    maxv = max(sum(r[1]) + r[2] + r[3] for r in RANGES)
    s = [f'<svg viewBox="0 0 {W} {H}" class="chart" role="img" aria-label="Area by priority phase and range">']
    for i, (nm, ph, prot, excl, n, gross) in enumerate(RANGES):
        y = top + i * (bh + gap)
        s.append(f'<text x="{left - 10}" y="{y + bh / 2 + 4}" text-anchor="end" class="lab">{nm}</text>')
        x = left
        for k, v in enumerate(ph + [prot, excl]):
            w = (W - left - 70) * v / maxv
            col = PH[k + 1][1]
            s.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bh}" fill="{col}" stroke="#fff" stroke-width="1"/>')
            if w > 34:
                s.append(f'<text x="{x + w / 2:.1f}" y="{y + bh / 2 + 4}" text-anchor="middle" class="in{" dk" if k in (2, 3, 4) else ""}">{v / 1000:.1f}k</text>')
            x += w
        s.append(f'<text x="{x + 6:.1f}" y="{y + bh / 2 + 4}" class="lab num">{gross:,.0f} ha</text>')
    y = top + 4 * (bh + gap) + 2
    x = left
    for k in range(1, 8):
        s.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{PH[k][1]}" stroke="#999" stroke-width=".5"/><text x="{x + 16}" y="{y + 10}" class="lg">{PH[k][0]}</text>')
        x += 86
    s.append("</svg>")
    return "".join(s)


def bar_simple(rows, unit, colour="#1d6b47", w=760, lw=230, fmt="{:,.0f}"):
    bh, gap = 22, 10
    H = len(rows) * (bh + gap) + 10
    mx = max(v for _, v in rows) or 1
    s = [f'<svg viewBox="0 0 {w} {H}" class="chart" role="img">']
    for i, (lab, v) in enumerate(rows):
        y = 4 + i * (bh + gap)
        bw = (w - lw - 90) * v / mx
        s.append(f'<text x="{lw - 10}" y="{y + bh / 2 + 4}" text-anchor="end" class="lab">{lab}</text>')
        s.append(f'<rect x="{lw}" y="{y}" width="{max(bw, 1):.1f}" height="{bh}" rx="3" fill="{colour}"/>')
        s.append(f'<text x="{lw + bw + 7:.1f}" y="{y + bh / 2 + 4}" class="lab num">{fmt.format(v)} {unit}</text>')
    s.append("</svg>")
    return "".join(s)


def weights_chart():
    keys = list(W_BASE)
    w, h, left, top = 760, 230, 40, 14
    bw = (w - left - 10) / len(keys)
    s = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" aria-label="Base and final indicator weights">']
    mx = 26
    for g in (0, 5, 10, 15, 20, 25):
        y = top + (h - 60) * (1 - g / mx)
        s.append(f'<line x1="{left}" x2="{w - 10}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e3e8e4"/><text x="{left - 6}" y="{y + 3:.1f}" text-anchor="end" class="ax">{g}</text>')
    for i, k in enumerate(keys):
        x = left + i * bw
        for j, (val, col) in enumerate(((W_BASE[k], "#b9d7c4"), (W_FIN[k], "#0f3d2a" if k.startswith("N") else "#c8860a"))):
            hh = (h - 60) * val / mx
            s.append(f'<rect x="{x + 3 + j * (bw - 6) / 2:.1f}" y="{top + (h - 60) - hh:.1f}" width="{(bw - 8) / 2:.1f}" height="{hh:.1f}" fill="{col}"/>')
        s.append(f'<text x="{x + bw / 2:.1f}" y="{h - 32}" text-anchor="middle" class="ax">{k}</text>')
    s.append(f'<rect x="{left}" y="{h - 16}" width="11" height="11" fill="#b9d7c4"/><text x="{left + 16}" y="{h - 6}" class="lg">Base weight (points)</text>'
             f'<rect x="{left + 170}" y="{h - 16}" width="11" height="11" fill="#0f3d2a"/><text x="{left + 186}" y="{h - 6}" class="lg">Final, need indicators</text>'
             f'<rect x="{left + 360}" y="{h - 16}" width="11" height="11" fill="#c8860a"/><text x="{left + 376}" y="{h - 6}" class="lg">Final, feasibility indicators</text>')
    s.append("</svg>")
    return "".join(s)


def works_chart():
    w, left, bh, gap = 760, 210, 20, 9
    h = len(WORKS) * (bh + gap) + 30
    s = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" aria-label="Share of each 2027-28 site in Phase 1-2">']
    x50 = left + (w - left - 80) * 0.5
    for i, (wid, nm, beat, area, p12, pe) in enumerate(WORKS):
        y = 4 + i * (bh + gap)
        bw = (w - left - 80) * p12 / 100
        col = "#2bb673" if (p12 >= 50 and pe <= 10) else "#f6b73c"
        s.append(f'<text x="{left - 10}" y="{y + bh / 2 + 4}" text-anchor="end" class="lab">{nm}</text>')
        s.append(f'<rect x="{left}" y="{y}" width="{w - left - 80}" height="{bh}" rx="3" fill="#eef2ee"/><rect x="{left}" y="{y}" width="{bw:.1f}" height="{bh}" rx="3" fill="{col}"/>')
        s.append(f'<text x="{left + bw + 6:.1f}" y="{y + bh / 2 + 4}" class="lab num">{p12:.1f} %</text>')
    s.append(f'<line x1="{x50:.1f}" x2="{x50:.1f}" y1="0" y2="{h - 22}" stroke="#0f3d2a" stroke-dasharray="4 3"/><text x="{x50 + 4:.1f}" y="{h - 8}" class="ax">Green threshold: 50 % of area in Phase 1-2</text>')
    s.append("</svg>")
    return "".join(s)


def flow_model():
    box = lambda x, y, w, h, t, sub, c="#0f3d2a", tc="#fff": (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c}"/>'
        f'<text x="{x + w / 2}" y="{y + (h / 2 - 3 if sub else h / 2 + 5)}" text-anchor="middle" class="bt" fill="{tc}">{t}</text>' +
        (f'<text x="{x + w / 2}" y="{y + h / 2 + 13}" text-anchor="middle" class="bs" fill="{tc}">{sub}</text>' if sub else ""))
    arr = lambda x1, y1, x2, y2: f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#7d8a80" stroke-width="2" marker-end="url(#ah)"/>'
    s = ['<svg viewBox="0 0 760 640" class="chart" role="img" aria-label="FRPIM processing chain">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#7d8a80"/></marker></defs>']
    s.append(box(20, 10, 720, 54, "1 · Earth observation data (2000-2025)", "Sentinel-2 · Landsat 5-9 · FABDEM · MERIT Hydro · CHIRPS · MODIS · VIIRS · SoilGrids · Hansen GFC · WorldCover · GHSL", "#1d6b47"))
    s.append(arr(380, 64, 380, 86))
    s.append(box(20, 88, 350, 54, "2 · 10 ha planning grid", "316.23 m squares, UTM 43N, clipped to forest", "#163527"))
    s.append(box(390, 88, 350, 54, "3 · 22 indicators per block", "8 need (N1-N8) · 14 feasibility (F1-F14)", "#163527"))
    s.append(arr(370, 115, 388, 115))
    s.append(arr(565, 142, 565, 164))
    s.append(box(390, 166, 350, 54, "4 · Scaling 0-1", "2nd-98th percentile of natural vegetation, area + 20 km", "#163527"))
    s.append(box(20, 166, 350, 54, "5 · Constraint screen C1-C7", "Dense forest → Protected · constrained land → Excluded", "#5b6b60"))
    s.append(arr(388, 193, 372, 193))
    s.append(arr(565, 220, 565, 242))
    s.append(box(390, 244, 350, 54, "6 · Weight safeguards", "CV guard (CV < 0.05) · collinearity (ρ > 0.75, VIF > 5)", "#163527"))
    s.append(arr(565, 298, 565, 320))
    s.append(box(20, 322, 350, 64, "7a · Restoration Need Index", "RNI = Σ wᵢ·Nᵢ / 100", "#9d0208"))
    s.append(box(390, 322, 350, 64, "7b · Restoration Feasibility Index", "RFI = M^0.325 · S^0.325 · (0.55 + 0.45·TR)", "#1f78c8"))
    s.append(arr(195, 386, 330, 418))
    s.append(arr(565, 386, 430, 418))
    s.append(box(170, 420, 420, 60, "8 · Five classes each → 5 × 5 decision matrix", "quintiles of plantable blocks → Priority Phase 1-5", "#c8860a"))
    s.append(arr(380, 480, 380, 502))
    s.append(box(20, 504, 230, 60, "9a · Reliability", "500 Monte Carlo weight draws", "#163527"))
    s.append(box(265, 504, 230, 60, "9b · Treatment rules", "11-rule engine · species · SMC", "#163527"))
    s.append(box(510, 504, 230, 60, "9c · Ranking within phase", "RPS = 0.6·RNI + 0.4·RFI", "#163527"))
    s.append(arr(135, 564, 300, 586)); s.append(arr(380, 564, 380, 586)); s.append(arr(625, 564, 460, 586))
    s.append(box(120, 588, 520, 48, "10 · Van Punarjeevan Atlas  +  VanDrishti works portal", "", "#0f3d2a"))
    s.append("</svg>")
    return "".join(s)


def flow_portal():
    s = ['<svg viewBox="0 0 760 300" class="chart" role="img" aria-label="VanDrishti approval workflow">',
         '<defs><marker id="ah2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#7d8a80"/></marker></defs>']
    cols = [("RFO", "#2f9a66", "Range Forest Officer", ["Uploads treatment KML", "Sees FRPIM check on 3 maps", "Certifies site + SMC", "Justifies if not Green"]),
            ("ACF", "#3f7fd6", "Asst. Conservator", ["Reviews certification", "Optional checks, inspection", "Justifies deviation", "Sends to DCF / returns"]),
            ("DCF", "#d2861a", "Deputy Conservator", ["Approve", "Approve with deviation", "Return to ACF", "Not approve"])]
    for i, (r, c, t, items) in enumerate(cols):
        x = 20 + i * 250
        s.append(f'<rect x="{x}" y="10" width="220" height="230" rx="14" fill="#f4f7f4" stroke="{c}" stroke-width="2"/>')
        s.append(f'<rect x="{x}" y="10" width="220" height="50" rx="14" fill="{c}"/><rect x="{x}" y="40" width="220" height="20" fill="{c}"/>')
        s.append(f'<text x="{x + 110}" y="32" text-anchor="middle" class="bt" fill="#fff">{r}</text><text x="{x + 110}" y="50" text-anchor="middle" class="bs" fill="#fff">{t}</text>')
        for j, it in enumerate(items):
            s.append(f'<circle cx="{x + 22}" cy="{86 + j * 40}" r="4" fill="{c}"/><text x="{x + 34}" y="{90 + j * 40}" class="lab">{it}</text>')
        if i < 2:
            s.append(f'<line x1="{x + 222}" y1="125" x2="{x + 248}" y2="125" stroke="#7d8a80" stroke-width="2.5" marker-end="url(#ah2)"/>')
    s.append('<path d="M380 245 C380 285, 130 285, 130 245" fill="none" stroke="#b4261c" stroke-width="1.6" stroke-dasharray="5 4" marker-end="url(#ah2)"/>'
             '<text x="255" y="292" text-anchor="middle" class="ax" fill="#b4261c">Return to RFO for revision</text>'
             '<path d="M630 245 C630 275, 380 275, 380 245" fill="none" stroke="#b4261c" stroke-width="1.6" stroke-dasharray="5 4" marker-end="url(#ah2)"/>'
             '<text x="505" y="270" text-anchor="middle" class="ax" fill="#b4261c">Return to ACF</text>')
    s.append("</svg>")
    return "".join(s)


def matrix_html():
    M = [[5, 5, 5, 5, 4], [5, 4, 4, 4, 3], [4, 3, 3, 3, 2], [3, 2, 2, 2, 1], [2, 2, 1, 1, 1]]
    names = ["Very low", "Low", "Moderate", "High", "Very high"]
    h = ['<table class="mx"><tr><th class="corner">Need ↓ · Feasibility →</th>' + "".join(f"<th>{n}</th>" for n in names) + "</tr>"]
    for i in range(4, -1, -1):
        h.append(f"<tr><th>{names[i]}</th>" + "".join(f'<td style="background:{PH[M[i][j]][1]};color:{"#fff" if M[i][j] <= 2 else "#16211a"}">{M[i][j]}</td>' for j in range(5)) + "</tr>")
    h.append("</table>")
    return "".join(h)


LEG = {"p": [(PH[k][1], PH[k][0]) for k in range(1, 8)],
       "n": [("#fff3b0", "Very low"), ("#fcc45c", "Low"), ("#f9844a", "Moderate"), ("#e63946", "High"), ("#9d0208", "Very high"), (PH[6][1], "Protected"), (PH[7][1], "Excluded")],
       "f": [("#a0522d", "Very low"), ("#e0b36a", "Low"), ("#d9f0e3", "Moderate"), ("#56c1a7", "High"), ("#1f78c8", "Very high"), (PH[6][1], "Protected"), (PH[7][1], "Excluded")]}


def legend(kind):
    return '<div class="leg">' + "".join(f'<span><i style="background:{c}"></i>{t}</span>' for c, t in LEG[kind]) + "</div>"


def mapf(src, num, cap, h=95):
    return (f'<figure class="mapf"><div class="frame" style="height:{h}mm"><img src="img/{src}" alt="{cap}"></div>'
            f'<figcaption><b>Figure {num}.</b> {cap}</figcaption></figure>')


def shotf(src, num, cap, ratio="16/10", pos="top"):
    return (f'<figure class="shotf"><div class="sframe" style="aspect-ratio:{ratio}"><img src="img/{src}" alt="{cap}" style="object-position:{pos}"></div>'
            f'<figcaption><b>Figure {num}.</b> {cap}</figcaption></figure>')


def fig(src, num, cap, cls="", alt=""):
    return f'<figure class="{cls}"><img src="img/{src}" alt="{alt or cap}"><figcaption><b>Figure {num}.</b> {cap}</figcaption></figure>'


# ------------------------------------------------------------------ CSS
CSS = """
@font-face { font-family: Sora; src: url('fonts/Sora_400Regular.ttf'); font-weight: 400; }
@font-face { font-family: Sora; src: url('fonts/Sora_600SemiBold.ttf'); font-weight: 600; }
@font-face { font-family: Sora; src: url('fonts/Sora_700Bold.ttf'); font-weight: 700; }
@font-face { font-family: Sora; src: url('fonts/Sora_800ExtraBold.ttf'); font-weight: 800; }
@font-face { font-family: Inter; src: url('fonts/Inter_400Regular.ttf'); font-weight: 400; }
@font-face { font-family: Inter; src: url('fonts/Inter_500Medium.ttf'); font-weight: 500; }
@font-face { font-family: Inter; src: url('fonts/Inter_600SemiBold.ttf'); font-weight: 600; }
@font-face { font-family: Inter; src: url('fonts/Inter_700Bold.ttf'); font-weight: 700; }
:root { --forest: #0f3d2a; --canopy: #1d6b47; --gold: #c8860a; --ink: #16211a; --muted: #5b6b60; --rule: #d5ddd6; --soft: #eef3ee; --ember: #d7263d; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: Inter, sans-serif; font-size: 10pt; line-height: 1.55; color: var(--ink); }
h1, h2, h3, h4 { font-family: Sora, sans-serif; color: var(--forest); margin: 0; }
h2 { font-size: 15pt; margin: 18px 0 8px; padding-top: 4px; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 14px 0 6px; color: var(--canopy); break-after: avoid; }
p { margin: 0 0 8px; text-align: justify; hyphens: auto; }
ul, ol { margin: 0 0 8px; padding-left: 20px; } li { margin-bottom: 3px; }
.mk { font-size: 1px; color: #fff; line-height: 0; }
.sec { break-before: page; }
.chap { margin-top: 7mm; } .chap .opener { break-after: avoid; } .chap > .lead { break-before: avoid; }
.opener { display: grid; grid-template-columns: auto 1fr; gap: 18px; align-items: end; padding-bottom: 12px; border-bottom: 3px solid var(--forest); margin-bottom: 16px; }
.opener .num { font-family: Sora; font-weight: 800; font-size: 54pt; line-height: .9; color: var(--gold); }
.opener h1 { font-size: 24pt; line-height: 1.1; }
.opener .k { font-size: 8.5pt; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); font-weight: 600; margin-bottom: 4px; }
.lead { font-size: 11pt; color: #2b3a31; line-height: 1.6; }
figure { margin: 10px 0 14px; break-inside: avoid; }
figure img { width: 100%; display: block; border: 1px solid var(--rule); border-radius: 6px; }
figcaption { font-size: 8.5pt; color: var(--muted); margin-top: 5px; line-height: 1.45; }
figcaption b { color: var(--forest); }
.fullfig img { width: 100%; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.grid4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
.grid2 figure, .grid3 figure, .grid4 figure { margin: 0; }
table.t { width: 100%; border-collapse: collapse; font-size: 8.6pt; margin: 6px 0 4px; } .t thead { display: table-header-group; } .t tr { break-inside: avoid; }
.t th { background: var(--forest); color: #fff; font-weight: 600; text-align: left; padding: 5px 7px; font-size: 8.2pt; }
.t td { padding: 4.5px 7px; border-bottom: 1px solid var(--rule); vertical-align: top; }
.t tr:nth-child(even) td { background: #f6f9f6; }
.t .n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.t tfoot td { font-weight: 700; border-top: 2px solid var(--forest); background: #fff !important; }
.tcap { font-size: 8.5pt; color: var(--muted); margin: 10px 0 2px; font-weight: 600; } .tcap b { color: var(--forest); }
.sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; border: 1px solid rgba(0,0,0,.15); }
.box { border-radius: 10px; padding: 11px 14px; margin: 10px 0 12px; break-inside: avoid; font-size: 9.5pt; }
.box.key { background: linear-gradient(135deg, #0f3d2a, #1d6b47); color: #fff; } .box.key b { color: #f6c46a; }
.box.note { background: #fff7e6; border-left: 4px solid var(--gold); }
.box.green { background: var(--soft); border-left: 4px solid var(--canopy); }
.box.warn { background: #fdecea; border-left: 4px solid #b4261c; }
.box p:last-child, .box ul:last-child { margin-bottom: 0; }
.eq { font-family: Sora; font-size: 11pt; background: var(--soft); border-radius: 8px; padding: 10px 14px; margin: 8px 0 10px; text-align: center; color: var(--forest); break-inside: avoid; }
.eq small { display: block; font-family: Inter; font-size: 8.5pt; color: var(--muted); margin-top: 4px; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 10px 0 14px; }
.kpi { background: var(--soft); border-radius: 10px; padding: 10px 12px; break-inside: avoid; }
.kpi b { display: block; font-family: Sora; font-size: 19pt; color: var(--forest); line-height: 1.1; }
.kpi span { font-size: 8.3pt; color: var(--muted); }
.kpi.dark { background: var(--forest); } .kpi.dark b { color: #f6c46a; } .kpi.dark span { color: #cfe2d6; }
svg.chart { width: 100%; height: auto; display: block; }
svg .lab { font: 500 11px Inter; fill: #16211a; } svg .num { font-variant-numeric: tabular-nums; }
svg .in { font: 600 10px Inter; fill: #fff; } svg .in.dk { fill: #3a2a00; }
svg .lg, svg .ax { font: 500 10px Inter; fill: #5b6b60; }
svg .bt { font: 700 13px Sora; } svg .bs { font: 500 10.5px Inter; }
table.mx { border-collapse: separate; border-spacing: 3px; margin: 8px auto 6px; font-size: 9pt; break-inside: avoid; }
.mx th { font-weight: 600; color: var(--muted); padding: 4px 8px; font-size: 8.5pt; } .mx th.corner { font-size: 7.5pt; text-align: left; }
.mx td { width: 74px; height: 34px; text-align: center; font-family: Sora; font-weight: 700; font-size: 12pt; border-radius: 5px; }
.toc { display: grid; gap: 0; } .toc div { display: grid; grid-template-columns: 34px 1fr 40px; padding: 3px 0; border-bottom: 1px dotted #c9d3cb; font-size: 10pt; }
.toc .r { font-family: Sora; font-weight: 700; color: var(--gold); } .toc .p { text-align: right; color: var(--muted); font-variant-numeric: tabular-nums; }
.toc .sub { padding-left: 34px; font-size: 8.8pt; color: #3d4b42; grid-template-columns: 1fr 40px; }
.shot img { border-radius: 8px; box-shadow: 0 4px 14px rgba(0,0,0,.18); border: 0; }
.refs p { text-align: left; padding-left: 22px; text-indent: -22px; font-size: 8.8pt; margin-bottom: 5px; }
.small { font-size: 8.6pt; color: var(--muted); }
.titlepage { height: 255mm; display: grid; grid-template-rows: auto 1fr auto; }
.tp-top { display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid var(--forest); padding-bottom: 12px; }
.tp-top img { width: 66px; } .tp-top .k { font-size: 8.5pt; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); font-weight: 600; }
.tp-mid { display: grid; align-content: center; gap: 14px; }
.tp-mid h1 { font-size: 25pt; line-height: 1.15; }
.tp-mid .sub { font-size: 12pt; color: var(--canopy); font-family: Sora; }
.tp-bot { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; border-top: 2px solid var(--forest); padding-top: 12px; font-size: 9.5pt; }
.tp-bot b { font-family: Sora; color: var(--forest); display: block; font-size: 10.5pt; }
.pill { display: inline-block; font-size: 8pt; font-weight: 600; padding: 2px 8px; border-radius: 99px; }
.pg { background: #dff3e6; color: #17803a; } .pa { background: #fff1d6; color: #a65c00; } .pr { background: #fde0dc; color: #b4261c; }
.blank { color: #b8c2bb; text-align: center; }
.hero3d { background: radial-gradient(closest-side, #12573a, #062417); border-radius: 10px; padding: 4mm 6mm 3mm; margin-top: 8px; }
.hero3d img { border: 0; max-height: 56mm; width: auto; margin: 0 auto; display: block; } .hero3d figcaption { color: #cfe2d6; } .hero3d figcaption b { color: #f6c46a; }
figure.mapf, figure.shotf { margin: 0; break-inside: avoid; display: grid; grid-template-rows: auto 1fr; }
.mapf .frame { background: #f4f6f2; border: 1px solid var(--rule); border-radius: 6px; display: grid; place-items: center; overflow: hidden; padding: 2mm; }
.mapf .frame img { max-width: 100%; max-height: 100%; width: auto; height: auto; border: 0; border-radius: 0; object-fit: contain; }
.shotf .sframe { width: 100%; overflow: hidden; border-radius: 8px; box-shadow: 0 3px 12px rgba(0,0,0,.18); background: #050d09; }
.shotf .sframe img { width: 100%; height: 100%; object-fit: cover; border: 0; border-radius: 0; display: block; }
.mapf figcaption, .shotf figcaption { min-height: 9mm; }
.leg { display: flex; flex-wrap: wrap; gap: 2px 12px; justify-content: center; font-size: 8pt; color: var(--muted); margin: 4px 0 10px; }
.leg i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; border: 1px solid rgba(0,0,0,.15); }
.rowh { display: grid; grid-template-columns: auto 1fr; gap: 6mm; align-items: center; margin: 8px 0 2px; }
.rowh h3 { margin: 0; } .rowh .bar { height: 3px; background: linear-gradient(90deg, var(--gold), transparent); }
.vol { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6mm; margin: 6mm 0; }
.vol figure { margin: 0; } .vol img { width: 100%; border-radius: 4px; box-shadow: 0 6px 16px rgba(0,0,0,.28); border: 0; }
"""


def sect(num, kicker, title, key, lead=""):
    return (f'<section class="{'sec' if key in ('abs',) else 'chap'}">{mk(key)}<div class="opener"><div class="num">{num}</div><div><div class="k">{kicker}</div><h1>{title}</h1></div></div>'
            + (f'<p class="lead">{lead}</p>' if lead else ""))


def table(head, rows, cls_n=(), foot=None, widths=None):
    th = "".join(f'<th class="{"n" if i in cls_n else ""}"{f" style=width:{widths[i]}" if widths else ""}>{h}</th>' for i, h in enumerate(head))
    tb = "".join("<tr>" + "".join(f'<td class="{"n" if i in cls_n else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    tf = ("<tfoot><tr>" + "".join(f'<td class="{"n" if i in cls_n else ""}">{c}</td>' for i, c in enumerate(foot)) + "</tr></tfoot>") if foot else ""
    return f'<table class="t"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody>{tf}</table>'


# ------------------------------------------------------------------ content
def body():
    H = []
    # ---------------- title page (I. Title)
    H.append(f"""<section>{mk('title')}<div class="titlepage">
<div class="tp-top"><div><div class="k">Project Report · ACF Training</div><div class="k" style="margin-top:3px">Central Academy for State Forest Service, Coimbatore</div></div><img src="img/logo.png" alt="VanDrishti logo"></div>
<div class="tp-mid"><div class="k" style="font-size:9pt;letter-spacing:.14em;text-transform:uppercase;color:#c8860a;font-weight:700">I. Title</div>
<h1>Satellite-Guided Forest Restoration Planning: the FRPIM Model, the Van Punarjeevan Restoration Atlas and the VanDrishti Works Portal for Sub-division 2, Sabarkantha Forest Division, Gujarat</h1>
<div class="sub">Right land. Right treatment. Right order.</div>
<p class="lead" style="text-align:left">A block-level decision-support system that ranks 38,689 ha of forest in 5,089 blocks of 10 ha by restoration need and feasibility, recommends a treatment for each block, and checks every proposed work against these maps before approval.</p></div>
<div class="tp-bot"><div><b>Prepared by</b>Kathan H. Patel<br>Assistant Conservator of Forests (Trainee)<br>CASFOS, Coimbatore</div>
<div><b>Field attachment</b>Sub-division 2 (Poshina, RDF Poshina, RDF Khedbrahma, Vadali ranges)<br>Sabarkantha Forest Division, Himatnagar, Gujarat<br>November 2026</div></div></div></section>""")
    # ---------------- at a glance
    H.append(f"""<section class="sec">{mk('glance')}<div class="opener"><div class="num" style="font-size:34pt">✦</div><div><div class="k">Summary for decision makers</div><h1>The project at a glance</h1></div></div>
<div class="kpis"><div class="kpi dark"><b>38,689 ha</b><span>forest mapped in 5,089 blocks of 10 ha</span></div><div class="kpi"><b>22</b><span>satellite indicators per block</span></div>
<div class="kpi"><b>27,931 ha</b><span>net plantable area ranked</span></div><div class="kpi dark"><b>11,917 ha</b><span>in Phase 1-2: the first priority</span></div>
<div class="kpi"><b>87 %</b><span>of Phase 1-2 blocks stable in &gt; 80 % of 500 test runs</span></div><div class="kpi"><b>4</b><span>ranges, one consistent method</span></div>
<div class="kpi"><b>81 %</b><span>of 187.8 ha of 2027-28 field sites fall in Phase 1-2</span></div><div class="kpi dark"><b>3</b><span>products: model, atlas, works portal</span></div></div>
<div class="grid3">{mapf('mo_M1.jpg', 'A', 'Map 1 · Restoration need', 92)}{mapf('mo_M2.jpg', 'B', 'Map 2 · Feasibility', 92)}{mapf('mo_M3.jpg', 'C', 'Map 3 · Priority phase', 92)}</div>{legend('p')}
<div class="box key"><p><b>What the project delivers.</b> A transparent, reproducible model (FRPIM v2.2) built on free satellite data in Google Earth Engine; a 74-page printed atlas of every map behind each decision; and VanDrishti, a works portal in which the RFO uploads a treatment KML from the phone, sees at once where it falls on the three maps, and moves the file to the ACF and the DCF with every step on record. The model informs; the officers decide.</p></div></section>""")
    # ---------------- contents
    toc = [("I", "Title", "title"), ("II", "Abstract", "abs"), ("III", "Introduction", "intro"), ("IV", "Literature Review", "lit"),
           ("V", "Methodology (Material and Methods)", "meth"), ("VI", "Results", "res"), ("VII", "Discussion", "disc"),
           ("VIII", "Conclusion and Recommendations", "conc"), ("IX", "Reference List", "refs"), ("A–G", "Appendices", "app")]
    subs = {"app": [("Appendix F · Volume II: Restoration Atlas", "appg"), ("Appendix G · Map portfolio by range and layer", "appf")], "meth": [("Model framework and data", "m1"), ("Indices, classes and the 5 × 5 matrix", "m2"), ("Worked example of one block", "m3"),
                     ("Field validation design (stratified random sampling)", "m4"), ("VanDrishti portal", "m5")],
            "res": [("Maps 1 to 3", "r1"), ("Results by range", "r2"), ("Treatments, species and SMC", "r3"), ("Reliability of the priorities", "r4"),
                    ("Validation", "r5"), ("VanDrishti in operation", "r6")]}
    t = [f'<section class="sec">{mk("toc")}<div class="opener"><div class="num" style="font-size:34pt">≡</div><div><div class="k">Report format as prescribed</div><h1>Contents</h1></div></div><div class="toc">']
    for r, nm, k in toc:
        t.append(f'<div><span class="r">{r}</span><span>{nm}</span><span class="p">{pg(k)}</span></div>')
        for s_nm, s_k in subs.get(k, []):
            t.append(f'<div class="sub"><span>{s_nm}</span><span class="p">{pg(s_k)}</span></div>')
    t.append("</div>")
    t.append('<h3 style="margin-top:14px">List of key figures and tables</h3><div class="toc">')
    for nm, k in [("Figure 5.1 · FRPIM processing chain", "m1"), ("Table 5.3 · The 22 indicators and their weights", "m1"), ("Table 5.4 · Class ranges by sub-division", "m2"), ("Figure 5.3 · The 5 × 5 decision matrix", "m2"),
                  ("Table 5.6 · Worked calculation for one block", "m3"), ("Table 5.7 · Stratified sample allocation", "m4"), ("Figure 5.4 · VanDrishti approval workflow", "m5"),
                  ("Figures 6.1-6.3 · Maps 1, 2 and 3", "r1"), ("Table 6.2 · Area by range and phase", "r2"), ("Table 6.5 · 2027-28 field sites against FRPIM", "r5")]:
        t.append(f'<div class="sub" style="padding-left:0"><span>{nm}</span><span class="p">{pg(k)}</span></div>')
    t.append("</div></section>")
    H.append("".join(t))
    # ---------------- II abstract
    H.append(sect("II", "Abstract", "Abstract", "abs") + """
<p class="lead">Forest restoration budgets under CAMPA, the Green India Mission, Nagar Van and MGNREGA are spent block by block, yet the choice of site is usually made from local knowledge alone, with no common yardstick to show that the most degraded and most restorable land is treated first. This project built and applied such a yardstick for Sub-division 2 of Sabarkantha Forest Division, Gujarat (Poshina, RDF Poshina, RDF Khedbrahma and Vadali ranges; 38,689 ha).</p>
<p>The Forest Restoration Priority and Intervention Model (FRPIM v2.2) divides the forest into 5,089 blocks of 10 ha and scores each block with 22 indicators derived in Google Earth Engine from Sentinel-2, Landsat 5-9, FABDEM, MERIT Hydro, CHIRPS, MODIS, VIIRS, SoilGrids, Hansen Global Forest Change and other open datasets. Eight indicators form a Restoration Need Index (RNI) and fourteen form a Restoration Feasibility Index (RFI), in which moisture and soil are multiplied so that one cannot compensate for the other. Dense forest (canopy ≥ 40 %) is held as Protected and land dominated by water, drains, steep slopes, settlements, cropland or rock is Excluded. Need and feasibility classes are combined in a 5 × 5 matrix to give Priority Phase 1 to 5; 500 Monte Carlo redraws of the weights test the stability of every priority; an eleven-rule engine assigns the treatment, species group and soil-moisture conservation (SMC) need.</p>
<p>Of 27,931 ha net plantable land, 11,917 ha (43 %) fall in Phase 1-2, and 87 % of these blocks keep their priority in more than 80 % of the weight redraws. Blank-area plantation (11,947 ha) and SMC with drought-hardy planting (10,115 ha) are the dominant treatments. RDF Khedbrahma (4,164 ha) and Poshina (4,406 ha) hold most of the first-priority land; Vadali is mostly Phase 5. Eight 2027-28 advance-work sites prepared by RDF Khedbrahma range (187.8 ha) fall 81 % in Phase 1-2, and none is rejected by the model. A design-based field accuracy assessment of 38 stratified random plots (Olofsson et al. 2014) has been designed and its results are to be added on completion of the field visits. The outputs are delivered as a 74-page Restoration Atlas and as VanDrishti, a works portal that checks every treatment KML against the three maps and routes it from RFO to ACF to DCF with recorded justification for any deviation. The system is open, low-cost and transferable to any division in India.</p>
<div class="box green"><p><b>Keywords:</b> forest restoration prioritisation; remote sensing; Google Earth Engine; multi-criteria decision analysis; restoration need; restoration feasibility; Monte Carlo sensitivity; stratified random sampling; decision-support system; Gujarat.</p></div></section>""")
    # ---------------- III introduction
    H.append(sect("III", "Context for the study", "Introduction", "intro", "Gujarat's dry deciduous forests of the Aravalli foothills carry heavy pressure from grazing, fuelwood collection, fire and erosion. Every year each range proposes plantation and soil-moisture works; the question this project answers is simple to ask and hard to answer: <b>which land should be treated first, and how?</b>") + f"""
<h2>3.1 Rationale</h2>
<p>Restoration funds are finite and sites compete for them. When sites are chosen mainly by accessibility or habit, money can go to land that is not degraded (and would recover by itself under protection) or to land where planting is unlikely to survive (shallow, rocky, dry or steep). Both errors waste effort. India's commitment to restore 26 million ha of degraded land by 2030 and the UN Decade on Ecosystem Restoration (2021-2030) demand that each hectare be chosen on evidence. Free satellite archives and cloud computing now make it possible to measure degradation and site potential consistently across a whole division, at a cost close to zero.</p>
<p>The project was therefore designed to give the Range Forest Officer, the Assistant Conservator and the Deputy Conservator of Forests a common, transparent yardstick: one map of need, one of feasibility and one of priority, at the scale of a 10 ha block that a forest guard can walk, and a simple tool to check any proposed boundary against them.</p>
<h2>3.2 Study area</h2>
<div class="grid2" style="align-items:start"><div>
<p>Sub-division 2 of Sabarkantha Forest Division (headquarters Himatnagar) lies in the Aravalli foothills of north-east Gujarat, along the Rajasthan border, between about 23.7° and 24.5° N and 72.8° and 73.3° E. It comprises four ranges: Poshina, RDF Poshina, RDF Khedbrahma and Vadali. The forests are dry deciduous (teak, khair, dhavdo, timru and their associates) on rocky hills with shallow, stony soils, in the upper catchment of the Sabarmati and its tributaries. Rainfall is monsoonal and erratic; the dry season lasts about eight months.</p>
{table(["Range", "Blocks", "Forest area (ha)"], [[r[0], f"{r[4]:,}", f"{r[5]:,.0f}"] for r in RANGES], (1, 2), ["Sub-division 2", "5,089", "38,689"])}
<p class="small">Area: blocks of the 10 ha grid clipped to the forest boundary of the four ranges (division shapefile, 2026).</p></div>
{mapf('mo_M3.jpg', '3.1', 'Sub-division 2: the four ranges (dashed boundaries) on the priority map.', 118)}</div>
<h2>3.3 Key terms and definitions</h2>
{table(["Term", "Meaning in this report"], [
        ["Block", "A 10 ha planning unit (316.23 m square, WGS 84 / UTM 43N) clipped to the forest boundary; blocks of 2 ha or more are kept."],
        ["Indicator", "A measurable property of a block from satellite data, scaled 0-1 (N1-N8 need, F1-F14 feasibility)."],
        ["RNI", "Restoration Need Index (0-1): how degraded the block is."],
        ["RFI", "Restoration Feasibility Index (0-1): how likely restoration is to succeed, from moisture (M), soil (S), terrain (T) and risk (R)."],
        ["Phase 1-5", "Priority from the 5 × 5 need × feasibility matrix; Phase 1 first."],
        ["Protected (C1)", "Block with tree canopy ≥ 40 %: protection, not planting."],
        ["Excluded (C2-C7)", "Block where water, drains, slope &gt; 45 %, built-up, cropland or rock cover more than 30 %."],
        ["Stability (G5)", "Share of 500 random weight draws in which a block stays in Phase 1-2."],
        ["Net plantable ha", "Block area minus its constrained share."],
        ["FRPIM check", "Green / Amber / Red verdict given by VanDrishti to a treatment KML."]])}
<h2>3.4 Research questions and hypotheses</h2>
<ol><li><b>RQ1.</b> Can open satellite data measure restoration need and feasibility consistently at 10 ha resolution across four ranges? <i>H1: indicator scores vary enough across blocks to separate classes (coefficient of variation ≥ 0.05) and agree with field measurements.</i></li>
<li><b>RQ2.</b> Does combining need and feasibility give a stable order of work? <i>H2: most Phase 1-2 blocks keep their priority under plausible changes of the weights.</i></li>
<li><b>RQ3.</b> Do the model's priorities agree with the sites the range selects for planting? <i>H3: real proposed sites fall mainly in Phase 1-2.</i></li>
<li><b>RQ4.</b> Can the maps be put to daily use in the approval of works? <i>H4: a portal can check a KML against the maps in seconds and keep a complete record of decisions.</i></li></ol>
<h2>3.5 Scope</h2>
<p>The study covers all forest blocks of the four ranges. It plans restoration; it does not replace the working plan, the legal status of land, or the field inspection that precedes every estimate. Rights, encroachment and FRA claims are outside the model and are certified in the field by the RFO.</p></section>""")
    # ---------------- IV literature
    H.append(sect("IV", "State of knowledge", "Literature Review", "lit") + f"""
<h2>4.1 Prioritising restoration</h2>
<p>The Restoration Opportunities Assessment Methodology (IUCN &amp; WRI 2014) set the practice of mapping where restoration is needed and where it is possible, and weighing both with stakeholders. At global scale, Strassburg et al. (2020) showed that choosing sites by combined benefit and cost can triple the gains of a fixed budget compared with untargeted restoration. Most applications, however, work at national or landscape scale (km² cells) and stop at a map; few reach the scale at which a forest range actually chooses a plantation site, and fewer link the map to the approval of works.</p>
<h2>4.2 Measuring degradation from space</h2>
<p>NDVI and its derivatives are the standard measures of vegetation condition (Pettorelli et al. 2005). Because greenness in drylands follows rainfall, residual-trend methods (RESTREND; Evans &amp; Geerken 2004) separate human-induced decline from climate. Bare-soil indices (Rikimaru et al. 2002) capture exposed soil better than NDVI alone. Global Forest Change (Hansen et al. 2013) gives a consistent record of tree loss since 2000, and very-high-resolution canopy height (Tolan et al. 2024) now measures canopy cover at 1 m. RUSLE (Renard et al. 1997) remains the accepted model of erosion risk, and MODIS and VIIRS fire products (Giglio et al. 2018; Schroeder et al. 2014) record fire frequency.</p>
<h2>4.3 Measuring feasibility</h2>
<p>Seedling survival in dry forests is limited first by water and soil. The topographic wetness index (Beven &amp; Kirkby 1979), height above nearest drainage (Nobre et al. 2011) and heat load (McCune &amp; Keon 2002) describe where water collects and how much the sun dries the site. SoilGrids 2.0 (Poggio et al. 2021) gives texture, stones and water capacity, though at 250 m. Natural regeneration succeeds where seed sources and rootstock remain (Chazdon &amp; Guariguata 2016), which is why distance to dense forest enters the model.</p>
<h2>4.4 Combining criteria and testing them</h2>
<p>Weighted linear combination is the most used multi-criteria method in GIS (Malczewski 1999), but its results depend on weights that are partly judgement. Global sensitivity analysis (Saltelli et al. 2008) recommends redrawing the weights many times to see which results are robust. Map accuracy must be reported with design-based estimators from a probability sample; stratified random sampling with the map classes as strata is the recommended design (Olofsson et al. 2014; Stehman 2014).</p>
<h2>4.5 Gap addressed by this project</h2>
{table(["What existing approaches do", "What was missing", "What FRPIM / VanDrishti add"], [
        ["National or landscape maps (1 km cells)", "Scale of a range's plantation decision", "10 ha blocks a forest guard can walk"],
        ["Need or suitability alone", "Both together, with an order of work", "RNI × RFI → Phase 1-5 matrix"],
        ["Fixed expert weights", "Evidence that priorities are robust", "500 Monte Carlo redraws per block"],
        ["Generic land-cover legends", "Treatment the forester can execute", "11-rule engine: treatment, species, SMC"],
        ["Maps delivered as reports", "Use in the approval of works", "VanDrishti: KML check, RFO → ACF → DCF record"]])}
</section>""")
    # ---------------- V methodology
    ind = [
        ("N1", "Canopy deficit", "Meta/WRI canopy height 1 m; Hansen loss removed", 25, 20.83), ("N2", "Bare soil at peak greenness", "Sentinel-2 L2A, BSI and fractional cover, 2021-25", 15, 16.07),
        ("N3", "NDVI decline (RESTREND)", "Landsat 5-9 NDVI 2000-25 vs CHIRPS rain", 15, 16.07), ("N4", "Erosion risk (RUSLE)", "CHIRPS, SoilGrids, MERIT Hydro, Sentinel-2", 15, 16.07),
        ("N5", "Biomass deficit", "ESA CCI above-ground biomass v6", 10, 10.71), ("N6", "Unrecovered tree loss", "Hansen GFC v1.13 + Landsat recovery", 10, 10.71),
        ("N7", "Evergreen shrub invasion", "Sentinel-2 dry/peak seasonality", 5, 5.36), ("N8", "Nearness to dense forest", "Canopy height ≥ 4.8 m, 5 km search", 5, 4.17),
        ("F1", "Wetness (CTI)", "Hydrography90m", 15, 15.0), ("F2", "Soil water capacity", "SoilGrids 2.0 (0-30 cm)", 10, 10.0), ("F3", "Climatic water balance", "CHIRPS − MODIS MOD16 PET", 5, 5.0),
        ("F4", "Near seasonal water", "JRC Global Surface Water", 5, 5.0), ("F5", "Soil depth proxy", "FABDEM slope/curvature + MERIT HAND", 12, 10.61), ("F6", "Low rockiness", "FABDEM surface roughness", 7, 6.19),
        ("F7", "Texture", "SoilGrids sand/clay", 6, 0.0), ("F8", "Low coarse fragments", "SoilGrids cfvo", 6, 18.2), ("F9", "Soil pH", "SoilGrids", 4, 0.0),
        ("F10", "Slope", "FABDEM 30 m", 8, 8.0), ("F11", "Cool aspect (heat load)", "FABDEM", 7, 7.0), ("F12", "Concave curvature", "FABDEM", 3, 3.0),
        ("F13", "Low fire frequency", "VIIRS 375 m + MODIS MCD64A1", 7, 0.0), ("F14", "Low biotic pressure", "GHSL population, WorldCover built-up, GRIP4 roads", 5, 12.0)]
    H.append(sect("V", "Material and methods", "Methodology", "meth", "The method runs in two stages. <b>Run 1</b> computes every layer for every block in Google Earth Engine; <b>Run 2</b> scales, weights and classifies the blocks. All steps are scripted, seeded and reproducible.") + f"""
{mk('m1')}<h2>5.1 Model framework</h2>
<figure style="max-width:86%;margin-left:auto;margin-right:auto">{flow_model()}<figcaption><b>Figure 5.1.</b> FRPIM v2.2 processing chain, from satellite archives to the atlas and the works portal.</figcaption></figure>
<h2>5.2 Planning unit</h2>
<p>A regular grid of 10 ha squares (316.23 m side) in WGS 84 / UTM zone 43N was laid over the forest boundary of the four ranges and clipped to it; fragments under 2 ha were dropped. The 10 ha block matches the size of a typical plantation coupe and can be walked in an hour, so every map statement can be checked on the ground. The sub-division yields 5,089 blocks (38,689 ha).</p>
<h2>5.3 Data</h2>
{table(["Dataset", "Resolution", "Period", "Used for"], [
        ["Sentinel-2 L2A with Cloud Score+ (Pasquarella et al. 2023)", "10 m", "2021-2025", "Bare soil, cover, shrub invasion, moisture response"],
        ["Landsat 5/7/8/9 Collection 2 Level-2", "30 m", "2000-2025", "NDVI trend (RESTREND), greenness change"],
        ["Meta/WRI Global Canopy Height (Tolan et al. 2024)", "1 m", "2018-2020", "Canopy cover, dense forest (C1)"],
        ["Hansen Global Forest Change v1.13", "30 m", "2000-2024", "Tree loss and recovery"],
        ["FABDEM v1-2 (Hawker et al. 2022)", "30 m", "-", "Slope, aspect, curvature, roughness"],
        ["MERIT Hydro; Hydrography90m", "90 m", "-", "HAND, wetness index, drains"],
        ["CHIRPS daily rainfall (Funk et al. 2015)", "5.5 km", "2000-2025", "RESTREND, RUSLE R, water balance"],
        ["MODIS MOD16A2GF PET; MCD64A1 burned area", "500 m", "2001-2025", "Water balance, fire"],
        ["VIIRS 375 m active fire", "375 m", "2015-2025", "Fire frequency"],
        ["SoilGrids 2.0 (Poggio et al. 2021)", "250 m", "-", "Texture, stones, pH, water capacity"],
        ["ESA WorldCover v200; Dynamic World", "10 m", "2021-2025", "Built-up, cropland, water, grassland"],
        ["ESA CCI Biomass v6; JRC Global Surface Water; GHSL; GRIP4; WDPA", "30 m-1 km", "2020-2022", "Biomass, water, people, roads, protected areas"]], widths=["38%", "11%", "13%", "38%"])}
<p class="tcap"><b>Table 5.3.</b> The 22 indicators, their sources, and base and final weights (points out of 100 for need; group points for feasibility).</p>
{table(["Code", "Indicator", "Source", "Base", "Final"], [[k, n, s, f"{b:g}", f"{f:.2f}"] for k, n, s, b, f in ind], (3, 4))}
<h2>5.4 Scaling and weight safeguards</h2>
<p>Each raw indicator was scaled to 0-1 between its 2nd and 98th percentile computed over natural vegetation of the sub-division plus a 20 km buffer, so that the scale reflects the local landscape and not a few extreme pixels. Indicators where higher raw values mean better conditions were inverted so that, for every N, 1 means more need and, for every F, 1 means more feasible.</p>
<p>Two safeguards adjust the base weights before scoring. The <b>CV guard</b> sets to zero any indicator whose coefficient of variation across blocks is below 0.05, because it cannot discriminate, and shares its points within its group; in Sub-division 2 this applied to texture (F7, CV 0.011), pH (F9, CV 0.001) and fire frequency (F13, CV 0.027). The <b>collinearity guard</b> merges pairs with Spearman ρ &gt; 0.75 (canopy deficit N1 with nearness to dense forest N8; soil depth F5 with rockiness F6) so that one property is not counted twice.</p>
<figure>{weights_chart()}<figcaption><b>Figure 5.2.</b> Base and final weights after the CV and collinearity guards.</figcaption></figure>
</section>""")
    H.append(f"""<section class="flow">{mk('m2')}<h2>5.5 The two indices</h2>
<div class="eq">RNI = Σ<sub>i=1..8</sub> w<sub>i</sub> · N<sub>i</sub> / 100<small>weighted mean of the eight need indicators (weights sum to 100 points)</small></div>
<p>For feasibility, the fourteen indicators are first averaged within four groups with fixed group points: moisture M (F1-F4, 35), soil S (F5-F9, 35), terrain T (F10-F12, 18) and risk R (F13-F14, 12). Moisture and soil are then <b>multiplied</b>, so that a block with no water or no soil cannot be rescued by good terrain:</p>
<div class="eq">RFI = M<sup>0.325</sup> · S<sup>0.325</sup> · (0.55 + 0.45 · TR), &nbsp;&nbsp; TR = (18·T + 12·R) / 30<small>exponents 0.65 × 35/70 each; terrain and risk adjust the result by up to ± 45 %</small></div>
<h2>5.6 Constraints</h2>
<p>Before classification, blocks with tree canopy ≥ 40 % are set aside as <b>Protected (C1)</b>: protection and natural regeneration, not planting. Blocks where water, drains, slopes &gt; 45 %, built-up land, cropland or rock outcrop together cover more than 30 % are <b>Excluded (C2-C7)</b>. In Sub-division 2, 462 blocks are Protected and 803 Excluded; 3,824 blocks enter the decision matrix.</p>
<h2>5.7 Classes and the decision matrix</h2>
<p>RNI and RFI are each cut into five classes at the 20th, 40th, 60th and 80th percentiles of the 3,824 plantable blocks (RNI breaks 0.476, 0.518, 0.554, 0.597; RFI breaks 0.492, 0.534, 0.562, 0.592). The two classes are combined in a 5 × 5 matrix in which need dominates: feasibility moves a block by one or two phases at most. Within a phase, blocks are ranked by the Restoration Priority Score RPS = 0.6 · RNI + 0.4 · RFI.</p>
<p><b>Class ranges differ by sub-division.</b> Plantation targets in Sabarkantha Division are allotted range-wise, and Sub-division 1 (Dholwani, Raigadh, Vijaynagar) is largely dense forest with scattered degraded patches, a different landscape from Sub-division 2. Each sub-division is therefore ranked within itself: the same indicators, marks method, formulas and decision matrix are used, but the class cut-offs are the 20th, 40th, 60th and 80th percentiles of that sub-division's own plantable blocks (adopted 19-12-2026). A single division-wide scale was also tested and set aside, because it placed most Sub-division 1 blocks in Phase 5.</p>
<table class="t"><tr><th>Class</th><th>RNI · Sub-div. 2</th><th>RNI · Sub-div. 1</th><th>RFI · Sub-div. 2</th><th>RFI · Sub-div. 1</th></tr>
<tr><td>Very Low</td><td>&lt; 0.476</td><td>&lt; 0.403</td><td>&lt; 0.492</td><td>&lt; 0.463</td></tr>
<tr><td>Low</td><td>0.476 – 0.518</td><td>0.403 – 0.466</td><td>0.492 – 0.534</td><td>0.463 – 0.512</td></tr>
<tr><td>Moderate</td><td>0.518 – 0.554</td><td>0.466 – 0.512</td><td>0.534 – 0.562</td><td>0.512 – 0.551</td></tr>
<tr><td>High</td><td>0.554 – 0.597</td><td>0.512 – 0.559</td><td>0.562 – 0.592</td><td>0.551 – 0.591</td></tr>
<tr><td>Very High</td><td>≥ 0.597</td><td>≥ 0.559</td><td>≥ 0.592</td><td>≥ 0.591</td></tr></table>
<p class="tcap"><b>Table 5.4.</b> Class ranges adopted for each sub-division (Sub-division 1: 2,412 plantable blocks; Sub-division 2: 3,824). A phase is comparable within a sub-division, not across them.</p>
{matrix_html()}
<p class="small" style="text-align:center"><b style="color:#0f3d2a">Figure 5.3.</b> Decision matrix: priority phase for each combination of need class (rows) and feasibility class (columns).</p>
<h2>5.8 Reliability (Monte Carlo)</h2>
<p>Weights carry judgement, so their effect was tested. The model redrew all need weights and all feasibility group weights 500 times from Dirichlet distributions centred on the base weights (concentration 125, random seed 2026), recomputed the class breaks in each draw and recorded how often each block stayed in Phase 1-2. This share, <b>stability_p12</b>, is mapped as layer G5: above 80 % robust, 50-80 % moderately stable, below 50 % marginal.</p>
<h2>5.9 Treatment rules</h2>
<p>An eleven-rule engine assigns one treatment to each block, testing in a fixed order: protect dense forest; not plantable; fire protection first (F13 &lt; 0.55); hydro-compatible planting (waterlogging); soil stabilisation first (erosion flag and S &lt; 0.45); rocky-microsite planting; clear invasives then plant (N7 ≥ 0.30); SMC with drought-hardy planting (M &lt; 0.35 or driest quartile); ANR and gap planting (canopy 10-40 % or need Very Low); blank-area plantation (canopy &lt; 10 %); otherwise mixed native planting. The species group follows the lower of M and S, and SMC is flagged where the site responds to moisture conservation.</p>
<h2>5.10 Computation</h2>
<p>Run 1 was executed in Google Earth Engine for each range. Run 2 (scaling, weights, indices, classes, Monte Carlo and rules) was executed with a line-by-line Python port of the Earth Engine code that reproduces the Earth Engine results exactly: it was verified with zero differences on all 829 blocks of the earlier Khedbrahma run before use.</p></section>""")
    ex = [("N1 Canopy deficit", 0.9974, 20.83), ("N2 Bare soil", 0.8222, 16.07), ("N3 NDVI decline", 0.5920, 16.07), ("N4 Erosion", 0.3447, 16.07),
          ("N5 Biomass deficit", 0.9719, 10.71), ("N6 Tree loss", 0.0, 10.71), ("N7 Shrub invasion", 0.0, 5.36), ("N8 Near dense forest", 0.4103, 4.17)]
    rows = [[n, f"{v:.3f}", f"{w:.2f}", f"{v * w:.2f}"] for n, v, w in ex]
    H.append(f"""<section class="flow">{mk('m3')}<h2>5.11 Worked example: how one block gets its priority</h2>
<p>Block <b>SBK_300258_2672915</b> lies in Digthali beat, RDF Khedbrahma (10.02 ha, canopy 0.1 %, slope 7.7 %). Its values below are taken directly from the model output; the arithmetic can be checked by hand.</p>
<p class="tcap"><b>Table 5.6a.</b> Restoration Need Index.</p>
{table(["Indicator", "Score (0-1)", "Weight (pts)", "Score × weight"], rows, (1, 2, 3), ["RNI = 61.17 / 100", "", "100.00", "0.612"])}
<p class="tcap"><b>Table 5.6b.</b> Feasibility groups.</p>
{table(["Group", "Indicators (score × weight)", "Group points", "Group score"], [
        ["M Moisture", "F1 0.319×15 + F2 0.782×10 + F3 0.213×5 + F4 0.335×5 = 15.34", "35", "0.438"],
        ["S Soil", "F5 0.833×10.61 + F6 0.909×6.19 + F8 0.899×18.20 = 30.82", "35", "0.881"],
        ["T Terrain", "F10 1.000×8 + F11 0.366×7 + F12 0.565×3 = 12.26", "18", "0.681"],
        ["R Risk", "F14 0.433×12 = 5.19", "12", "0.433"]], (2, 3))}
<div class="eq">TR = (18 × 0.681 + 12 × 0.433) / 30 = 0.582 &nbsp;→&nbsp; RFI = 0.438<sup>0.325</sup> × 0.881<sup>0.325</sup> × (0.55 + 0.45 × 0.582) = 0.765 × 0.960 × 0.812 = <b>0.596</b></div>
<div class="grid2"><div class="box green"><p><b>Classes.</b> RNI 0.612 ≥ 0.597 → need class 5 (Very high). RFI 0.596 ≥ 0.592 → feasibility class 5 (Very high). Matrix cell (5, 5) → <b>Phase 1</b>. RPS = 0.6 × 0.612 + 0.4 × 0.596 = 0.605.</p></div>
<div class="box green"><p><b>Treatment.</b> Moisture M = 0.438 is in the driest quartile → <b>SMC + drought-hardy planting</b> (khair, ber, desi babul, guggal, hingor), SMC required. Stability: Phase 1-2 in <b>100 %</b> of 500 weight draws.</p></div></div>
<p>A third of this block (33 %) lies inside the real 2027-28 advance-work site "Digthali Ha. 20" proposed by the RFO, which VanDrishti checked as Green with 96 % of its area in Phase 1-2 (Section 6.5).</p>
{mk('m4')}<h2>5.12 Field validation design: stratified random sampling</h2>
<p>To measure how far the maps agree with the ground, a probability sample was drawn in Khedbrahma range, where the model was first developed (829 blocks, 6,247 ha). The design follows the good-practice guidance of Olofsson et al. (2014).</p>
<ul><li><b>Strata:</b> the seven classes of Map 3 (Phase 1-5, Protected, Excluded).</li>
<li><b>Selection:</b> simple random sampling without replacement within each stratum, by a seeded script (seed 2026), with two ordered reserves per stratum.</li>
<li><b>Plot:</b> a 30 m radius circle (0.28 ha) at a random point at least 30 m inside the block.</li>
<li><b>Blind visits:</b> field teams receive only coordinates and neutral plot numbers; model classes stay in the office file.</li>
<li><b>Quality control:</b> four plots (about 10 %) revisited by a second team.</li></ul>
<p class="tcap"><b>Table 5.7.</b> Sample allocation, Khedbrahma range.</p>
{table(["Stratum (Map 3 class)", "Blocks N<sub>h</sub>", "Area (ha)", "Sample n<sub>h</sub>", "Reserves", "Weight N<sub>h</sub>/n<sub>h</sub>"], [
        ["Phase 1", "96", "789.5", "6", "2", "16.00"], ["Phase 2", "185", "1,505.6", "6", "2", "30.83"], ["Phase 3", "149", "1,201.8", "6", "2", "24.83"],
        ["Phase 4", "131", "999.1", "6", "2", "21.83"], ["Phase 5", "129", "944.2", "6", "2", "21.50"], ["Protected (C1)", "54", "362.4", "4", "2", "13.50"],
        ["Excluded (C2-C7)", "85", "444.0", "4", "2", "21.25"]], (1, 2, 3, 4, 5), ["Total", "829", "6,246.6", "38", "14", "-"])}
<p>At each plot the team records canopy cover by 20-point intercept, ground cover, invasive shrubs, erosion (0-4), fire, grazing and cutting (0-2), soil depth at five points, slope, aspect, landform, texture and the share of constraints, with photographs and GPS. A field need index (FNI) and field feasibility index (FFI), fixed in advance in the protocol, give each plot a field phase from the same matrix. Overall, user's and producer's accuracy and area-adjusted estimates are computed with the stratified estimators</p>
<div class="eq">Ô = Σ<sub>h</sub> W<sub>h</sub> · p̂<sub>hh</sub> , &nbsp;&nbsp; W<sub>h</sub> = A<sub>h</sub> / A , &nbsp;&nbsp; SE(Ô) = √( Σ<sub>h</sub> W<sub>h</sub><sup>2</sup> · p̂<sub>h</sub>(1 − p̂<sub>h</sub>) / (n<sub>h</sub> − 1) )<small>Olofsson et al. (2014); rank agreement of RNI with FNI and RFI with FFI by Spearman ρ with 2,000 bootstrap resamples</small></div>
<p>With 38 plots, the 95 % confidence interval on overall accuracy is about ± 15 percentage points; this precision, set by field capacity, is reported as a limitation.</p></section>""")
    H.append(f"""<section class="flow">{mk('m5')}<h2>5.13 VanDrishti: the works portal</h2>
<div class="grid2" style="grid-template-columns:110px 1fr;align-items:center"><img src="img/logo.png" style="width:110px" alt="VanDrishti logo"><p><b>VanDrishti</b> (वनदृष्टि, "forest vision") brings the three maps into the approval of works. Its emblem shows the idea: an eye whose iris is a leaf, watched over by a satellite: the forest seen through remote sensing. The portal runs in any browser, on phone or computer, and keeps one shared register for the sub-division.</p></div>
<h3>The FRPIM check of a treatment KML</h3>
<p>When the RFO uploads a KML, KMZ or GeoJSON boundary, the portal unions its polygons, intersects them with every FRPIM block, and measures the area in each phase, need class, feasibility class and recommended treatment. It then gives a verdict:</p>
{table(["Verdict", "Rule (share of the KML area)"], [
        ['<span class="pill pg">Green</span>', "At least 50 % in Phase 1-2 and no more than 10 % on Protected or Excluded land"],
        ['<span class="pill pr">Red</span>', "More than 40 % on Protected or Excluded land; or more than 50 % in Phase 4-5; or more than 50 % outside the blocks or in another range"],
        ['<span class="pill pa">Amber</span>', "Everything in between: allowed, with written justification by the RFO and the ACF"]])}
<p>The portal also flags a difference of more than 10 % between the estimate area and the KML area, a treatment that differs from FRPIM's recommendation, and an SMC assessment that disagrees with the model.</p>
<h3>Workflow and accountability</h3>
<figure>{flow_portal()}<figcaption><b>Figure 5.4.</b> VanDrishti approval workflow. Each action is time-stamped with the officer's ID in the file movement.</figcaption></figure>
<ul><li><b>RFO</b> (one account per range) proposes, certifies five field conditions (boundary walked, area, no encroachment or FRA claim, protected land kept out, species suited) and records SMC suitability, works and water source; if the check is not Green, writes why the site is needed.</li>
<li><b>ACF</b> sees all four ranges in one command centre, reviews, may inspect, and either returns the work or sends it to the DCF; a deviation from FRPIM must be justified in writing.</li>
<li><b>DCF</b> approves, approves with a recorded deviation, returns to the ACF, or does not approve. The model never decides; the record shows when and why it was overridden.</li></ul>
<h3>Other functions</h3>
<p>A 3D view of every block (height = priority); a full map of all blocks with the works drawn on top and an enlarged map panel for each work; range desks with the beats holding most Phase 1-2 land; a register with filters and CSV export; and a downloadable report for each work.</p></section>""")
    # ---------------- VI results
    H.append(sect("VI", "Findings", "Results", "res") + f"""
{mk('r1')}<h2>6.1 Area statistics</h2>
<p class="tcap"><b>Table 6.1.</b> Sub-division 2 by priority class (gross block area; net plantable area for Phase 1-5).</p>
{table(["Class", "Blocks", "Gross ha", "Net plantable ha", "Share of gross"], [
        [f'<span class="sw" style="background:{PH[1][1]}"></span>Phase 1', "538", "4,167.6", "4,023.6", "10.8 %"], [f'<span class="sw" style="background:{PH[2][1]}"></span>Phase 2', "1,032", "8,362.0", "7,893.7", "21.6 %"],
        [f'<span class="sw" style="background:{PH[3][1]}"></span>Phase 3', "772", "5,907.9", "5,573.8", "15.3 %"], [f'<span class="sw" style="background:{PH[4][1]}"></span>Phase 4', "755", "5,638.6", "5,305.8", "14.6 %"],
        [f'<span class="sw" style="background:{PH[5][1]}"></span>Phase 5', "727", "5,545.5", "5,134.5", "14.3 %"], [f'<span class="sw" style="background:{PH[6][1]}"></span>Protected (C1)', "462", "3,976.0", "-", "10.3 %"],
        [f'<span class="sw" style="background:{PH[7][1]}"></span>Excluded (C2-C7)', "803", "5,091.2", "-", "13.2 %"]], (1, 2, 3, 4), ["Total", "5,089", "38,688.8", "27,931.4", "100 %"])}
<div class="box key"><p><b>Key result.</b> 11,917 ha of net plantable land (43 %) is in Phase 1-2. At an illustrative annual target of 1,000-1,500 ha for the sub-division, this is eight to twelve years of work on first-priority land alone.</p></div>
<figure class="hero3d"><img src="img/hero.png" alt="3D view of the priority map"><figcaption><b>Figure 6.0.</b> The priority map in 3D: every 10 ha block is a column whose height and colour give its priority (Phase 1 tallest, dark red; Protected green; Excluded flat). This view is also the start screen of VanDrishti.</figcaption></figure></section>
<section class="sec">{fig('map1.jpg', '6.1', 'Map 1. Restoration Need Index in five classes (quintiles of the plantable blocks). Dark red blocks combine low canopy, bare soil, declining greenness and erosion risk.', 'fullfig')}</section>""")
    H.append(f"""<section class="sec">{fig('map2.jpg', '6.2', 'Map 2. Restoration Feasibility Index in five classes. Blue blocks have the moisture, soil and terrain most favourable to seedling survival; brown blocks the least.', 'fullfig')}</section>
<section class="sec">{fig('map3.jpg', '6.3', 'Map 3. Restoration priority, Phase 1 to 5, with Protected dense forest (green) and Excluded land (grey). This is the map that orders the annual plan of operations.', 'fullfig')}</section>""")
    tot = [sum(r[1][i] for r in RANGES) for i in range(5)]
    H.append(f"""<section class="flow">{mk('r2')}<h2>6.2 Results by range</h2>
<p class="tcap"><b>Table 6.2.</b> Net plantable ha by phase (Phase 1-5) and gross ha of Protected and Excluded land, by range.</p>
{table(["Range", "Phase 1", "Phase 2", "Phase 3", "Phase 4", "Phase 5", "Protected", "Excluded", "Phase 1-2 share"],
        [[r[0]] + [f"{v:,.0f}" for v in r[1]] + [f"{r[2]:,.0f}", f"{r[3]:,.0f}", f"{100 * (r[1][0] + r[1][1]) / sum(r[1]):.0f} %"] for r in RANGES], tuple(range(1, 9)),
        ["Total"] + [f"{v:,.0f}" for v in tot] + ["3,976", "5,091", "43 %"])}
<figure>{bar_range_phase()}<figcaption><b>Figure 6.4.</b> Area of each range by priority class (thousand ha).</figcaption></figure>
<div class="grid2"><div class="box green"><p><b>RDF Khedbrahma</b> has the largest first-priority area (4,164 ha in Phase 1-2, 55 % of its plantable land) and the most robust priorities (89 % of its Phase 1-2 blocks stable). Digthali, Kheroj, Matoda and Dharoi beats hold most of it.</p></div>
<div class="box green"><p><b>Poshina</b> has 4,406 ha in Phase 1-2, mostly Phase 2. <b>RDF Poshina</b> spreads evenly over Phases 2-4. <b>Vadali</b> is mostly Phase 5 (47 %): its forests are less degraded, so protection and ANR suit it better than planting.</p></div></div>
<div class="grid4">{mapf('r_pos_p.jpg', '6.5a', 'Poshina', 82)}{mapf('r_rpo_p.jpg', '6.5b', 'RDF Poshina', 82)}{mapf('r_rkb_p.jpg', '6.5c', 'RDF Khedbrahma', 82)}{mapf('r_vad_p.jpg', '6.5d', 'Vadali', 82)}</div>{legend('p')}
<p class="small">Priority map of each range (other ranges dimmed). Need and feasibility maps of every range are in Appendix G.</p></section>""")
    H.append(f"""<section class="flow">{mk('r3')}<h2>6.3 Treatments, species and soil-moisture conservation</h2>
<figure>{bar_simple([("Blank-area plantation", 11947), ("SMC + drought-hardy planting", 10115), ("ANR + gap planting", 4932), ("Soil stabilisation first", 899), ("Hydro-compatible planting", 24), ("Fire protection first", 10), ("Clear invasives, then plant", 6)], "ha")}<figcaption><b>Figure 6.6.</b> Recommended treatment, net plantable ha (Sub-division 2).</figcaption></figure>
<p>Two treatments cover 79 % of the plantable land: blank-area plantation where canopy is below 10 %, and SMC with drought-hardy species where moisture is the limiting factor. SMC is required on 3,207 of the 5,089 blocks (63 %). The species group is medium (teak, dhavdo, timru, khakhro, neem, sadad) on 2,343 blocks and drought-hardy (khair, ber, desi babul, guggal, hingor) on 1,318.</p>
<div class="grid3">{mapf('L_G6.jpg', '6.7a', 'Recommended treatment (G6)', 88)}{mapf('L_G7.jpg', '6.7b', 'Species group (G7)', 88)}{mapf('L_G8.jpg', '6.7c', 'SMC required (G8)', 88)}</div>
{mk('r4')}<h2>6.4 Reliability of the priorities</h2>
<div class="grid2" style="align-items:start">{mapf('L_G5.jpg', '6.8', 'Reliability of Phase 1-2 priority (G5): share of 500 weight draws in which each block stays in Phase 1-2.', 200)}
<div><div class="kpis" style="grid-template-columns:1fr 1fr"><div class="kpi dark"><b>1,368</b><span>Phase 1-2 blocks robust (&gt; 80 %)</span></div><div class="kpi"><b>1,570</b><span>Phase 1-2 blocks in all</span></div><div class="kpi"><b>87 %</b><span>robust share</span></div><div class="kpi"><b>500</b><span>weight draws per block</span></div></div>
<p>Hypothesis H2 is supported: 87 % of the first-priority blocks keep their priority under wide changes of the weights. The marginal blocks lie on the boundaries between phases; the portal shows their reliability so that the ACF can ask for a field check before they enter an estimate.</p>
<h3>Indicator layers behind the maps</h3><p>Every one of the 22 indicators and their raw layers is mapped in the atlas (Sections A-G, 74 pages). A selection follows on the next page.</p></div></div></section>""")
    H.append(f"""<section class="flow"><h3>Selected indicator layers</h3><p class="small">Each layer is classed in quintiles of the blocks; the legends, values and data sources are on the corresponding atlas page (Volume II).</p><div class="grid3" style="row-gap:5mm">
{mapf('L_A1.jpg', '6.9a', 'Tree canopy cover (A1)', 102)}{mapf('L_B1.jpg', '6.9b', 'Bare soil index (B1)', 102)}{mapf('L_B3.jpg', '6.9c', 'Rainfall-corrected NDVI trend (B3)', 102)}
{mapf('L_C1.jpg', '6.9d', 'Topographic wetness (C1)', 102)}{mapf('L_D1.jpg', '6.9e', 'Slope (D1)', 102)}{mapf('L_F2.jpg', '6.9f', 'Population pressure (F2)', 102)}</div></section>""")
    wrows = [[w[0], w[1], w[2], f"{w[3]:.2f}", f"{w[4]:.1f} %", f"{w[5]:.1f} %", '<span class="pill pg">Green</span>' if (w[4] >= 50 and w[5] <= 10) else '<span class="pill pa">Amber</span>'] for w in WORKS]
    H.append(f"""<section class="flow">{mk('r5')}<h2>6.5 Validation</h2>
<h3>(a) Agreement with sites drawn by the range staff (2027-28 advance works)</h3>
<p>The boundaries of eight advance-work sites prepared by RDF Khedbrahma range for the 2027-28 planting season were entered in VanDrishti as KML files and checked against the FRPIM maps. This tests hypothesis H3: if the model is sound, the land the range has selected for planting should fall mainly in blocks the model ranks high.</p>
<p class="tcap"><b>Table 6.5.</b> 2027-28 advance-work sites, RDF Khedbrahma, against FRPIM v2.2.</p>
{table(["Work ID", "Site", "Beat", "KML ha", "Phase 1-2", "Prot./Excl.", "FRPIM check"], wrows, (3, 4, 5), ["Total / area-weighted", "8 sites", "5 beats", "187.82", "81.4 %", "1.3 %", "7 Green · 1 Amber · 0 Red"])}
<figure>{works_chart()}<figcaption><b>Figure 6.10.</b> Share of each site's area in Phase 1-2 (green: passes the Green rule; amber: review).</figcaption></figure>
<div class="box key"><p><b>Result.</b> 81.4 % of the 187.8 ha selected by the range lies in Phase 1-2, against 43 % for the plantable land as a whole: the range's selection and the model agree almost twice as often as a random choice of plantable land would. Seven of eight sites pass the Green rule, five of them with 95-99 % of their area in Phase 1-2; none is Red. The one Amber site (Dharoi Ha. 15) has 46 % in Phase 4-5 and is a candidate for boundary revision. All eight sites lie in the four beats that the model ranks highest in the range (Digthali, Kheroj, Matoda, Dharoi).</p></div>
<div class="box note"><p><b>A practical finding.</b> In all eight files the KML area exceeds the area written in the file name, by 5-41 % (e.g. Dharoi Ha. 15: 21.1 ha drawn; Bodiyan Talav Ha. 30: 38.3 ha drawn). VanDrishti flags this automatically; either the boundary includes land outside the estimate or the estimate understates the work.</p></div>
<h3>(b) Field accuracy assessment (stratified random sample, Khedbrahma)</h3>
<p>The 38 main plots and 14 reserves of Table 5.7 have been drawn by the seeded script, and the field kit has been prepared: GPS and KML files of the plot centres, a field manual and a blind data form. The accuracy estimates will be computed with the estimators of Section 5.12 when the field visits are complete, and reported with their confidence intervals.</p>
<p class="tcap"><b>Table 6.6.</b> Field accuracy of the FRPIM maps, Khedbrahma (to be completed from the field forms).</p>
{table(["Measure", "Estimate", "95 % CI", "n"], [
        ["Map 3 overall accuracy (exact phase)", '<span class="blank">pending</span>', '<span class="blank">–</span>', "38"],
        ["Map 3 agreement within one phase", '<span class="blank">pending</span>', '<span class="blank">–</span>', "38"],
        ["Accuracy of the Phase 1-2 decision", '<span class="blank">pending</span>', '<span class="blank">–</span>', "38"],
        ["Spearman ρ, RNI vs field need index", '<span class="blank">pending</span>', '<span class="blank">–</span>', "30"],
        ["Spearman ρ, RFI vs field feasibility index", '<span class="blank">pending</span>', '<span class="blank">–</span>', "30"],
        ["Canopy cover: model vs field (r, RMSE)", '<span class="blank">pending</span>', '<span class="blank">–</span>', "38"]], (3,))}
</section>""")
    H.append(f"""<section class="flow">{mk('r6')}<h2>6.6 VanDrishti in operation</h2>
<p>The portal was used in a mock drill with all six accounts and with the eight real KMLs of Table 6.5, which are held in the register as works of the RFO, RDF Khedbrahma. The screens below show the main steps.</p>
<div class="grid2" style="margin-top:3mm">{shotf('p_rangedesk.jpg', '6.12', 'Range desk of the RFO: the range in 3D, its key figures and the beats with most Phase 1-2 land.')}{shotf('p_new.jpg', '6.13', 'New proposal: the KML is checked on the three maps the moment it is uploaded.')}</div>
<div class="grid2" style="margin-top:4mm">{shotf('p_command.jpg', '6.14', 'ACF and DCF command centre: range cards, approval pipeline, range league and inbox.')}{shotf('p_work.jpg', '6.15', 'Work file at the DCF: decision tiles, justification by RFO and ACF, details and file movement.')}</div>
<div style="margin-top:4mm">{shotf('p_login.jpg', '6.11', 'Sign-in: the office is chosen first; for an RFO the four range tiles appear and the 3D field flies to the chosen range. Column height shows priority.', '1440/950')}</div></section>
<section class="flow"><div class="grid2" style="grid-template-columns:2.15fr 1fr;align-items:start">{shotf('p_panel.jpg', '6.16', 'Enlarged map panel: the work (white) on its range map with neighbouring works, opened by clicking any of the three small maps.', '1440/950')}{shotf('p_phone.jpg', '6.17', 'Phone view of the range desk.', '700/1100')}</div>
<div style="margin-top:5mm">{shotf('p_map2d.jpg', '6.18', 'Map view of all 5,089 blocks with range boundaries and the works drawn on top, coloured by stage.', '1440/950')}</div></section>""")
    # ---------------- VII discussion
    H.append(sect("VII", "Interpretation", "Discussion", "disc") + """
<h2>7.1 What the results mean</h2>
<p>The model separates the sub-division into a clear order of work. The 11,917 ha of Phase 1-2 combine low canopy, bare soil and declining greenness with sites where water and soil allow planting to survive. The concentration of first-priority land in RDF Khedbrahma and Poshina, and of Phase 5 in Vadali, matches the field understanding of these ranges: Vadali's forests are in better condition and need protection more than planting.</p>
<p>The evidence that the priorities are meaningful comes from two sources. First, the Monte Carlo test shows that 87 % of first-priority blocks remain so under wide changes of the weights, so the result does not hinge on one expert's choice of numbers. Second, the sites the range has prepared for 2027-28 lie 81 % in Phase 1-2, almost twice the 43 % expected if sites were chosen at random from the plantable land. Model and field experience point to the same land.</p>
<h2>7.2 Strengths</h2>
<ul><li><b>Transparent:</b> every number can be traced to a satellite layer, a weight and a formula; the worked example in Section 5.11 reproduces a block's priority by hand.</li>
<li><b>Safeguarded:</b> indicators that do not vary are removed, correlated pairs are merged, and the robustness of every priority is reported.</li>
<li><b>Actionable:</b> each block carries a treatment, species group and SMC need, not only a score.</li>
<li><b>Used, not filed:</b> VanDrishti puts the maps into the approval of works and records every deviation with reasons.</li>
<li><b>Low cost and transferable:</b> open data, free cloud computing and a browser portal; the scripts run for any area given a forest boundary.</li></ul>
<h2>7.3 Limitations and assumptions</h2>
<ul><li>SoilGrids is coarse (250 m) and soil depth is a terrain proxy; soil pits are recommended in Phase 1-2 blocks before estimates.</li>
<li>Classes are relative (quintiles within the sub-division): Phase 1 means "most urgent here", not an absolute degradation level.</li>
<li>Recently planted sites can appear bare in the satellite record; such blocks are flagged (G1) for field check.</li>
<li>Indicators with little variation in this landscape (texture, pH, fire frequency) received zero weight; this reflects the data, not their ecological importance.</li>
<li>The field accuracy sample (38 plots) gives a confidence interval of about ± 15 points on overall accuracy; a larger sample would narrow it.</li>
<li>The model does not see legal status, rights, encroachment or local demand; these remain with the RFO's certification and the officers' judgement.</li></ul></section>""")
    # ---------------- VIII conclusion
    H.append(sect("VIII", "Findings and the way forward", "Conclusion and Recommendations", "conc") + """
<h2>8.1 Conclusion</h2>
<p>The project shows that open satellite data, processed at the scale of a 10 ha block, can tell a forest division where restoration is most needed, where it is most likely to succeed, what treatment each site needs and in what order to work, and that this evidence can be built into the daily approval of works. All four hypotheses are supported by the evidence available: the indicators discriminate (H1), the priorities are robust (H2), they agree with field choices (H3), and the portal checks a KML in seconds while recording every decision (H4). The field accuracy assessment will add a design-based measure of map accuracy.</p>
<div class="box key"><p><b>In one line:</b> FRPIM, the Van Punarjeevan Atlas and VanDrishti turn restoration planning from a list of proposals into an evidence-based, accountable order of work: <b>right land, right treatment, right order.</b></p></div>
<h2>8.2 Recommendations</h2>
<ol><li><b>Adopt Map 3 for the 2027-28 Annual Plan of Operations</b> of the four ranges: draw plantation targets first from Phase 1-2 blocks with robust stability, ordered by RPS.</li>
<li><b>Route all restoration estimates through VanDrishti,</b> with the Green / Amber / Red check attached to every file; Amber and Red works proceed only with written justification by the RFO and the ACF.</li>
<li><b>Complete the field accuracy assessment</b> (38 plots, Khedbrahma) and publish the error matrix with confidence intervals; repeat it in one more range.</li>
<li><b>Fix boundary discipline:</b> estimate area should match the KML area within 10 %, as the portal already checks.</li>
<li><b>Scale up</b> to the whole of Sabarkantha Division (seven ranges; the scripts are ready) and then to other divisions, with the portal hosted on a departmental server by the IT cell.</li>
<li><b>Monitor outcomes:</b> re-run the model every two years and use the same indicators to measure survival and canopy gain on approved works.</li>
<li><b>Train field staff</b> in KML capture with GPS and in reading the three maps; the atlas serves as the training manual.</li></ol></section>""")
    # ---------------- IX references
    refs = [
        "Amatulli, G., Garcia Marquez, J., Sethi, T. et al. (2022). Hydrography90m: a new high-resolution global hydrographic dataset. <i>Earth System Science Data</i> 14, 4525-4550.",
        "Beven, K.J. &amp; Kirkby, M.J. (1979). A physically based, variable contributing area model of basin hydrology. <i>Hydrological Sciences Bulletin</i> 24(1), 43-69.",
        "Brown, C.F., Brumby, S.P., Guzder-Williams, B. et al. (2022). Dynamic World, near real-time global 10 m land use land cover mapping. <i>Scientific Data</i> 9, 251.",
        "Chazdon, R.L. &amp; Guariguata, M.R. (2016). Natural regeneration as a tool for large-scale forest restoration in the tropics: prospects and challenges. <i>Biotropica</i> 48(6), 716-730.",
        "Cohen, J. (1968). Weighted kappa: nominal scale agreement with provision for scaled disagreement or partial credit. <i>Psychological Bulletin</i> 70(4), 213-220.",
        "Congalton, R.G. (1991). A review of assessing the accuracy of classifications of remotely sensed data. <i>Remote Sensing of Environment</i> 37, 35-46.",
        "Evans, J. &amp; Geerken, R. (2004). Discrimination between climate and human-induced dryland degradation. <i>Journal of Arid Environments</i> 57, 535-554.",
        "Forest Survey of India (2021). <i>India State of Forest Report 2021.</i> FSI, Dehradun.",
        "Funk, C., Peterson, P., Landsfeld, M. et al. (2015). The climate hazards infrared precipitation with stations: a new environmental record for monitoring extremes. <i>Scientific Data</i> 2, 150066.",
        "Giglio, L., Boschetti, L., Roy, D.P., Humber, M.L. &amp; Justice, C.O. (2018). The Collection 6 MODIS burned area mapping algorithm and product. <i>Remote Sensing of Environment</i> 217, 72-85.",
        "Gorelick, N., Hancher, M., Dixon, M. et al. (2017). Google Earth Engine: planetary-scale geospatial analysis for everyone. <i>Remote Sensing of Environment</i> 202, 18-27.",
        "Hansen, M.C., Potapov, P.V., Moore, R. et al. (2013). High-resolution global maps of 21st-century forest cover change. <i>Science</i> 342, 850-853.",
        "Hawker, L., Uhe, P., Paulo, L. et al. (2022). A 30 m global map of elevation with forests and buildings removed. <i>Environmental Research Letters</i> 17, 024016.",
        "Herrick, J.E., Van Zee, J.W., McCord, S.E. et al. (2017). <i>Monitoring Manual for Grassland, Shrubland, and Savanna Ecosystems</i>, 2nd ed. USDA-ARS Jornada Experimental Range, Las Cruces.",
        "IUCN &amp; WRI (2014). <i>A guide to the Restoration Opportunities Assessment Methodology (ROAM).</i> IUCN, Gland.",
        "Jennings, S.B., Brown, N.D. &amp; Sheil, D. (1999). Assessing forest canopies and understorey illumination: canopy closure, canopy cover and other measures. <i>Forestry</i> 72(1), 59-74.",
        "Landis, J.R. &amp; Koch, G.G. (1977). The measurement of observer agreement for categorical data. <i>Biometrics</i> 33, 159-174.",
        "Malczewski, J. (1999). <i>GIS and Multicriteria Decision Analysis.</i> John Wiley &amp; Sons, New York.",
        "McCune, B. &amp; Keon, D. (2002). Equations for potential annual direct incident radiation and heat load. <i>Journal of Vegetation Science</i> 13, 603-606.",
        "Meijer, J.R., Huijbregts, M.A.J., Schotten, K.C.G.J. &amp; Schipper, A.M. (2018). Global patterns of current and future road infrastructure. <i>Environmental Research Letters</i> 13, 064006.",
        "Ministry of Environment, Forest and Climate Change (2014). <i>National Mission for a Green India: Mission Document.</i> Government of India, New Delhi.",
        "Mu, Q., Zhao, M. &amp; Running, S.W. (2011). Improvements to a MODIS global terrestrial evapotranspiration algorithm. <i>Remote Sensing of Environment</i> 115, 1781-1800.",
        "Nobre, A.D., Cuartas, L.A., Hodnett, M. et al. (2011). Height Above the Nearest Drainage: a hydrologically relevant new terrain model. <i>Journal of Hydrology</i> 404, 13-29.",
        "Olofsson, P., Foody, G.M., Herold, M. et al. (2014). Good practices for estimating area and assessing accuracy of land change. <i>Remote Sensing of Environment</i> 148, 42-57.",
        "Pasquarella, V.J., Brown, C.F., Czerwinski, W. &amp; Rucklidge, W.J. (2023). Comprehensive quality assessment of optical satellite imagery using weakly supervised video learning. <i>Proceedings of the IEEE/CVF CVPR Workshops</i>, 2125-2135.",
        "Pekel, J.-F., Cottam, A., Gorelick, N. &amp; Belward, A.S. (2016). High-resolution mapping of global surface water and its long-term changes. <i>Nature</i> 540, 418-422.",
        "Pettorelli, N., Vik, J.O., Mysterud, A. et al. (2005). Using the satellite-derived NDVI to assess ecological responses to environmental change. <i>Trends in Ecology &amp; Evolution</i> 20(9), 503-510.",
        "Poggio, L., de Sousa, L.M., Batjes, N.H. et al. (2021). SoilGrids 2.0: producing soil information for the globe with quantified spatial uncertainty. <i>SOIL</i> 7, 217-240.",
        "Renard, K.G., Foster, G.R., Weesies, G.A., McCool, D.K. &amp; Yoder, D.C. (1997). <i>Predicting Soil Erosion by Water: A Guide to Conservation Planning with the Revised Universal Soil Loss Equation (RUSLE).</i> USDA Agriculture Handbook 703.",
        "Rikimaru, A., Roy, P.S. &amp; Miyatake, S. (2002). Tropical forest cover density mapping. <i>Tropical Ecology</i> 43(1), 39-47.",
        "Saltelli, A., Ratto, M., Andres, T. et al. (2008). <i>Global Sensitivity Analysis: The Primer.</i> John Wiley &amp; Sons, Chichester.",
        "Santoro, M., Cartus, O., Carvalhais, N. et al. (2021). The global forest above-ground biomass pool for 2010 estimated from high-resolution satellite observations. <i>Earth System Science Data</i> 13, 3927-3950.",
        "Schiavina, M., Freire, S., Carioli, A. &amp; MacManus, K. (2023). <i>GHS-POP R2023A: GHS population grid multitemporal (1975-2030).</i> European Commission, Joint Research Centre.",
        "Schroeder, W., Oliva, P., Giglio, L. &amp; Csiszar, I.A. (2014). The new VIIRS 375 m active fire detection data product: algorithm description and initial assessment. <i>Remote Sensing of Environment</i> 143, 85-96.",
        "Stehman, S.V. (2014). Estimating area and map accuracy for stratified random sampling when the strata are different from the map classes. <i>International Journal of Remote Sensing</i> 35(13), 4923-4939.",
        "Strassburg, B.B.N., Iribarrem, A., Beyer, H.L. et al. (2020). Global priority areas for ecosystem restoration. <i>Nature</i> 586, 724-729.",
        "Tolan, J., Yang, H.-I., Nosarzewski, B. et al. (2024). Very high resolution canopy height maps from RGB imagery using self-supervised vision transformer and convolutional decoder trained on aerial lidar. <i>Remote Sensing of Environment</i> 300, 113888.",
        "UNEP-WCMC &amp; IUCN. <i>Protected Planet: The World Database on Protected Areas (WDPA).</i> Cambridge, UK.",
        "Yamazaki, D., Ikeshima, D., Sosa, J. et al. (2019). MERIT Hydro: a high-resolution global hydrography map based on latest topography dataset. <i>Water Resources Research</i> 55, 5053-5073.",
        "Zanaga, D., Van De Kerchove, R., Daems, D. et al. (2022). <i>ESA WorldCover 10 m 2021 v200.</i> Zenodo."]
    H.append(sect("IX", "Sources cited", "Reference List", "refs") + '<div class="refs">' + "".join(f"<p>{r}</p>" for r in refs) + "</div></section>")
    # ---------------- appendices
    H.append(f"""<section class="chap">{mk('app')}<div class="opener"><div class="num">A–G</div><div><div class="k">Supporting material</div><h1>Appendices</h1></div></div>
<h2>Appendix A. Indicator scores across the sub-division</h2>
<div class="grid2">{mapf('S1.jpg', 'A.1', 'Need indicators N1-N8 (0-1), with their final weights.', 86)}{mapf('S2.jpg', 'A.2', 'Feasibility indicators F1-F14 (0-1), with their final weights.', 86)}</div>
<h2>Appendix B. Field measurements per plot (accuracy assessment)</h2>
{table(["Measurement", "Method", "Used for"], [
        ["Canopy cover %", "20-point intercept on N, E, S, W lines (Jennings et al. 1999)", "Map 1 (N1, N5), Protected check"],
        ["Ground cover", "Same 20 points: bare soil, rock, litter, grass, shrub (Herrick et al. 2017)", "Map 1 (N2), Map 2 (S)"],
        ["Invasive shrubs", "Lantana / Prosopis within 1 m of each point", "Map 1 (N7)"],
        ["Erosion 0-4; fire, grazing, cutting 0-2", "Visual classes over the plot", "Map 1, Map 2 (R)"],
        ["Soil depth (cm)", "Crowbar to refusal at centre and 20 m N, E, S, W", "Map 2 (S, F5)"],
        ["Slope %, aspect, landform, texture", "Clinometer, compass, feel method", "Map 2 (M, S, T)"],
        ["Constraint %", "Share of water, drain, rock, built-up, crop", "Map 3 (Excluded check)"],
        ["Photos, GPS", "Four directions and vertical; GPS accuracy", "Audit trail"]])}
<p>Field need index FNI = 0.35 × canopy deficit + 0.20 × bare-soil share + 0.20 × erosion/4 + 0.10 × min(invasive % / 30, 1) + 0.15 × (fire + grazing + cutting)/6; field feasibility index FFI mirrors the RFI structure. Both formulas were fixed before the field visits.</p></section>
<section class="flow"><h2>Appendix C. Products and files</h2>
{table(["Product", "Content", "Format"], [
        ["FRPIM v2.2 scripts", "Run 1 (Earth Engine) and Run 2 (Earth Engine / Python port), validation sampling and analysis scripts", "JavaScript, Python"],
        ["Block table", "5,089 blocks × about 170 attributes (indicators, indices, classes, phase, treatment, reliability)", "GeoJSON, CSV"],
        ["Van Punarjeevan Restoration Atlas", "74 A3 pages in four parts: decision maps, range sheets, 47 layer maps, indicator summaries, methods", "PDF"],
        ["VanDrishti works portal", "KML check, RFO → ACF → DCF workflow, shared register, 3D and 2D maps, reports", "Web application"],
        ["Field validation kit", "38 + 14 plots with GPX/KML, field manual, blind data form, protocol (field visits in progress)", "GPX, KML, PDF, CSV, DOCX"]])}
<h2>Appendix D. VanDrishti accounts and roles (mock drill)</h2>
{table(["Office", "Account", "Role"], [["RFO, Poshina", "rfo.poshina", "Proposes and certifies works of the range"], ["RFO, RDF Poshina", "rfo.rdfposhina", "Proposes and certifies works of the range"],
        ["RFO, RDF Khedbrahma", "rfo.rdfkhedbrahma", "Proposes and certifies works of the range"], ["RFO, Vadali", "rfo.vadali", "Proposes and certifies works of the range"],
        ["ACF, Sub-division 2", "acf.subdivision2", "Scrutinises all four ranges"], ["DCF, Sabarkantha", "dcf.sabarkantha", "Final approval"]])}
<p class="small">Mock-drill accounts demonstrate the workflow; for production use, sign-in should be linked to departmental credentials.</p>
<h2>Appendix E. Abbreviations</h2>
{table(["Abbreviation", "Meaning"], [["ACF / DCF / RFO", "Assistant Conservator / Deputy Conservator / Range Forest Officer"], ["ANR", "Assisted natural regeneration"], ["BSI", "Bare Soil Index"],
        ["CAMPA", "Compensatory Afforestation Fund Management and Planning Authority"], ["CTI", "Compound topographic (wetness) index"], ["CV", "Coefficient of variation"],
        ["FRPIM", "Forest Restoration Priority and Intervention Model"], ["GEE", "Google Earth Engine"], ["HAND", "Height above nearest drainage"], ["KML / KMZ", "Keyhole Markup Language (zipped)"],
        ["NDVI", "Normalised Difference Vegetation Index"], ["RESTREND", "Residual trend of NDVI after rainfall"], ["RFI / RNI / RPS", "Feasibility index / Need index / Priority score"],
        ["RUSLE", "Revised Universal Soil Loss Equation"], ["SMC", "Soil-moisture conservation"]])}
</section>{portfolio()}""")
    return "".join(H)


def portfolio():
    names = [("pos", "Poshina", 0), ("rpo", "RDF Poshina", 1), ("rkb", "RDF Khedbrahma", 2), ("vad", "Vadali", 3)]
    out = []
    lay = [("A2", "Vegetation cover at peak greenness"), ("A4", "Biomass deficit"), ("A6", "Evergreen shrub invasion"), ("B2", "Erosion risk (RUSLE)"),
           ("B7", "Fire occurrence 2015-2025"), ("C3", "Climatic water balance"), ("D4", "Topographic position"), ("D5", "Height above nearest drainage"),
           ("E3", "Coarse fragments"), ("F1", "Distance to settlements"), ("F4", "Distance to dense forest"), ("G10", "Protected and Excluded land"),
           ("A3", "Current greenness (NDVI)"), ("A5", "Open grass and bare land"), ("B4", "Area with declining greenness"), ("B6", "Tree cover in 2000"),
           ("D2", "Heat load (aspect)"), ("D7", "Rockiness"), ("E1", "Soil clay content"), ("G11", "Grassland option and recent plantation"),
           ("G1", "Moisture group score M"), ("G2", "Soil group score S"), ("G3", "Terrain group score T"), ("G4", "Risk group score R")]
    for pgi in range(2):
        part = lay[pgi * 12:(pgi + 1) * 12]
        head = (mk("appf") + '<h2 style="margin-top:0">Appendix G. Map portfolio</h2><div class="rowh"><h3>G.0 · More indicator layers</h3><div class="bar"></div></div>'
                '<p class="small">Twenty-four further layers of the 47 in the atlas (Volume II), each in quintile classes.</p>') if pgi == 0 else '<div class="rowh"><h3>G.0 · More indicator layers (continued)</h3><div class="bar"></div></div>'
        out.insert(pgi, f'<section class="sec">{head}<div class="grid4" style="row-gap:3mm">' +
                   "".join(mapf(f"L_{c}.jpg", f"G.{5 + pgi * 12 + j}", f"{t} ({c})", 64 if pgi == 0 else 68) for j, (c, t) in enumerate(part)) + "</div></section>")
    for n0, (k, nm, ri) in enumerate(names, start=1):
        r = RANGES[ri]
        p12 = r[1][0] + r[1][1]
        head = ""
        facts = (f'<div class="kpis" style="grid-template-columns:repeat(4,1fr);margin:4px 0 8px"><div class="kpi"><b>{r[4]:,}</b><span>blocks of 10 ha</span></div>'
                 f'<div class="kpi"><b>{r[5]:,.0f} ha</b><span>forest area</span></div><div class="kpi"><b>{sum(r[1]):,.0f} ha</b><span>net plantable</span></div>'
                 f'<div class="kpi dark"><b>{p12:,.0f} ha</b><span>in Phase 1-2</span></div></div>')
        out.append(f'<section class="sec">{head}<div class="rowh"><h3>G.{n0} · {nm}</h3><div class="bar"></div></div>{facts}<div class="grid3">'
                   f'{mapf(f"r_{k}_n.jpg", f"G.{n0}a", "Restoration need (Map 1)", 186)}{mapf(f"r_{k}_f.jpg", f"G.{n0}b", "Feasibility (Map 2)", 186)}{mapf(f"r_{k}_p.jpg", f"G.{n0}c", "Priority phase (Map 3)", 186)}</div>'
                   f'<div class="grid3" style="margin-top:2mm">{legend("n")}{legend("f")}{legend("p")}</div></section>')
    out.insert(0, f"""<section class="chap">{mk('appg')}<div class="opener"><div class="num" style="font-size:34pt">F</div><div><div class="k">Appendix F · submitted with this report</div><h1>Volume II: Van Punarjeevan Restoration Atlas</h1></div></div>
<p class="lead">This report (Volume I) is accompanied by the Van Punarjeevan Restoration Atlas (Volume II): 74 A3 pages in four parts that show every map behind the decisions, with legends, hectares by class, range comparisons and data sources on each page.</p>
<div class="vol">{"".join(f'<figure><img src="img/atlas_cover{k}.jpg" alt="Atlas part {k} cover"><figcaption style="text-align:center"><b>Part {k}</b></figcaption></figure>' for k in range(1, 5))}</div>
{table(["Part", "Contents", "Pages"], [["1 · Results and range maps", "Maps 1-3 for the sub-division; need, feasibility and priority for each range; beats with most Phase 1-2 land", "18"],
        ["2 · Vegetation, degradation and moisture", "Sections A-C: canopy, cover, biomass, shrub invasion, bare soil, erosion, NDVI trend, fire, wetness, water balance", "24"],
        ["3 · Terrain, soil and pressure", "Sections D-F: slope, aspect, curvature, landscape position, soil depth proxy, SoilGrids soil, settlements, population, roads", "22"],
        ["4 · Model outputs, scores and methods", "Section G: group scores, reliability, treatment, species, SMC, constraints; indicator scores; methods", "16"]], (2,))}
<div class="grid3" style="margin:4mm 0">{mapf('map1.jpg', 'F.1', 'Sample atlas page: Map 1 with legend, hectares by class and range comparison.', 84)}{mapf('range_rkb.jpg', 'F.2', 'Sample range sheet: RDF Khedbrahma priority with its leading beats.', 84)}{mapf('S1.jpg', 'F.3', 'Sample summary page: the eight need indicators.', 84)}</div>
<div class="box green"><p><b>Suggested submission set.</b> Volume I (this report, A4, bound) together with Volume II (atlas, A3, four parts, printed in colour) and the VanDrishti portal shown live. Each figure in this report points to the atlas page where the same map is shown at full size.</p></div>
</section>""")

    return "".join(out)


def cover():
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Sora; src: url('fonts/Sora_800ExtraBold.ttf'); font-weight: 800; }}
@font-face {{ font-family: Sora; src: url('fonts/Sora_600SemiBold.ttf'); font-weight: 600; }}
@font-face {{ font-family: Inter; src: url('fonts/Inter_500Medium.ttf'); font-weight: 500; }}
@font-face {{ font-family: Inter; src: url('fonts/Inter_700Bold.ttf'); font-weight: 700; }}
@page {{ size: A4; margin: 0; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; }}
.c {{ width: 210mm; height: 297mm; position: relative; overflow: hidden; color: #fff; font-family: Inter;
  background: radial-gradient(120mm 95mm at 78% 58%, rgba(60,150,100,.22), transparent 70%),
              radial-gradient(110mm 90mm at 12% 88%, rgba(155,227,182,.08), transparent 70%),
              linear-gradient(168deg, #020f09 0%, #05231a 38%, #0a3a27 72%, #0f4a31 100%); }}
.grid {{ position: absolute; inset: 0; opacity: .07;
  background-image: linear-gradient(rgba(255,255,255,1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,1) 1px, transparent 1px);
  background-size: 9mm 9mm; -webkit-mask-image: linear-gradient(180deg, transparent 30%, #000 60%, transparent 95%); }}
.hero {{ position: absolute; left: 52mm; width: 168mm; top: 104mm; }}
.hero img {{ width: 100%; display: block; filter: drop-shadow(0 6mm 8mm rgba(0,0,0,.45)); }}
.top {{ position: absolute; left: 16mm; right: 16mm; top: 14mm; display: flex; justify-content: space-between; align-items: flex-start; }}
.k {{ font-size: 8pt; letter-spacing: .16em; text-transform: uppercase; color: #f6c46a; font-weight: 700; }}
.k2 {{ font-size: 7.5pt; letter-spacing: .12em; text-transform: uppercase; color: #cfe2d6; margin-top: 3px; }}
.badge {{ width: 30mm; height: 30mm; border-radius: 50%; background: #fff; display: grid; place-items: center; box-shadow: 0 0 0 1.2mm rgba(246,196,106,.9), 0 6mm 14mm rgba(0,0,0,.45); }}
.badge img {{ width: 26mm; }}
.t {{ position: absolute; left: 16mm; right: 16mm; top: 42mm; }}
.t .lbl {{ font-size: 8.5pt; color: #f6c46a; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }}
.t h1 {{ font-family: Sora; font-weight: 800; font-size: 29pt; line-height: 1.06; margin: 4mm 0 0; letter-spacing: -.02em; }}
.t h1 span {{ color: #9be3b6; }}
.t p {{ font-size: 10.3pt; color: #cfe2d6; margin: 4mm 0 0; max-width: 150mm; line-height: 1.5; }}
.chips {{ display: flex; gap: 2.5mm; margin-top: 5mm; flex-wrap: wrap; }}
.chips span {{ font-size: 8pt; font-weight: 700; border: 1px solid rgba(255,255,255,.28); border-radius: 99px; padding: 1.2mm 3.5mm; background: rgba(0,0,0,.22); }}
.print {{ position: absolute; left: 13mm; top: 118mm; width: 54mm; padding: 2.6mm 2.6mm 9mm; background: #fbfbf7; transform: rotate(-5deg);
  box-shadow: 0 1.5mm 2mm rgba(0,0,0,.35), 0 9mm 18mm rgba(0,0,0,.55); border-radius: .8mm; }}
.print .ph {{ position: relative; background: #eef1ec; height: 112mm; display: grid; place-items: center; overflow: hidden; }}
.print .ph img {{ height: 108mm; width: auto; display: block; }}
.print .ph::after {{ content: ""; position: absolute; inset: 0; background: linear-gradient(125deg, rgba(255,255,255,.38) 0%, rgba(255,255,255,0) 32%, rgba(0,0,0,0) 62%, rgba(0,0,0,.14) 100%); }}
.print .cap {{ position: absolute; left: 0; right: 0; bottom: 2.4mm; text-align: center; font: 700 7.5pt Inter; color: #0f3d2a; letter-spacing: .04em; }}
.tape {{ position: absolute; width: 18mm; height: 6mm; background: rgba(246,196,106,.55); top: -3mm; left: 18mm; transform: rotate(3deg); }}
svg.link {{ position: absolute; inset: 0; width: 210mm; height: 297mm; }}
.note {{ position: absolute; left: 92mm; top: 244mm; font: 600 8pt Inter; color: #f6c46a; letter-spacing: .03em; }}
.note small {{ display: block; color: #cfe2d6; font-weight: 500; margin-top: 1mm; }}
.bot {{ position: absolute; left: 0; right: 0; bottom: 0; padding: 9mm 16mm 9mm; background: linear-gradient(0deg, rgba(2,14,9,.97), rgba(2,14,9,.82) 62%, transparent);
  display: grid; grid-template-columns: 1fr auto; gap: 8mm; align-items: end; }}
.bot .tag {{ font-family: Sora; font-weight: 600; font-size: 13pt; color: #f6c46a; }}
.bot .by {{ font-size: 9pt; color: #e6f0ea; margin-top: 2mm; line-height: 1.5; }} .bot .by b {{ font-family: Sora; font-size: 11pt; color: #fff; }}
.bot .r {{ text-align: right; font-size: 8.5pt; color: #cfe2d6; line-height: 1.6; }}
.bot .r b {{ color: #fff; font-family: Sora; font-size: 9.5pt; }}
</style></head><body><div class="c">
<div class="grid"></div>
<div class="hero"><img src="img/hero.png" alt=""></div>
<svg class="link" viewBox="0 0 210 297" preserveAspectRatio="none">
  <defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#f6c46a"/></marker></defs>
  <path d="M66 124 C 92 120, 112 128, 128 142" fill="none" stroke="#f6c46a" stroke-width=".45" stroke-dasharray="1.6 1.4" marker-end="url(#a)"/>
  <path d="M70 226 C 98 222, 118 212, 136 200" fill="none" stroke="#f6c46a" stroke-width=".45" stroke-dasharray="1.6 1.4" marker-end="url(#a)"/>
</svg>
<div class="print"><div class="tape"></div><div class="ph"><img src="img/mo_M3.jpg" alt="2D priority map"></div><div class="cap">2D BLOCK MAP · MAP 3</div></div>
<div class="note">Each 10 ha block rises as a column<small>2D priority map → 3D field: column height = priority</small></div>
<div class="top"><div><div class="k">Project Report · Volume I</div><div class="k2">Gujarat Forest Department · Sabarkantha Forest Division, Himatnagar</div></div><div class="badge"><img src="img/logo.png" alt="VanDrishti"></div></div>
<div class="t"><div class="lbl">Sub-division 2 · Poshina · RDF Poshina · RDF Khedbrahma · Vadali</div>
<h1>Satellite-Guided<br>Forest Restoration <span>Planning</span></h1>
<p>FRPIM v2.2 model · Van Punarjeevan Restoration Atlas · VanDrishti works portal: a block-level decision-support system ranking 38,689 ha of forest by restoration need, feasibility and priority.</p>
<div class="chips"><span>5,089 blocks of 10 ha</span><span>22 satellite indicators</span><span>11,917 ha first priority</span><span>RFO → ACF → DCF</span></div></div>
<div class="bot"><div><div class="tag">Right land. Right treatment. Right order.</div><div class="by"><b>Kathan H. Patel</b><br>Assistant Conservator of Forests (Trainee) · CASFOS, Coimbatore</div></div>
<div class="r"><b>November 2026</b><br>With Volume II: Van Punarjeevan<br>Restoration Atlas (74 A3 pages)</div></div>
</div></body></html>"""


def main():
    (WORK / "cover.html").write_text(cover(), encoding="utf-8")
    html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Satellite-Guided Forest Restoration Planning</title><style>{CSS}</style></head><body>{body()}</body></html>'
    (WORK / "body.html").write_text(html, encoding="utf-8")
    print("written", len(html))


if __name__ == "__main__":
    main()
