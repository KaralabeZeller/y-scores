# Flat Pi backplate with separate spacers

This revision closes the left-side rectangular service cutout and separates the
four 9 mm frame spacers from the backplate. The 3 mm plate now sits directly on
the print bed, Pi bosses upward. Pi bosses remain integral on the top side.

Print:
- 1 x pi-flat-backplate.stl, 132 x 160 x 8.4 mm.
- 4 x pi-spacer-9mm.stl, diameter 10 mm, height 9 mm, bore 3.4 mm.
- Optional: 1 x pi-slim-hood.stl. Reuse the previous 40 mm hood if already printed.

Replace the previous 5 mm spacers with these 9 mm spacers. Put one between each
frame mounting point and the backplate. Only the spacers need reprinting; the
backplate and slim hood are identical to the preceding version. The holder now
sits 4 mm farther behind the display, so check ribbon reach before tightening.
Hole positions, Pi rotation, hood attachment, frame and legs
are unchanged. The installed plate underside remains 13 mm behind the nominal
panel rear plane; the Pi underside remains 21.4 mm behind that plane.

Reuse four M3 x 16 non-countersunk frame screws, the existing four M2.5 x 10 Pi screws and nuts,
and (if fitting the hood) four M3 x 6 screws and four M3 nuts. Use no washer under the frame screw heads for this nominal stack:
3 mm plate + 9 mm spacer + 4 mm frame = 16 mm. The existing M3 nuts are recessed
inside the 4 mm frame; their thickness is not added to this stack. Screw length
is measured beneath the head. The nominal screw tip is flush with the frame
underside. Confirm engagement and actual screw/print tolerances before tightening.

Fit the Pi and hood
nuts in the underside pockets before installing the plate. Check actual screw
engagement and component clearance before tightening.

The left service window is now solid as requested. The right ribbon notch,
central opening and ventilation slots remain. Wiring beneath the closed section
must fit freely in the existing gap; actual panel header/cable geometry is not
modeled, so check that no plug or wire is compressed before securing the plate.

## Printing

PETG, flat underside on the bed, Pi bosses up. The broad underside no longer
needs the 5 mm-deep support layer required by the integral-spacer version.
Small nut-pocket roofs still bridge; inspect these in the sliced preview.
A 0.4 mm nozzle, 0.2 mm layers and four walls are starting settings, not a tested
print profile. The spacers print upright. The optional hood remains roof-down
and can need local supports under its ears. No sliced time estimate or G-code.

## Checks

Fusion checks printed parts against unchanged frame/leg/splice geometry and
simplified Pi/bonnet and single-ribbon reference envelopes. Frame/cover screw
access and Pi port approach volumes are checked. STL checks include topology,
winding, dimensions and volume. These do not validate real cables or cooling.
This is ventilated mechanical protection, not a waterproof enclosure.

The Fusion/STEP assembly contains display references. Print only the supplied
STLs, with quantities above. Earlier versions remain in their separate folders.
