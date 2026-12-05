# PETG assembly — first-fit prototype

This design replaces the small prototype links and feet with three panel frames,
two wider stands, a front-left-mounted Pi 5/Active-3 housing, and a separate PSU cradle
and guard. The LED faces remain exposed; there is no front shield or full panel
back cover. It is intended for **sheltered, dry outdoor use only**. It has no IP,
electrical enclosure, wind-load or thermal rating. An edge-only design cannot
make the exposed panels rainproof. The printed PSU guard is mechanical protection,
not an approved outdoor mains enclosure. For rain exposure, use a suitable rated
PSU enclosure and weather-protected display arrangement instead.

## Current status

Fusion generated all ten unique part STLs and the STEP/F3D assembly, with each
part passing single-solid and size checks and the assembly reporting zero
interferences between printed parts. The 28 mm seam plates give 1 mm nominal
clearance to the Pi spacers. Physical fit, hardware access, thermal behaviour
and stability still need testing. The reference envelopes do not establish
clearance to every real PCB component. Diagnostics are saved in `verification.json`.

Run `python hardware/petg-assembly/verify_exports.py <export-folder>` to check
the persisted STL topology, dimensions, orientation and volume against Fusion.
This produces `mesh-validation.json`. Print quantities: one each of the left,
centre and right frames, four seam splices, two stands, one Pi base, one Pi cover,
four Pi spacers, one PSU cradle and one PSU guard (17 printed pieces total).

## Design choices

Latest revision: the stand's brace junction is 12 mm lower (53–65 mm instead
of 65–77 mm), leaving the upper screw accessible. Both diameter 3.4 mm bores
remain at their original local centres y=45/75 mm, z=7 mm, and the mounting
flange remains 4 mm thick. CAD checks use diameter 7.5 mm screw-head envelopes
at both holes and a straight tool-access envelope at the upper hole. The lower
head is clear, but the diagonal brace still limits a long straight screwdriver's
approach there. Use a suitably short/offset tool for that lower fastening.
Relative to the pin-clearance pack, **only reprint the two stands**. Existing
frames, Pi housing, spacers, joints and PSU parts are unchanged. Print each stand
on its broad side as exported. Physical fit and load strength remain untested.

Previous revision: eight symmetric locating-pin clearance holes in each frame,
plus shallow reliefs in both stands. The Waveshare drawing specifies diameter
3 mm pins at offsets 75/25 mm from the panel centre; the CAD side profile gives
4.5 mm projection above the rear rail. On the nominal 160 mm tile these become
(5/155, 55/105) and (55/105, 5/155) mm. Mirroring all eight positions accommodates
180-degree panel rotation and the drawing's top/bottom pins as well as the side
pins shown in the user's photo. Clearance holes are diameter 4.4 mm through the
4 mm frame. Stand pockets are 1.5 mm deep, leaving 2.5 mm of flange thickness
and 1 mm nominal axial clearance beyond the pin tip. These are fit allowances,
not printer accuracy guarantees. Relative to the compact print pack, replace
all three frames and both stands; the Pi and PSU parts are unchanged.
Fusion interference analysis now includes 24 reference pins (eight per panel)
against the printed parts, in addition to checking printed-part overlaps.

Revision: **compact Pi housing behind the leftmost panel viewed from the front**.
Frame filenames use the rear view: `frame-right.stl` is the Pi-bearing front-left
frame. The housing body is now 124 mm wide instead of 140 mm, and the stand is
back at its original position with no outboard extension. The board and bonnet
reference envelopes fit inside; real plug and cable clearance needs a fit check.
Compared with the previous front-left pack, replace `pi-base.stl`, `pi-cover.stl`
and `frame-right.stl`. Existing stands, spacers, other frames and PSU parts can
be reused. The centre frame retains its spare mounting holes. Follow panel
IN/OUT markings for the daisy chain; software configuration is unchanged.

| Item | Draft dimensions / approach |
| --- | --- |
| Three panels | 160 mm pitch; 480 x 160 mm display before guards |
| Panel frames | 4 mm rear ring, 3 mm outer edge walls, 0.4 mm nominal edge gap |
| Panel mounting | Four existing M3 top/bottom points per panel; no LED overlap |
| Section joints | Four 28 x 12 x 4 mm splice plates; standard captive M3 nuts |
| Stands | Two 155 mm deep feet, 14 mm wide, braced to 85 mm height |
| Pi housing | 124 x 132 mm body, external mounting ears, removable cover |
| Pi board mounting | 58 x 49 mm pattern, 2.8 mm clearance, M2.5 captive nuts |
| Pi clearance | Board mounting plane at 8.4 mm; inner ceiling at 69 mm |
| Housing to frame | Four 16 mm spacers; housing bottom 20 mm behind panel rear |
| PSU cradle | 244 x 150 mm floor; overall 244 x 170 mm including ears |
| PSU envelope | Adjustable straps; reserve up to 210 x 115 x 55 mm |
| PSU guard | Removable ventilated shell; nominal top height 78 mm |
| Printer | Bambu Lab A1, 256 x 256 x 256 mm build volume |

The PSU label in the supplied photos reads S-200-5, 5 V / 40 A. The envelope
above is a generous design allowance, **not a precise measurement or verified
manufacturer dimension**. The photos suggest a connected Pi/bonnet stack around
40–45 mm high; extra space is reserved for the ribbon cable. The bonnet and PSU
reference solids are clearance envelopes, not detailed vendor models. Real port,
connector, cable bend and panel-back clearances still require a physical fit check.

PSU retention uses two 12 mm webbing straps through the floor instead of guessed
mounting-hole positions. Keep buckles and tails away from terminals and sharp
metal edges. Two nominal 20.5 mm cable-entry provisions need correctly matched
cable glands or other rated strain relief; an empty hole is not strain relief.
The metal PSU must retain its protective earth connection. The guard does not
change its electrical safety classification or make it suitable for wet use.

## Draft fasteners and assembly order

1. Insert captive nuts before attaching panels: M3 nut pockets are 5.8 mm across
   flats and 2.6 mm deep; Pi M2.5 pockets are 5.3 mm across flats and 2.1 mm deep.
2. Attach each frame to its panel using four M3 screws. A stock M3 x 6 screw through
   a 4 mm frame has only 2 mm nominal engagement. Confirm actual boss depth and
   engagement; choose length from measurement rather than blindly lengthening.
3. Join the three frames with four splice plates, eight M3 x 8 screws and nuts.
4. Fit the two stands with four M3 x 8 screws into frame captive nuts. Verify
   stability with all cables connected; these stands have no wind-load rating.
5. Attach the Pi base through four spacers with nominal M3 x 25 screws and a 2 mm
   washer/spacer stack under each head (23 mm effective reach), into frame nuts.
6. Fit the Pi using four M2.5 x 10 screws and nuts. The nominal 8.4 mm mount plus
   1.6 mm PCB stack leaves screw tips flush; check actual PCB and screw dimensions.
7. Route power and ribbons through the Pi housing's downward exits. Fit its cover
   using four M3 x 6 screws and nuts. The downward slots do not provide sealing.
8. Strap the PSU to the cradle, install appropriate cable restraints, then attach
   its guard with four M3 x 6 screws and nuts. Fit with all power disconnected.

The draft uses 24 M3 nuts for joints, feet and the two housings; four M2.5 nuts;
twelve M3 x 8, eight M3 x 6, four M3 x 25, four M2.5 x 10, and twelve independently
sized panel screws. Washer stacks and cable glands must be selected to suit the
real hardware. Do not energize an unverified mains assembly.

## Printing after CAD validation

Use PETG and the matching filament profile in Bambu Studio, with a 0.4 mm nozzle.
Start at 0.2 mm layers, four walls, five top/bottom layers and 20% infill. The
intended exports orient frames and covers with their broad rear/roof face on the
bed; stands lie on their broad side. Cover fastening ears and horizontal gland
openings may require local supports: inspect the slicer preview. Fit a nut-pocket
coupon before printing everything. The largest footprint leaves little brim
margin; keep parts within the A1's actual permitted plate area.

No sliced print time, filament use, heat test or outdoor endurance test is
available. PETG parts and joints need inspection for heat deformation, creep and
loosening during use. Thermal testing must use the intended brightness, ambient
temperature and installed covers before unattended use.

## Generate the CAD

Preferred backend: add `PetgAssembly/` in Fusion Scripts and Add-Ins, then run
PetgAssembly. Keep the parent `build.py` alongside it: the Fusion script loads
only the shared constants and geometry definitions using Python's AST and builds
them with Fusion's own geometry engine. It requires no CadQuery installation.
Set `OUTPUT` in the script if necessary. It creates a **new** direct-model Fusion
document with named components; it does not alter the earlier mount models.
Dimensions are edited in the source and regenerated, not a sketch-driven timeline.

On success it exports ten unique part STLs, an assembled STEP, a Fusion archive
and `verification.json`. The script checks single-solid parts, A1 size limits and
assembly interference. Reference envelopes appear only in the assembly, never
in the printable STLs. Positions are fixed component geometry, not motion joints.

Optional backend: `python build.py <output-directory>` with CadQuery installed.
This exports the same part STLs and STEP assembly, but no native Fusion archive.
Keep all generated CAD, screenshots and downloaded packages outside Git.

Sources: [A1 specifications](https://store.bblcdn.com/8137fad1525a4454ac8a28502edbc919.pdf),
[Waveshare shell drawing](https://github.com/waveshareteam/RGB-Matrix-Px-xx/blob/main/hardware/dimensions/RGB-Matrix-Pxx-64x64/RGB-Matrix-P2_5-64x64-2D.dwg),
[panel mounting references](../panel-mount/README.md),
[Pi 5 mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf),
and the user's PSU/bonnet ruler photographs.
