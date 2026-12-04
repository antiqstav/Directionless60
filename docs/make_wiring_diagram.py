"""Draws docs/wiring.svg (key matrix + RP2040-Zero pins) from hardware/board_meta.json."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
meta = json.load(open(os.path.join(HERE, "..", "hardware", "board_meta.json")))
rows, cols = meta["row_pins"], meta["col_pins"]
S = 3.2                                   # px per mm
U = 19.05
PAD, TOP = 30, 60
W = int(15 * U * S + 2 * PAD)
H_KEYS = 5 * U * S
ROW_FILL = ["#fde2e4", "#e2ece9", "#dfe7fd", "#fff1c1", "#e8dff5"]

o = []
add = o.append
add(f'<text x="{PAD}" y="32" font-size="22" font-weight="bold">Directionless60: key matrix (5 rows x 14 cols, COL2ROW)</text>')
for k in meta["keys"]:
    w = k["w"] * U * S
    x = PAD + k["x"] * S - w / 2
    y = TOP + k["y"] * S - U * S / 2
    add(f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{w - 4:.1f}" height="{U * S - 4:.1f}" rx="6" '
        f'fill="{ROW_FILL[k["row"]]}" stroke="#555"/>')
    cx = x + w / 2
    label = k["label"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    add(f'<text x="{cx:.1f}" y="{y + 24:.1f}" font-size="15" text-anchor="middle" font-weight="bold">{label}</text>')
    add(f'<text x="{cx:.1f}" y="{y + 42:.1f}" font-size="11" text-anchor="middle" fill="#333">'
        f'R{k["row"]} C{k["col"]}</text>')
    add(f'<text x="{cx:.1f}" y="{y + 54:.1f}" font-size="9" text-anchor="middle" fill="#777">'
        f'{rows[k["row"]]}/{cols[k["col"]]}</text>')

# pin tables
y0 = TOP + H_KEYS + 40
add(f'<text x="{PAD}" y="{y0}" font-size="16" font-weight="bold">Rows (diode cathodes, inputs)</text>')
for r, p in enumerate(rows):
    add(f'<rect x="{PAD + r * 90}" y="{y0 + 10}" width="84" height="26" rx="4" fill="{ROW_FILL[r]}" stroke="#555"/>')
    add(f'<text x="{PAD + r * 90 + 42}" y="{y0 + 28}" font-size="13" text-anchor="middle">R{r} = {p}</text>')
x1 = PAD + 480
add(f'<text x="{x1}" y="{y0}" font-size="16" font-weight="bold">Columns (switch pin 1, outputs)</text>')
for c, p in enumerate(cols):
    xx, yy = x1 + (c % 7) * 62, y0 + 10 + (c // 7) * 32
    add(f'<rect x="{xx}" y="{yy}" width="58" height="26" rx="4" fill="#f4f4f4" stroke="#555"/>')
    add(f'<text x="{xx + 29}" y="{yy + 18}" font-size="12" text-anchor="middle">C{c}={p}</text>')

# one cell of the matrix
y2 = y0 + 100
add(f'<text x="{PAD}" y="{y2}" font-size="16" font-weight="bold">Every key</text>')
yy = y2 + 40
add(f'<text x="{PAD}" y="{yy + 5}" font-size="13">COLUMN pin</text>')
add(f'<line x1="{PAD + 85}" y1="{yy}" x2="{PAD + 140}" y2="{yy}" stroke="#000" stroke-width="2"/>')
add(f'<text x="{PAD + 147}" y="{yy + 5}" font-size="13">switch (via hotswap socket)</text>')
add(f'<line x1="{PAD + 320}" y1="{yy}" x2="{PAD + 370}" y2="{yy}" stroke="#000" stroke-width="2"/>')
add(f'<polygon points="{PAD + 370},{yy - 9} {PAD + 370},{yy + 9} {PAD + 388},{yy}" fill="#000"/>')
add(f'<line x1="{PAD + 389}" y1="{yy - 9}" x2="{PAD + 389}" y2="{yy + 9}" stroke="#000" stroke-width="3"/>')
add(f'<line x1="{PAD + 389}" y1="{yy}" x2="{PAD + 440}" y2="{yy}" stroke="#000" stroke-width="2"/>')
add(f'<text x="{PAD + 447}" y="{yy + 5}" font-size="13">ROW pin</text>')
add(f'<text x="{PAD + 360}" y="{yy + 28}" font-size="11" fill="#555">1N4148W, band (cathode) on the row side</text>')
add(f'<text x="{PAD}" y="{yy + 60}" font-size="12" fill="#555">RP2040-Zero 5V / GND / 3V3 unused: the module is powered by its own USB-C. '
    f'Pins used: GP0-GP15, GP26-GP28.</text>')

H = int(yy + 80)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="Segoe UI, Helvetica, Arial, sans-serif"><rect width="100%" height="100%" fill="white"/>'
       + "".join(o) + "</svg>")
open(os.path.join(HERE, "wiring.svg"), "w", encoding="utf-8").write(svg)
print("wrote docs/wiring.svg", W, H)
