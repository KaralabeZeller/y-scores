# Full Pi backplate with integral standoffs

This replaces the open Pi cradle and four loose 5 mm frame spacers with ONE
132 x 160 x 13.4 mm part. It spans the existing holder screws (120 x 148 mm
pattern), rather than extending over the panel frame and legs. The LED frames,
joints, legs and their hole positions are unchanged. The Pi stays on the
front-left panel, rotated 90 degrees as in the previous cradle.

Print pi-full-backplate.stl once. Do NOT add the old loose spacers: their 5 mm
height is already printed into the underside. The 3 mm backplate and 5.4 mm Pi
bosses preserve the prior Pi underside position, 17.4 mm behind the nominal
panel rear plane. Both sets of standoffs are fused to the plate.

The previous pi-removable-hood.stl fits the same four mounting positions; an
identical copy is included. Reuse an already printed hood. It remains optional.
The Pi sits ABOVE the backplate, not enclosed underneath it.

## Hardware and fitting

- Frame: retain four nominal M3 x 12 screws and existing captive frame nuts.
  The plate plus integrated spacer is 8 mm; the existing frame is 4 mm.
- Pi: retain four M2.5 x 10 screws and four M2.5 nuts. Pockets are 5.3 mm AF.
- Optional hood: four M3 x 6 screws and four M3 nuts, pockets 5.8 mm AF.

Fit Pi and hood nuts into the underside pockets before installing the plate.
Mount the Pi, route the panel power and ribbon connectors through their openings,
then secure the backplate through the four unchanged frame holes. Check screw
engagement and that tips cannot touch electronics. Use the same hood assembly
and removal approach as before: undo only its four screws, guide the ribbon
through its bottom-open side and lift off.

The left connector window is 19 x 60 mm; the right ribbon notch is 22 x 41 mm
within the plate outline. The centre opening beneath the Pi is 37 x 45 mm.
Vent slots along the two ends and the existing gap under the plate allow airflow.
Panel connector sizes/locations are photo-based reservations, not verified
manufacturer geometry. Check the actual headers, connected plugs and centre
power wiring against these openings before tightening. The plate must not rest
on connectors, components or wires. Cable bend and reach remain unverified.

## Printing

PETG, Bambu A1. The supplied backplate STL is oriented with the four integrated
frame posts on the bed and the Pi bosses upward. Enable support beneath the
large plate underside: it begins 5 mm above the bed. Use a brim if the slicer
preview indicates it is needed. There are features on both sides, so this is NOT
a support-free print. Remove supports fully from nut pockets and screw bores.
A 0.4 mm nozzle, 0.2 mm layers and four walls are starting settings, not a tested
print profile. Review the sliced preview. No print-time estimate or G-code.

The hood STL remains roof-down; its ears can need local support. Printing the
new backplate alone is sufficient if the optional hood has already been printed.

## Validation and limitations

Fusion: zero interference with the existing frames, legs, splices, locating-pin
references and simplified Pi/bonnet envelopes. USB-C, power-button, USB/Ethernet
and ribbon approach volumes remain clear. Diameter 7.5 mm screwdriver paths to
both frame and hood screws pass. All four hood mounting locations retain a full
material collar above their nut pockets. Exported meshes are closed, consistently
oriented and match CAD volume/dimensions. The backplate CAD solid volume is about
50.04 cm3; this is not a slicer material or support estimate.

Detailed panel connectors, real cable geometry and cooling are not validated.
This remains a fit prototype. Thermal testing is needed with the full plate and
optional hood fitted. This ventilated assembly is not waterproof.

The Fusion and STEP assembly files include the existing display for reference;
only the two supplied STL parts are print targets. Older designs are preserved.
