# Self-watering pot

A parametric two-part self-watering pot for FDM printers, tuned on a Bambu Lab A1. The pot twists
into a saucer that is also its water reservoir. A soil-filled foot stands in the water and wicks it
up into the soil (capillary action, not evaporation), while a funnel keeps the main soil mass above
the water and in air. Water goes in through a small hole hidden in one corner of the pot. The rim
carries four dovetail sockets for add-ons.

![Rendered preview](docs/preview-gem.png)

The outer form is an eight-sided prism that twists 60 degrees from the saucer's foot up to the rim,
with a round waist where the two parts meet. Everything is modelled in CadQuery from `params.py`, so
every dimension can be changed and rebuilt.

| | |
|---|---|
| Size | 93.6 mm tall, 81.3 mm across the corners |
| Soil | about 178 mL |
| Water | about 41 mL up to the MAX bead |
| Filament | about 149 g of PLA for everything, 5 h 02 at normal speed (Studio 2.9.1, A1) |

## Ready-to-print files

`releases/v3-gem/` holds the current model; `releases/v1-smooth/` keeps the first, smooth-walled
version (same lock and sockets, an external fill spout).

| File | What |
|---|---|
| `self-watering-pot.3mf` | Bambu Studio project, one plate per print: 1 pot, 2 saucer, 3 cap and accessories |
| `self-watering-pot-one-plate.3mf` | every part on one plate |
| `fit-coupons.3mf` | lock rings and one rim socket with a key, to check the fit before the full print |
| `*.step`, `*.stl` | every part on its own, in print orientation |

Do not rotate the parts: each one is modelled in the orientation it prints without supports.

## Print settings

Already set in the projects: A1 0.4 nozzle, `0.20mm Standard @BBL A1`, Generic PLA, 5 walls, 5 top
and 8 bottom layers (both floors and the saucer wall print solid), 15 % infill, seam at the back,
5 mm outer brim, no supports, Textured PEI. The reasons are in `bambu.py`.

The bed is set to 75 °C on the textured plate for adhesion, which is above the 55 to 65 °C most PLA
labels give. If your first layer spreads (elephant's foot) and the pot gets tight in the saucer,
lower it in Studio or in `bambu.py` (`FILAMENT_OVERRIDES`).

PETG is the better choice for a saucer that stays wet for months; PLA works, check it with the water
test below.

## Print the coupons first

The lock clearances were confirmed on an A1 in natural PLA: the ring drops in, clicks and holds.
Printers differ, so print `fit-coupons.3mf` (two rings, a rim section, a key) first. Drop the pot
ring into the saucer ring, twist it clockwise seen from above until it clicks against the stop, then
try to lift it. Slide the key into the socket. Change `params.py` according to what you feel and
rebuild (see "Building from source").

| Symptom on the coupon | Change |
|---|---|
| Ring does not drop in, or will not turn | raise `CLEAR_LUG` and `CLEAR_RADIAL` by 0.05 |
| Turns but there is no click | raise `DETENT_BITE` by 0.05 |
| Click needs too much force | lower `DETENT_BITE` by 0.05 |
| Locked ring rattles up and down | lower `CLEAR_AXIAL` by 0.05 |
| Key does not enter the socket | raise `ACC_CLEAR` by 0.05 |
| Key falls out | lower `ACC_CLEAR` by 0.05 |

The detent rides on the lug for the last quarter of the twist, so the turn stiffens before the
click. That is expected.

## Using it

1. Before the first use, fill the saucer up to the MAX bead and leave it 24 hours on a paper towel.
   If it weeps, reprint it with more walls or in PETG.
2. Pack the foot with potting mix first, then fill the pot.
3. Drop the pot into the saucer with the lugs between the tabs, then twist clockwise until it clicks.
4. Water through the small hole on top of the corner, using a bottle with a thin spout or a syringe:
   about 40 mL fills an empty saucer up to the MAX bead. Above the bead the water would reach the
   funnel, so the first time, lift the pot out to see where 40 mL lands. Push the small cap into the
   hole to keep dirt and insects out.
5. Water the soil from the top once at planting, so the foot is wet and the wick starts.
6. Fine soil passes through the foot slots and settles in the saucer: rinse it now and then.

Plants that like to dry out between waterings (cacti, succulents) do not suit a self-watering pot.

## Adding a name

The name goes on the saucer, in Bambu Studio, so it stays editable:

1. Select the saucer and use View, Front, so the Text tool lands on the face in front of you
   (dragging text in other views tends to orbit the camera).
2. Open the Text tool (the "T" in the top toolbar) and type the name. Operation: Part (embossed).
   Size 9 mm, thickness 0.8 mm, embedded depth 0.2 mm, a bold sans font, the mode that wraps the
   surface. Keep it on one facet: a word that crosses a facet edge bends.
3. Save the project. Reopened in Studio 2.9.1, the text is still editable.

## Accessories

Each rim socket is a dovetail channel cut down into a flat face of the rim: mouth 5.0 mm, 8.0 mm at
the back, 2.6 mm deep, 9 mm long, open at the top. A key is the socket outline moved in by
`ACC_CLEAR` (`accessories.key_outline()`); an add-on is a key plus whatever it carries, and slides in
from the top. Anything that is pulled upward, like a handle, must also hook under the rim band's 45
degree underside. Starters: `key_blank` (socket cover and template), `label_plate`, `stake_holder`
(6.4 mm stake) and `tube_clip` (6 mm drip line, snaps in from the inside).

## Building from source

Python 3.11 with the packages in `requirements.txt`:

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build.py          # STEP and STL into out/, section drawing into docs/
.venv/bin/python make_project.py   # Bambu Studio projects into out/
.venv/bin/python -m pytest -q      # about 1.5 minutes
```

`make_project.py` reads the A1 printer, process and filament profiles from a local Bambu Studio
install (`/Applications/BambuStudio.app` on macOS); change `PROFILES` at the top of `bambu.py` on
other systems.

| Module | What |
|---|---|
| `params.py` | every dimension and clearance |
| `pot.py`, `saucer.py` | the two main parts; `facets.py` the twisted prism, `geo.py` shared helpers |
| `accessories.py` | socket and key outlines and the starter add-ons |
| `coupons.py` | the fit coupons |
| `assembly.py` | the parts in place, water and soil volumes |
| `printcheck.py` | overhang check on the meshes |
| `build.py`, `bambu.py`, `make_project.py` | export |

The tests use point probes on the geometry and boolean overlaps of the assembled parts: the lock
seats, holds and releases only at the entry angle, each accessory fits every socket, and every part
prints without supports.

![Section through the assembly](docs/section.png)

## What changed after the design

`docs/2026-11-26-self-watering-pot-design.md` is the original design and its reasoning (wicking,
stress-free bayonet lock, clearances, sockets). The printed model then changed:

- the smooth round body became the faceted, twisted one;
- the external fill spout on the saucer was replaced by a 4.5 mm bore hidden inside one corner of the
  pot, closed by a push-in cap;
- six rim sockets became four, centred on flat faces;
- the max-water step became a bead inside the saucer.

The lock, the clearances and the reservoir did not change.

## License

Copyright (c) 2026 Rodrigo Gomes da Silva. The model, the code and the print files are licensed
under [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
(`LICENSE`): you may share, remix and sell them, as long as you give credit and release your
changes under the same license.
