"""Build JLCPCB BOM + CPL (back-side assembly) and zip the Gerbers."""
import csv, os, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
FAB = os.path.join(HERE, "fab")
OX, OY, BH = 20.0, 20.0, 97.5
rows = list(csv.DictReader(open(os.path.join(FAB, "kicad_pos_bottom.csv"))))
parts = {
    "D":  ("1N4148W", "SOD-123", "C81598", 90),
    "HS": ("Kailh MX hotswap socket (CPG151101S11)", "Kailh_MX_Hotswap", "C2803348", 0),
}
cpl, groups = [], {}
for r in rows:
    pre = "HS" if r["Ref"].startswith("HS") else "D"
    comment, fp, lcsc, rot = parts[pre]
    x = float(r["PosX"]) - OX
    y = float(r["PosY"]) + OY + BH          # bottom-left origin, y up
    cpl.append([r["Ref"], f"{x:.3f}mm", f"{y:.3f}mm", "Bottom", rot])
    groups.setdefault(pre, []).append(r["Ref"])
with open(os.path.join(FAB, "jlc_cpl.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]); w.writerows(cpl)
with open(os.path.join(FAB, "jlc_bom.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Qty"])
    for pre, refs in groups.items():
        c, fp, l, _ = parts[pre]
        w.writerow([c, ",".join(refs), fp, l, len(refs)])
z = os.path.join(FAB, "directionless60_gerbers_jlcpcb.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for n in sorted(os.listdir(os.path.join(FAB, "gerbers"))):
        zf.write(os.path.join(FAB, "gerbers", n), n)
print("cpl", len(cpl), {k: len(v) for k, v in groups.items()}, "->", z)
