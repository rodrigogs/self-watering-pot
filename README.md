# Self-watering pot

A two-part pot for a Bambu Lab A1: the pot twists into a saucer that is also its water reservoir.
A soil-filled foot stands in the water and wicks it up into the soil (capillary action, not
evaporation), while the funnel keeps the main soil mass above the water and in air. The rim carries
six dovetail sockets for add-ons. Design and reasoning: `docs/2026-11-26-self-watering-pot-design.md`.

![Section through the assembly](docs/section.png)

## Files in `out/`

| File | What |
|---|---|
| `self-watering-pot.3mf` | Bambu Studio project, one plate per print: 1 pot, 2 saucer, 3 the four accessories |
| `self-watering-pot-named.3mf` | the same, with an editable `NOME` on the saucer's front |
| `fit-coupons.3mf` | lock rings and one rim socket with a key, to check the fit before the full print |
| `*.step`, `*.stl` | every part on its own, in print orientation |

Size: 93.6 mm tall, 79.4 mm across the rim. About 178 mL of soil and 42 mL of water.

## Print settings

Already set in the projects: A1 0.4 nozzle, `0.20mm Standard @BBL A1`, Generic PLA, 5 walls (the
saucer wall prints solid), 5 top and 8 bottom layers (both floors solid), seam at the back, 5 mm
outer brim, no supports, Textured PEI. The reasons are in `bambu.py`.

Sliced in Studio 2.9.1 (times include the A1's preparation and timelapse moves):

| Plate | Grams | Time |
|---|---|---|
| 1 pot | 52.1 | 2 h 08 |
| 2 saucer (with `NOME`: 24.4 g) | about 24 | 54 min |
| 3 four accessories | about 4 | 20 min |
| fit coupons | 10.8 | 31 min |

No support or floating-region warnings on any plate. Do not rotate the parts: every one is modelled in the
orientation it prints without supports. PETG is the better choice for a saucer that stays wet for
months; PLA works, check it with the water test below.

## Print the coupons first

Coupons printed on 2026-11-26 in natural PLA (with the default 2 walls): the lock dropped in, clicked
and held, and the ring sizes were right. The clearances in `params.py` are confirmed as they are.

Print `fit-coupons.3mf` (two rings, a rim section, a key). Drop the pot ring into the saucer ring,
twist it clockwise seen from above until it clicks against the stop, then try to lift it. Slide the
key into the socket. Change `params.py` according to what you feel, then rebuild:

```bash
PY=~/cad/kabum-mop/.venv/bin/python
$PY build.py && $PY make_project.py
```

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

1. Before the first use, fill the saucer to the brim and leave it 24 hours on a paper towel. If it
   weeps, reprint it with more walls or in PETG.
2. Pack the foot with potting mix first, then fill the pot.
3. Drop the pot into the saucer with the lugs between the tabs, then twist clockwise until it clicks.
4. Water through the spout at the back until the water covers the small step inside it. That is the
   maximum level; above it the water would reach the funnel.
5. Water the soil from the top once at planting, so the foot is wet and the wick starts.
6. Fine soil passes through the foot slots and settles in the saucer: rinse it now and then.

Plants that like to dry out between waterings (cacti, succulents) do not suit a self-watering pot.

## Changing the name

The name goes on the saucer, in Bambu Studio, so it stays editable:

1. Select the saucer, open the Text tool (the "T" in the top toolbar).
2. Type the name. Operation: Part (embossed). Size 9 mm, thickness 0.8 mm, embedded depth 0.2 mm,
   a bold sans font, the mode that wraps the surface.
3. Place it on the front of the saucer, the side opposite the spout, halfway up.

Checked on Studio 2.9.1: `self-watering-pot-named.3mf` reopens with the text still editable. In
the object list, open Plate 2, saucer, select `text_shape`, press the Text tool and change the name.
To add it from scratch, use View, Front first: with the saucer selected in that view the Text tool
places the text on the front wall (dragging the text around in other views tends to orbit the camera).

## Accessories

Each rim socket is a dovetail channel cut down into the rim band: mouth 5.0 mm at the band face,
8.0 mm at the back, 2.6 mm deep, 9 mm long, open at the top. A key is the socket outline moved in by
`ACC_CLEAR` (`accessories.key_outline()`); add-ons are a key plus whatever they carry, and slide in
from the top. Anything that is pulled upward, like a handle, must also hook under the band's 45
degree underside. Starters: `key_blank` (socket cover and template), `label_plate`, `stake_holder`
(6.4 mm stake) and `tube_clip` (6 mm drip line, snaps in from the inside).

## Tests

```bash
$PY -m pytest -q
```

Point probes check the geometry, boolean overlaps check that the lock seats, holds, releases only at
the entry angle and that each accessory fits every socket, and a mesh check confirms that every
part prints without supports. The first run after the Mac has been idle can take a few minutes:
the first CadQuery import is slow here.
