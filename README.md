# Directionless60

A custom 57-key mechanical keyboard with no arrow keys

![Directionless60](docs/keyboard_top.png)

### Features
- 57 key layout, copying a 60% without arrow keys
- O-ring mount
- Small area on righthand lower side of case to add whatever design or flair you'd like
- QMK/VIA

### Assembly
1. Solder the 57 diodes on the back and cathode goes on the pad nearer the space-bar edge.
2. Solder the 57 hotswap sockets.
3. Solder the RP2040-Zero to the back, bottom-right, with its components facing away from the PCB and USB-C toward the right edge.
4. Flash the firmware and test every key with tweezers.
5. Fit the stabilizers, then the plate, then the switches.

## Firmware (`firmware/`)

- `firmware/build/directionless60.uf2` is ready to flash, and has **VIA enabled**. Hold **BOOT** on the RP2040-Zero, plug it in, and drag the file onto the `RPI-RP2` drive.
  - After that, you can also enter the bootloader by holding the top-left key while plugging in.
- To rebuild it, copy `firmware/qmk/directionless60` into `qmk_firmware/keyboards/`, then run `qmk compile -kb directionless60 -km via`.
  - Use `-km default` for a plain build without VIA.

### Remapping with VIA
1. Open [usevia.app](https://usevia.app) in Chrome or Edge.
2. Open **Settings** and turn on **Show Design tab**.
3. In the **Design** tab, load `firmware/via/directionless60.via.json`. This tells VIA where every key is, which it needs because the keyboard isn't in VIA's built-in list.
4. Click **Authorize device** and pick Directionless60. You can now remap any key on 4 layers, live, with no reflashing. Changes are saved on the keyboard.

`firmware/make_via.py` regenerates the VIA keymap and the VIA definition from the default keymap and the layout.

## Bill of materials

| Part | Qty |
|---|---|
| PCB | 1 |
| Waveshare RP2040-Zero | 1 |
| Kailh MX hotswap sockets | 57 |
| 1N4148W SOD-123 diodes | 57 (+ spares) |
| MX-style switches | 57 |
| Keycaps (2u, 1.5u ×2, 1.75u, 2.25u ×2, 2.75u, 1.25u ×3, 6.25u, rest 1u) | 1 set |
| PCB-mount stabilizers | 4 × 2u + 1 × 6.25u |
| 3D-printed plate + case | 1 each |
| 3 mm O-ring cord, rubber feet, USB-C data cable | |