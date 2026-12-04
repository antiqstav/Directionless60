"""
Generates the VIA pieces from the default keymap, the KLE layout and board_meta.json:
  qmk/directionless60/keymaps/via/keymap.json   QMK keymap with VIA enabled (4 layers)
  via/directionless60.via.json                  VIA definition to load on usevia.app

  "<KiCad>/bin/python.exe" make_via.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(HERE, "qmk", "directionless60")
ROOT = os.path.join(HERE, "..")

info = json.load(open(os.path.join(KB, "keyboard.json")))
default = json.load(open(os.path.join(KB, "keymaps", "default", "keymap.json")))
meta = json.load(open(os.path.join(ROOT, "hardware", "board_meta.json")))
kle = json.load(open(os.path.join(ROOT, "layout", "directionless60-kle.json")))

# --- QMK keymap: base layer + 3 empty layers for VIA to edit
base = default["layers"][0]
via_km = {
    "keyboard": default["keyboard"],
    "keymap": "via",
    "layout": default["layout"],
    "config": {"features": {"via": True}},
    "layers": [base] + [["KC_TRNS"] * len(base) for _ in range(3)],
}
os.makedirs(os.path.join(KB, "keymaps", "via"), exist_ok=True)
json.dump(via_km, open(os.path.join(KB, "keymaps", "via", "keymap.json"), "w"), indent=2)

# --- VIA definition: the KLE layout with every legend replaced by "row,col"
keys = iter(meta["keys"])
layout = []
for row in kle:
    out = []
    for item in row:
        if isinstance(item, dict):
            out.append({k: v for k, v in item.items() if k != "a"})
        else:
            k = next(keys)
            out.append(f'{k["row"]},{k["col"]}')
    layout.append(out)
assert next(keys, None) is None, "KLE and board_meta key counts differ"

rows, cols = len(info["matrix_pins"]["rows"]), len(info["matrix_pins"]["cols"])
via_def = {
    "name": info["keyboard_name"],
    "vendorId": info["usb"]["vid"],
    "productId": info["usb"]["pid"],
    "matrix": {"rows": rows, "cols": cols},
    "keycodes": [],
    "menus": [],
    "layouts": {"keymap": layout},
}
os.makedirs(os.path.join(HERE, "via"), exist_ok=True)
json.dump(via_def, open(os.path.join(HERE, "via", "directionless60.via.json"), "w"), indent=2)
print(f"via keymap: {len(via_km['layers'])} layers x {len(base)} keys; definition {rows}x{cols}")
