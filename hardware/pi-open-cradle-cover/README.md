# Removable Pi hood and matching cradle

This is a separate optional cover design. It requires the included revised
`pi-cradle-cover-mounts.stl`, which adds four dedicated M3 tabs. It cannot screw
directly onto the previous tab-free `pi-open-cradle.stl`. The original files are
preserved in their own folder. LED frames, panel joints, legs, Pi mounting-hole
positions, frame mounting-hole positions and the 5 mm spacers are unchanged.

## Parts and hardware

- Print one `pi-removable-hood.stl`.
- Print one `pi-cradle-cover-mounts.stl` to replace the tab-free cradle.
- Reuse four `pi-spacer-5mm.stl` spacers; an identical file is included if needed.
- Add four M3 x 6 screws and four ordinary M3 nuts for the cover only.
- Retain the existing four M2.5 Pi fasteners and four M3 x 12 cradle fasteners.

The cover screws do not pass through the Pi board and are independent of the
cradle-to-frame screws. The cover mount pattern is 90 x 68 mm. Nut pockets are
5.8 mm across flats and 2.6 mm deep in the cradle underside. Insert the nuts before
mounting the cradle. The two 3 mm mounting tabs give a nominal 6 mm screw stack;
check real screw length and engagement. Do not substitute long screws blindly.

## Hood layout

Body: 80 x 99 x 62 mm. Including screw ears: 102 x 100 x 62 mm.
Wall and roof thickness: 2.4 mm. The hood has an open bottom and side ventilation.
The cover roof sits 74 mm behind the nominal panel rear plane, with approximately
7.6 mm nominal clearance above the conservative bonnet reference envelope.

The right side has the ribbon exit and USB-C opening. The button end and
USB/Ethernet end have wide access openings. These openings extend to the bottom
edge so the hood can lift off without threading cables through a closed hole.
Keep ribbon slack and guide it through the open exit during removal; do not pull
on its connector. A printed button extension is unnecessary with the open end.
The ribbon's exact bend radius and length have not been physically verified.

## Assembly

1. With power disconnected, fit four cover M3 nuts and four Pi M2.5 nuts into the
   revised cradle's underside pockets.
2. Mount the Pi on the revised cradle, retaining the same 90-degree orientation
   and M2.5 screw positions as the open version. Fit the cradle to the existing
   frame mounts with the same four 5 mm spacers and nominal M3 x 12 screws.
3. Route the ribbon through the open side. Check component clearance, relaxed
   cable reach, full connector seating, USB-C plug access and power-button access.
4. Lower the hood with its large ribbon opening aligned to the ribbon route.
   The four ears sit on the four new tabs. Fit four M3 x 6 cover screws gently.
5. To remove the hood, undo only those four cover screws and lift while guiding
   cables out through their bottom-open slots. The Pi and cradle stay secured.

## Printing

Use PETG and the matching Bambu A1 filament profile. A starting setup is a 0.4 mm
nozzle, 0.2 mm layers and four walls. The hood STL is oriented roof-down so the
large flat roof is on the bed. The cradle is flat underside down, bosses upward.
The hood's outward screw ears may need local supports in this orientation;
inspect the sliced preview. Nut-pocket roofs may bridge. No sliced time estimate
or printer-specific G-code is included.

## Checks and limits

Fusion reports zero overlaps among printed parts, existing frame/stand geometry,
24 reference locating pins, and the simplified Pi PCB/bonnet reference envelopes.
Reserved USB-C, button, USB/Ethernet and ribbon access volumes are clear of
printed parts. Vertical diameter 7.5 mm tool paths to all cover screws are clear.
All exported STL meshes passed topology, orientation, positive-volume and size
checks. The 5 mm spacer mesh is byte-identical to the previous open-cradle export.

These are CAD checks, not physical fit or thermal validation. Reference envelopes
do not model every real component, plug, wire or cable bend. Fit the cradle and
ribbon first, then try the hood. Test temperatures with the cover fitted before
extended operation. This is ventilated mechanical protection for sheltered dry
use, not a waterproof or IP-rated enclosure.

## Files

The F3D/STEP files show the hood, revised cradle and copies of the existing LED
assembly for reference. Print only the supplied STL parts. No replacement LED
frame or leg is included or required. `exploded-preview.png` shows the hood lifted
off the cradle; that spacing is illustrative, not the installed position.

The separate `PiCradleCover` Fusion script reads the old geometry backend without
changing it, creates a new design, and writes only this new output folder.
