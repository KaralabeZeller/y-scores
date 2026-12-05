# Slim Pi hood: direct Adafruit Triple Matrix Bonnet, one ribbon

Print only pi-slim-hood.stl to replace the previous 62 mm hood. The full backplate
is unchanged and does not need reprinting. Its STL is included for completeness.
Reuse four M3 x 6 screws and four M3 nuts. LED frames and legs are unchanged.

## Height selection

Hood body: 80 x 99 x 40 mm. Including ears: 102 x 100 x 40 mm.
Internal height above backplate top: 37.6 mm. Wall/roof: 2.4 mm.
Pi underside above backplate: 5.4 mm. Interior height above Pi underside: 32.2 mm.
Installed hood roof is 52 mm behind nominal panel rear, previously 74 mm.

Measured from Adafruit's official 6358 3MF CAD model:
- PCB: 65 x 30.7 x 1.57 mm.
- Lowest GPIO socket point: z = -5.54 mm relative to bonnet PCB underside.
- Highest HUB75 header point: z = +10.47 mm.
- Total bare bonnet envelope: 16.01 mm. All three headers remain present.

Sizing estimate: 1.6 mm Pi PCB + 3.0 mm male GPIO body allowance + 16.01 mm
bonnet envelope = 20.61 mm above the Pi underside. This seating estimate is not
a manufacturer-specified assembled height. The remaining 11.59 mm accommodates
one fitted IDC plug, a relaxed turn toward the side opening, seating variation,
and clearance. The cable and plug are NOT part of Adafruit's model and their
exact dimensions/bend radius have not been verified. The 40 mm height is a
conservative fit prototype, not a proven minimum.

Use the single ribbon route shown in the prior photos (Port 1, central bonnet
header, toward the existing side notch). No clearance is reserved for extra
stacking boards, GPIO riser, or cooler. The two unused HUB75 headers remain
within the bonnet reference envelope. The side ribbon opening extends to the
bottom so the hood can lift off without unplugging/threading the cable.
USB-C, power button and USB/Ethernet access remain open.

## Printing and checks

PETG, A1. Hood STL is roof-down. Start with 0.2 mm layers and four walls; inspect
local supports beneath the mounting ears in the slicer. No slicing or print-time
validation performed. Hood CAD volume 38.20 cm3, previously 54.36 cm3 (~30% less).

Zero Fusion interference with existing display geometry, unchanged backplate,
and conservative Pi/bonnet plus single plug/bend reference volumes. Tool access
and approach checks pass. STL topology/dimensions/volume checks pass. These are
bounding-envelope checks, not an imported detailed board assembly. Physical
fit, connector seating, ribbon reach/bend and thermal performance remain untested.
Check temperature under the intended workload with cooler removed and hood on.
Ventilated mechanical cover only, not waterproof.

## Sources

- Adafruit product 6358 confirms the supplied slim GPIO header and optional riser:
  https://www.adafruit.com/product/6358
- Official downloadable CAD model used for dimensions:
  https://github.com/adafruit/Adafruit_CAD_Parts/tree/main/6358%20Triple%20LED%20Matrix%20Bonnet
- Adafruit downloads page links that model:
  https://learn.adafruit.com/adafruit-triple-led-matrix-bonnet-for-raspberry-pi-with-hub75/downloads
- Pi 5 board layout reference (manufacturer labels dimensions approximate):
  https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf

Source model downloaded 2026-10-29. The vendor 3MF is kept separately for reference
and is not a printable part of this pack.
