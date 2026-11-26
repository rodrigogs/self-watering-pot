# Self-watering pot with twist-lock reservoir and rim accessory sockets: design

Status: the original design, approved 2026-11-26. The printed model has since changed its outer form
(see "What changed after this design" in the README); the lock, reservoir and socket reasoning below
still holds. Units are millimetres and degrees.

## Intent

Replace the downloaded "Fast simply flower pot" (MakerWorld, 70 mm profile) with an original, parametric two-part pot:

- the pot and its saucer plug into each other and stay firmly attached;
- the saucer is a water reservoir under the pot that keeps the soil moist after the water level has
  dropped below the pot floor;
- a name can be written on the saucer and edited in Bambu Studio before printing, and a version
  without a name exists;
- the pot rim carries a generic socket where printed add-ons can be installed later (handles, plant
  guides, label plates, irrigation tube holders).

The owner left every dimension to the designer. The old model is a size reference only.

## What the old model is

Measured from the 3MF: a tapered pot 74.9 mm wide at the rim, 62.5 mm at the base, 67.6 mm tall,
1.25 mm wall, plus a "saucer" assembled by hand from a 2.1 mm disc and a ring stretched to 19.6 mm.
The pot floats 4.6 mm above the disc with nothing under it, so it only prints with supports and the
two parts come out fused. Its licence is MakerWorld's Standard Digital File License, so the new model
is drawn from scratch and reuses no mesh.

## Research findings that shape the design

- Water moves from a reservoir into soil by **capillary wicking**, not by evaporation. No source
  supports an air gap alone watering the soil. The design therefore puts a soil-filled wicking foot
  into the water. The air chamber above the water still matters: it keeps the main soil mass out of
  standing water and lets air reach the roots.
- A joint that stays stressed when closed loosens in PLA (creep). The lock must be stress-free when
  closed.
- FDM fit numbers used here: 0.25 to 0.30 mm per side for sliding fits, 0.20 mm per side for the
  accessory key. An earlier project on this printer measured 0.20 mm per
  face as the minimum that assembles, so no mating face here has less than that, measured normal to
  the face. Published bayonet and detent sizes for FDM were not found, so
  the lock is verified by a printed coupon before the full print.
- Watertight FDM depends mostly on perimeters: 4 or more, 0.2 mm layers or thinner. PETG absorbs
  less water than PLA, but PLA pots tested watertight (Prusa).
- No existing accessory standard fits a 75 mm round rim: Multiconnect and openGrid use 25 to 28 mm
  grids, HSW and GOEWS about 41 mm. No planter with a rim add-on system worth copying was found (most
  model pages could not be opened, so this is "not found", not "does not exist"). The rim gets a
  small custom vertical dovetail socket.
- Bambu Studio's Text tool adds text as a Part (embossed), Cut (engraved) or Modifier, and can wrap
  a curved face. Old forum reports (Studio 1.4 and 1.5) say text stops being editable after a
  project is reopened. This must be checked on the installed 2.9.1.

## Goals

1. Two parts, both printed upright with **no supports** on a Bambu Lab A1, 0.4 mm nozzle.
2. Twist lock: lifting the pot by its rim carries the full saucer. No stress in the closed joint.
3. Reservoir of 36 to 55 mL (about a quarter of the soil volume), filled from outside through a
   spout, with a visible MAX step.
4. Wicking foot that keeps drawing water until the reservoir is almost empty.
5. Six accessory sockets on the pot rim and four starter accessories.
6. Two Bambu Studio projects: without a name, and with an editable name on the saucer.
7. Everything parametric in one `params.py`, with geometric tests.

## Non-goals

- Scripted name generation (`--name`). The name is edited in Bambu Studio.
- A float level gauge, an overflow hole, a helical ramp that preloads the lock.
- More accessories than the four starters. Handles are covered by the interface description only.
- Publishing the model.

## Anti-goals

- Any feature that needs supports.
- A lock that relies on bent plastic staying bent.
- Bosses or brackets on the outside that make the pot look like a machine part.

## Approaches considered

| | Approach | Trade-off |
|---|---|---|
| A (chosen) | Soil wicking foot + stress-free bayonet with detent + dovetail sockets cut into a terracotta-style rim band | All printed, no extra parts, positive lock. Most geometry of the three. |
| B | Cotton or nylon cord wick through a floor hole + tapered friction fit | Simplest geometry. Needs a cord the owner must buy and replace, and a friction fit lets a full saucer drop when the pot is lifted. |
| C | Edit the downloaded mesh (cut holes, add a ring) | Fastest. Mesh edits are fragile, nothing stays parametric, and the licence forbids sharing derivatives. |

A is chosen because it is the only one that meets "firmly attached" with a positive lock and needs
nothing but filament. The owner handed the how to the designer, so these are the designer's calls.

## Geometry

Angles are counter-clockwise seen from above, 0 degrees on +X. The front of the pot is 270 degrees
(-Y): the name goes there. The fill spout is at the back, 90 degrees (+Y).

Frames: each part is modelled in its **print frame**, z = 0 on the bed. In the assembly the saucer
keeps its print frame and the pot sits at z = +1.6 (on the saucer floor). Heights written `h` are
measured from the top of the saucer floor, so `h` equals the pot's own z, and saucer z = h + 1.6.

### Parameters (`params.py`)

| Name | Value | Meaning |
|---|---|---|
| `WALL` | 1.7 | pot wall, skirt, funnel and foot thickness (4 lines of 0.42) |
| `R_SKIRT` | 30.5 | outer radius of the cylindrical skirt (the part inside the saucer) |
| `Z_SHOULDER` | 26.4 | top of the skirt, where the flange and the taper begin |
| `R_RIM` | 36.5 | outer radius of the pot wall at the top |
| `POT_H` | 92.0 | pot height |
| `FLANGE_R` | 35.3 | outer radius of the drip flange that covers the saucer rim |
| `FLANGE_LIP` | 0.8 | vertical lip of the flange |
| `BAND_T` | 3.2 | radial thickness the rim band adds to the wall |
| `BAND_H` | 10.0 | height of the rim band's vertical face |
| `R_FOOT` | 13.0 | outer radius of the wicking foot |
| `Z_FUNNEL0` | 18.0 | height where the foot becomes the funnel |
| `FUNNEL_DEG` | 50.0 | funnel slope from horizontal |
| `FOOT_FLOOR` | 1.2 | foot floor thickness |
| `EDGE_CHAMFER` | 0.6 | chamfer on bed-touching outer edges and the rim top |
| `SOIL_MARGIN` | 8.0 | soil fill line below the rim, for volume figures |
| `T_FLOOR` | 1.6 | saucer floor thickness |
| `R_SI` | 32.4 | saucer inner radius |
| `SAUCER_WALL` | 2.1 | saucer wall thickness (5 lines) |
| `Z_WATER` | 16.0 | maximum water level, as `h` |
| `SPOUT_W`, `SPOUT_D` | 18.0, 11.0 | fill pocket width and depth beyond `R_SI` |
| `MAX_STEP` | 1.2 | depth of the MAX ledge in the spout |
| `LUG_ARC`, `TAB_ARC`, `STOP_ARC` | 24.0, 40.0, 5.0 | angular widths |
| `TAB_START` | 25.0 | start angle of the first tab; the others are +120 and +240 |
| `CLEAR_RADIAL` | 0.25 | skirt to tabs and centering ribs |
| `CLEAR_LUG` | 0.30 | lug tip to saucer wall |
| `CLEAR_AXIAL` | 0.35 | vertical gap between lug and tab flanks (0.25 normal to the 45 degree faces) |
| `DETENT_BITE` | 0.2 | interference between a detent rib and the lug tip |
| `N_SOCKETS` | 6 | rim sockets, at 30 + 60k degrees |
| `SOCKET_MOUTH`, `SOCKET_BASE`, `SOCKET_DEPTH`, `SOCKET_LEN` | 5.0, 8.0, 2.6, 9.0 | dovetail socket |
| `ACC_CLEAR` | 0.20 | accessory key clearance per face |

Derived: `K = (R_RIM - R_SKIRT) / (POT_H - Z_SHOULDER)` = 0.09146 (taper), `R_BAND` = 39.7,
`R_SO` = 34.5.

### Pot, axisymmetric base

Revolve this closed (r, z) polygon. Points marked * are computed from the parameters; the values
shown are for the defaults.

```
(0, 0) (13.0, 0) (13.0, 18.0) (29.871, 38.106)* (28.8, 26.4) (28.8, 0)
(30.5, 0) (30.5, 26.4) (35.3, 31.2) (35.3, 32.0) (31.372, 35.928)* (35.171, 77.471)*
(39.7, 82.0) (39.7, 91.4) (39.1, 92.0) (35.4, 92.0) (34.8, 91.4)
(30.142, 41.074)* (11.3, 18.619)* (11.3, 1.2) (0, 1.2)
```

Reading it: foot floor and foot wall; funnel underside rising at 50 degrees to the inner wall; skirt
down to the bed; skirt outside up to the shoulder; flange with a 45 degree underside, a 0.8 lip and a
45 degree roof back to the wall; tapered wall; rim band with a 45 degree underside and chamfered top
edges; inner wall down to the funnel top surface, which is the underside shifted up by
`WALL / cos(50)` = 2.645; foot inside. The outer wall radius is `R_SKIRT` below the shoulder and
`R_SKIRT + K (z - Z_SHOULDER)` above; the inner wall is that minus `WALL`.

The list above shows square bottom corners for readability. The built profile chamfers the two
bed-touching outer corners by `EDGE_CHAMFER`: (13.0, 0) becomes (12.4, 0) (13.0, 0.6), and (30.5, 0)
becomes (29.9, 0) (30.5, 0.6).

Every mating dimension is a formula of the clearance parameters, so the fit can be recalibrated
after the coupon print by editing `params.py` only:

- tab inner radius `R_TAB = R_SKIRT + CLEAR_RADIAL` (30.75); centering ribs reach the same radius;
- lug tip radius `R_LUG = R_SI - CLEAR_LUG` (32.1);
- `H_TAB` = 24.0 is the height of the tab's lower inner corner and `H_RIM` = 26.0 its upper one; the
  tab underside is `h = H_TAB - (r - R_TAB)`, the saucer wall top is `h = H_RIM + (r - R_TAB)`;
- the lug's upper flank is the tab underside lowered by `CLEAR_AXIAL`; its tip flat is `LUG_TIP` =
  0.6 tall and its lower flank is 45 degrees; the lug is embedded 0.2 into the skirt;
- the detent apex is at `R_LUG - DETENT_BITE`, so the click survives a change of `CLEAR_LUG`; with
  `DETENT_BITE` = 0 no detent rib is built; the rib top is `H_TAB - (R_SI - R_TAB)`;
- the accessory key is the socket polygon moved inward by `ACC_CLEAR` on its back and flanks.

### Pot, features

| Feature | Count and angles | Shape |
|---|---|---|
| Foot slots | 10, at 36k | 1.6 wide, z 0 to 14, cut through the foot wall only (r 11.0 to 15.0). Water reaches the soil down to an empty reservoir. |
| Skirt windows | 6, at 30 + 60k | 10 wide, straight from z 0 to 13, 45 degree gable to an apex at z 18, cut through the skirt only (r 27 to 32). The apex is above `Z_WATER` so air is not trapped under the funnel. |
| Funnel vents | 6, at 60k | 1.5 tangential by 4.0 radial (r 22 to 26), cut vertically through the funnel shell. Above the water: air to the roots, drainage when watered from the top. |
| Lugs | 3, spans [30.5, 54.5] + 120k | revolve of (30.3, 19.9) (32.1, 21.7) (32.1, 22.3) (30.3, 24.1): a ridge with 45 degree flanks, 1.6 proud of the skirt |
| Rim sockets | 6, at 30 + 60k | see "Accessory interface" |

### Saucer, axisymmetric base (saucer print frame)

```
(0, 0) (33.9, 0) (34.5, 0.6) (34.5, 31.35) (32.4, 29.25) (32.4, 1.6) (0, 1.6)
```

The wall top is a cone rising outward at 45 degrees: `h = 26.0 + (r - 30.75)`. It runs parallel to
the pot flange underside, 0.65 below it.

### Saucer, features (heights as `h`; add 1.6 for z)

| Feature | Count and angles | Shape |
|---|---|---|
| Tabs | 3, spans [25, 65] + 120k | revolve of (32.6, 22.15) (30.75, 24.0) (30.75, 26.0) (32.6, 27.85): 45 degree underside, 2.0 vertical inner face, top on the wall cone |
| Stops | 3, spans [25, 30] + 120k | revolve of (32.6, 17.75) (30.75, 19.6) (30.75, 26.0) (32.6, 27.85): a tab that reaches lower and blocks the lug |
| Detent ribs | 3, centred at 57.7 + 120k | vertical rib, triangular in plan: 3.0 wide on the wall, apex at r 31.9, from h 0 to 22.35 (where the tab underside meets the wall) |
| Centering ribs | 6, at 5 + 60k | 2.0 wide, r 30.75 to the wall, h 0 to 18.0, 1.2 lead-in chamfer on the top inner edge |
| Fill spout | 1, at 90 | pocket 18 wide along +Y from y 28.0 to 43.4 with a semicircular end (radius 9); outer wall is the same shape offset by 2.1; flat top at h 26.0; pocket open down to the floor top |
| MAX ledge | in the spout | below h 16.0 the pocket's end is 1.2 shorter (ends at y 42.2), leaving a step whose top is the fill line |

### How the lock works

The pot drops in with its lugs in the gaps between tabs (pot rotated +62.5 degrees from the locked
position is the middle of the gap) until it rests on the saucer floor. Twisting it **clockwise seen
from above** slides each lug under a tab, over the detent rib (0.2 interference, a click) and against
the stop. Locked, each lug sits between its detent and its stop with clearance on every side: nothing
is stressed. Lifting the pot brings the lug's upper flank against the tab's underside after 0.35 of
travel. The lug rides on the detent rib from about 30 degrees before the locked position and drops
behind it in the last degree, so the twist stiffens halfway and releases at the end. Both flanks are 45 degree cones, so the load is carried as hoop stress in two closed rings.

Gravity keeps the pot seated. The skirt is centred by the tabs at the top and the ribs at the bottom,
0.25 per side.

### Water

Fill through the spout until the water covers the MAX ledge (`h` = 16). Free water at that level is
about 42 mL against about 178 mL of soil. The foot (soil column 22.6 across) stands in the water. The
funnel starts 2 above the maximum level, so only the foot is ever saturated. Skirt windows connect
the ring gap, the spout and the chamber under the funnel.

### Accessory interface (rim socket)

A dovetail channel cut from the top into the rim band, open at the top and on the outside, closed at
the bottom. At a socket centred on angle `a`, with `u` tangential (counter-clockwise) and `v` radial:

- socket polygon (u, v): (-4.0, 37.1) (4.0, 37.1) (2.21, 40.2) (-2.21, 40.2), from z 83.0 to the top.
  Mouth 5.0 at the band face (v = 39.7), base 8.0, depth 2.6, flanks 30 degrees from radial.
- key polygon (u, v): (-3.65, 37.3) (3.65, 37.3) (2.27, 39.7) (-2.27, 39.7), from z 83.4 to 92.0:
  0.20 clear on the back and both flanks, 0.4 above the socket floor.

An accessory is a key plus whatever it carries. Outward pull is taken by the dovetail, downward load
by the socket floor. An accessory that is pulled upward (a handle) must also hook under the band's 45
degree underside: the band is 10 tall and stands 3.2 to 4.1 proud of the wall.

Starter accessories:

| Name | What it is | Print orientation |
|---|---|---|
| `key_blank` | key plus a 12 by 12 by 1.6 tab on the band face: a socket cover and the template for new add-ons | on its back, tab on the bed |
| `label_plate` | key plus a 40 by 22 by 1.6 sign in front of the band | on its back, sign on the bed |
| `stake_holder` | key plus a 2.0 plate over the rim top and a sleeve (inner 6.4, outer 10.4, 8 long) hanging inside the pot at r 28 | upside down, plate on the bed |
| `tube_clip` | as `stake_holder` with a C-clip for a 6 mm tube (inner 6.2, outer 9.6, 4.6 opening facing the pot axis) at r 28.5 | upside down, plate on the bed |

Keys printed on their back widen upward at 30 degrees from vertical, which prints without supports.

### Name on the saucer

The saucer's outer wall is a plain cylinder, radius 34.5, 31 tall. The name goes on the front (270
degrees), centred near z 15, added in Bambu Studio with the Text tool: operation Part (embossed),
letter height about 9, thickness 0.8 with 0.2 embedded, wrapped on the surface. Embossed keeps the
2.1 wall intact. Each project has one plate per print (pot, saucer, accessories). Two project files are delivered: `self-watering-pot.3mf` and
`self-watering-pot-named.3mf` with the placeholder text `NOME`.

If text is not editable after reopening in Studio 2.9.1, the fallback is a README section with the
exact tool settings to re-add it.

## Printing

Bambu Lab A1, 0.4 nozzle, Textured PEI, Generic PLA (PETG is the better choice for a reservoir that
stays wet for months), 0.20 mm layers, 5 walls, 5 top and 5 bottom layers, supports off, brim auto.
The saucer floor (1.6) comes out solid. Estimated plastic: pot about 55 cm3, saucer about 19 cm3.

Assembled size: 93.6 tall, 79.4 across the rim band, saucer 69 across and 31.35 tall, spout reaching
45.5 from the axis.

## Verification

- Geometry: probe tests (material or air at given r, angle, z), one solid per part, valid shapes.
- Assembly: zero overlap seated and locked; overlap when lifted 0.8 while locked; free path in and
  out at the entry angle; detent overlap small and only during the twist; overlap when over-rotated.
- Volumes: free water 36 to 55 mL, soil 165 to 195 mL.
- Printability: no downward face flatter than 44 degrees from horizontal except the foot slot tops
  (1.6 bridges), watertight meshes, parts fit the 256 bed.
- Live: both projects open and slice in Bambu Studio without support or floating-region warnings.
- Physical, by the owner: print the fit coupons first (lock rings and one socket with a key), then a
  24 hour water test of the saucer.

## Accepted limits

Fine potting mix will pass the 1.6 foot slots and the 1.5 funnel vents and settle in the reservoir;
the README says to rinse the saucer now and then. Below z 18 the skirt prints as six separate arcs
plus the foot, joined only by the funnel.

## Left to the builder

Tessellation tolerances, exact accessory outlines beyond the dimensions above, plate layout, file
and function internals, README wording.

## Research caveats

The research used fast web searches with no second verification pass. Most numbers came from vendor
blogs or search snippets, several pages could not be opened, and every fit value here is a starting
point that the coupon confirms or corrects.
