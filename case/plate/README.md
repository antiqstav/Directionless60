# Switch plate (3D printed)

| File | What it is |
|---|---|
| `plate.stl` | the full plate, 285.75 × 97.5 × 4.5 mm, same outline and key positions as the PCB |
| `plate_left_half.stl` + `plate_right_half.stl` | **the same plate split in two** (152 × 97.5 and 148 × 97.5 mm). Both fit a Prusa MK4 bed **together in one print** |
| `fit_test_coupon.stl` | a small 95 × 40 mm test piece: one 2u key with stabilizer cutouts, three 1u cutouts, and the badge pocket |
| `*_preview.png` | top view and underside view |
| `../make_plate.py` | regenerates both (`<KiCad>/bin/python.exe make_plate.py --cut 14.05`) |

## Design
- **Top skin 1.5 mm**: this is the thickness MX switch clips are made for. Switch cutouts are **14.05 mm** square (spec is 14.0; printed holes usually come out slightly small).
- **Ribs 3.0 mm** underneath: they fill the space between the plate and the PCB, which makes a printed plate stiff like a metal one. They stop 0.5 mm above the PCB, so they never touch it.
- The area under each switch is opened to 15.0 × 15.6 mm, so the clips have room to snap in.
- **Stabilizers**: there are through-cutouts for PCB-mount stabs on Delete, Enter, both Shifts and Space, with a roomier pocket in the rib layer for the housings. These are **clearance sizes, not the exact Cherry spec cutout**. That's why the test coupon exists.
- **Badge pocket**: 88.3 × 20.3 × 2.0 mm, in the empty area right of the space bar. An optional 88 × 20 × 2.0 mm badge or logo insert drops in **flush** with the plate. Leave it empty if you like.
  - Why it is in the plate: with a one-piece case, the PCB and plate drop in from the top, so the empty deck area *is* the plate.
- The edges are flat and full height (4.5 mm). The O-ring will sit in a groove in the **case** wall and press against this edge.

## Cheapest option: split plate on the Prusa MK4 (PLA), about $3.60
- The seam steps along the gaps between keys, so it never cuts a switch or stabilizer cutout. Under the space bar it runs between the switch and the stabilizers. Once the keycaps are on, it's hidden.
  - `plate_split_preview.png` shows the halves in blue and orange.
- The halves are **0.2 mm apart** by design, so they sit side by side without binding.
- **No glue needed.** Every switch clips into the plate and solders to the PCB, so once the switches are in, the PCB locks both halves together. If you want, put a few dots of CA glue along the seam's top edge before fitting the switches.
- **PrusaSlicer:**
  1. Load both halves and press **Arrange (A)**. They fit stacked on one bed.
  2. Use **PLA** (matte hides the seam best), 0.15 or 0.2 mm layers, **3 perimeters**, 40% gyroid infill or 100%, no supports. Print them **as loaded, ribs on the bed**.
  3. Use a smooth PEI sheet and make sure the first layer is dialled in, so both halves come out perfectly flat.
- **Why PLA:** it's stiffer than PETG, so the typing feels firmer and more like a metal plate, and it prints flat. Don't leave the keyboard in a hot car, because PLA softens at about 55 °C.
- **Print the fit-test coupon on the MK4 too** (about $0.50). Hole sizes vary a little between printers, so test on the one you'll use for the plate.

## Premium option: Markforged X7, Onyx
- **Onyx** (nylon with chopped carbon fibre) is the best choice: it's stiff, holds its dimensions, warps very little and has a smooth matte black finish. Approximate cost at $0.50/cm³:
  - plate: about 58 cm³, so **about $29 at most** (the slicer's infill usually makes it less)
  - coupon: about 8.5 cm³, so **about $4**
- The plate **doesn't fit the Prusa MK4** (250 mm bed). It also doesn't fit the HT90: its diagonal is 302 mm, and the HT90 bed is 300 mm round.
- Cheaper alternative: **ASA on the Stratasys F370**. It's a little less stiff, but fine.

## Print settings (Eiger)
- Orientation: **as exported, top face up, ribs on the bed.** The badge pocket and the clip faces then print cleanly. Don't flip it.
- Units: mm. Scale: 100%.
- Layer height 0.1 mm for a finer top surface, or the default 0.125 mm.
- Infill: **Solid**, or Triangular with 4+ walls. The parts are thin, so they end up almost solid either way.
- No fibre reinforcement is needed.

## Do this first: print the coupon
Print `fit_test_coupon.stl` and check:
1. **Switch fit.** The three 1u holes are, left to right, **13.95 / 14.05 / 14.15 mm**. The 2u hole is 14.05 mm. A switch should snap in with a click and not rattle.
   - If 14.05 mm is too tight or too loose, tell me the size that felt best and I'll regenerate the plate (`--cut`).
2. **Stabilizer.** Put a PCB-mount stab and a 2u switch in, and check that the stab housings pass through without rubbing.
   - It's only a partial check without the PCB, but it catches a cutout that's too small.
3. **Badge (optional).** If you make an 88 × 20 × 2.0 mm badge insert, check that it drops into the pocket flush.

Once all three are good, print `plate.stl`.
