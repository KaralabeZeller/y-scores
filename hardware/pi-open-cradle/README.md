# Pi 5 open cradle — fit prototype

Separate replacement for the bulky Pi base, cover and 16 mm spacers. The LED
frames, joints, stands and their hole locations are unchanged. No replacement
frame or stand meshes are included. The STEP/F3D includes copies of existing
geometry only to show placement and check clearance; do not print those bodies.

## Print these parts

- `pi-open-cradle.stl`: one, flat underside on the bed, bosses upward.
- `pi-spacer-5mm.stl`: four, flat end on the bed.

PETG, 0.4 mm nozzle, 0.2 mm layers, four walls, five top/bottom layers, 20% infill
are starting settings. Inspect the sliced nut-pocket roofs. No cover is included
in this fit iteration. The open cradle is mechanical support, not weather protection.

The small support ring is 57 x 66 mm, with four narrow arms reaching the existing
frame mounts. Overall footprint including arms is 132 x 160 mm, height 8.4 mm.
The cradle is approximately 13.19 cm3 of solid CAD material versus 52.15 cm3 for
the old compact base (about 75% less). This is not sliced material or print time.

## Position and orientation

Mount behind the leftmost panel when viewed from the LED front (rightmost when
viewed from the rear). Use the existing four Pi mount holes, 120 x 148 mm apart.
Assembly coordinates are (340,6), (460,6), (340,154), (460,154) mm, unchanged from
the previous Pi base. The arms are deliberately asymmetric; follow `cradle-layout.png`.

The Pi is rotated 90 degrees relative to the old mounting layout. In the rear
view diagram, the USB/Ethernet end points toward the upper rail. The USB-C edge
faces the outer side, above the leg brace connection, and the button end remains
open. The Pi underside is 17.4 mm behind the nominal panel rear plane, 11 mm
closer than before. The printed cradle underside is 9 mm behind that plane.
The frame-to-cradle spacers are 5 mm instead of 16 mm.

## Fasteners and fit test

1. With power disconnected, insert four M2.5 nuts into the cradle underside
   pockets before mounting. They use the previous 5.3 mm across-flats pockets.
2. Attach the Pi with four nominal M2.5 x 10 screws through its PCB and the four
   bosses. Existing 58 x 49 mm board-hole spacing is retained, rotated with the Pi.
   Check screw tips and underside component clearance before tightening.
3. Mount the cradle over the four 5 mm spacers using four nominal M3 x 12 screws
   into the existing frame nuts. The 3 mm cradle + 5 mm spacer + 4 mm frame stack
   is 12 mm. Check real engagement and tip clearance; do not reuse the old 25 mm
   screws with this shorter stack. Extra washers change effective engagement.
4. Connect the same bonnet output to the panel IN connector. Route the ribbon
   through the open side rather than wrapping it around a plate. Keep its
   connector keying and pin-1 stripe orientation unchanged. No software changes
   or bonnet port reassignment are required.
5. Verify that the ribbon reaches with a relaxed bend and both connectors fully
   seated; it must not pull against them. Check the actual USB-C plug and direct
   finger access to the Pi power button. No button extension is required here.
6. Inspect all panel ribs, capacitors, wiring and the Pi underside for contact.
   If the 5 mm spacer arrangement contacts hardware or the ribbon is still taut,
   stop the fit test and adjust the mount/cable; do not force it into position.

## Validation and limitations

Fusion checked the printed cradle and spacers against the existing three frames,
seam joints, both revised stands and all 24 symmetric panel pin reference positions:
zero solid overlaps. Separate access-volume checks found no printed-part blockage
in the reserved ribbon, USB-C plug and button approach areas. These reservations
are approximate clearance zones, not exact models of the user's cable connectors.

Both STL meshes passed closed-manifold, winding, positive volume and dimensional
checks. Round-pad mesh bounds are within 0.05 mm of the analytic solid bounds.
The PCB and bonnet are simplified reference envelopes. Detailed panel electronics,
bonnet components, cable bend radius/length and real plug bodies are not modeled;
no physical fit, load, cooling or outdoor test has been completed. The board is
positioned for a first fit check, not a guaranteed fit of the supplied short ribbon.

Sources: user's assembled hardware photographs and
[Pi 5 reference drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf).

## Regenerate

Run `PiOpenCradle` in Fusion Scripts and Add-Ins. The generator imports the existing
PETG geometry backend read-only and creates a separate new design. It never runs
the old assembly generator or overwrites its output. Keep the repository folder
layout intact. `verify_exports.py <export-folder>` validates this pack's meshes.
