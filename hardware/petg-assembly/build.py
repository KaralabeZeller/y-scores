"""PETG mechanical prototype. Requires CadQuery; dimensions are millimetres.

No weatherproofing, mains insulation, thermal or structural certification.
Photo-derived PSU envelope is deliberately adjustable, not a measured drawing.
"""
import argparse
import json
import math
from pathlib import Path
import cadquery as cq

PITCH = 160
FRAME = 4
PI_HEADROOM = 69
PSU_ENVELOPE = (210, 115, 55)  # generous fit envelope, NOT measured dimensions
PI_ASSEMBLY_X = 330  # rear-right panel = front-left panel
RIGHT_STAND_X = 480  # original symmetric stand position
PANEL_PIN_POINTS = [(x,y) for x in (5,155) for y in (55,105)] + [(x,y) for x in (55,105) for y in (5,155)]
PANEL_PIN_DIAMETER = 3
PANEL_PIN_HEIGHT = 4.5
PIN_CLEARANCE_DIAMETER = 4.4


def box(x, y, z, w, d, h):
    return cq.Solid.makeBox(w, d, h, cq.Vector(x, y, z))


def cyl(x, y, z, diameter, depth, direction=(0, 0, 1)):
    return cq.Solid.makeCylinder(diameter / 2, depth, cq.Vector(x, y, z), cq.Vector(*direction))


def hexagon(x, y, z, af, depth):
    r = af / math.sqrt(3)
    points = [(x+r*math.cos(i*math.pi/3), y+r*math.sin(i*math.pi/3)) for i in range(6)]
    return prism(points, depth, z)


def prism(points, depth, z=0):
    return cq.Workplane('XY').workplane(offset=z).polyline(points).close().extrude(depth).val()


def nut_holes(shape, points, height, diameter=3.4, af=5.8, pocket=2.6):
    for x, y in points:
        shape = shape.cut(cyl(x, y, -0.1, diameter, height+0.2))
        shape = shape.cut(hexagon(x, y, -0.1, af, pocket+0.1))
    return shape


def frame(which):
    left, right = (-3.4 if which == 'left' else 0), (163.4 if which == 'right' else 160)
    s = box(left, -3.4, 0, right-left, 166.8, FRAME).cut(box(12, 12, -1, 136, 136, 6))
    for y in (-3.4, 160.4):
        s = s.fuse(box(left, y, -17, right-left, 3, 21))
    if which != 'centre':
        s = s.fuse(box(-3.4 if which == 'left' else 160.4, -3.4, -17, 3, 166.8, 21))
    # Four original panel mounting points, no front-face overlap.
    # Mirrored locating-pin reliefs; through the 4 mm ring for 4.5 mm pins.
    for x,y in PANEL_PIN_POINTS:
        s = s.cut(cyl(x,y,-0.1,PIN_CLEARANCE_DIAMETER,FRAME+0.2))
    for x in (35, 125):
        for y in (7, 153):
            s = s.cut(cyl(x, y, -0.1, 3.4, 4.2))
    joints = [(x, y) for x in (8, 152) for y in (6, 154)]
    if which in ('centre', 'right'):
        joints += [(x, y) for x in (20, 140) for y in (6, 154)]
    if which == 'right':
        joints += [(153,y) for y in (45,75)]
    elif which == 'left':
        joints += [(7,y) for y in (45,75)]
    return nut_holes(s, joints, FRAME).clean()


def splice():
    # Keep 16 mm hole pitch, but trim the ends to clear the Pi spacers.
    s = box(0, 0, 0, 28, 12, 4)
    for x in (6, 22):
        s = s.cut(cyl(x, 6, -0.1, 3.4, 4.2))
    return s


def foot():
    s = prism([(-50,-7.4),(105,-7.4),(105,-3.4),(4,-3.4),(4,85),(0,85),(0,-3.4),(-50,-3.4)],14)
    # Lower the brace junction by 12 mm, keeping the complete brace and
    # both original screw bores. Its top now clears the upper screw head.
    s = s.fuse(prism([(4,53),(76,-3.4),(88,-3.4),(4,65)],14))
    for y in (45,75):
        s = s.cut(cyl(-0.1,y,7,3.4,4.2,(1,0,0)))
    # Panel pins project 0.5 mm beyond the frame. Both lateral positions
    # let this same stand fit either end; 1.5 mm relief leaves 2.5 mm wall.
    for z in (5,9):
        s = s.cut(cyl(-0.1,55,z,PIN_CLEARANCE_DIAMETER,1.6,(1,0,0)))
    return s.clean()


PI_BOARD_HOLES = [(33.5,33.5),(91.5,33.5),(33.5,82.5),(91.5,82.5)]
PI_LID_HOLES = [(x,y) for x in (-5,129) for y in (6,126)]
PI_MOUNT_HOLES = [(x,y) for x in (10,130) for y in (-8,140)]


def pi_base():
    s = box(0,0,0,124,132,3)
    for x in (-10,121):
        for y in (0,120):
            s = s.fuse(box(x,y,0,13,12,3))
    for x,w in ((3,14),(116,21)):
        for y in (-14,128):
            s = s.fuse(box(x,y,0,w,20,3))
    for x,y in PI_BOARD_HOLES:
        s = s.fuse(cyl(x,y,3,7,5.4))
    s = nut_holes(s, PI_BOARD_HOLES, 8.4, 2.8, 5.3, 2.1)
    s = nut_holes(s, PI_LID_HOLES, 3)
    for x,y in PI_MOUNT_HOLES:
        s = s.cut(cyl(x,y,-0.1,3.4,3.2))
    # Openings clear of board feet and structural mounting ears.
    for x in (45,57,69,81):
        s = s.cut(box(x,43,-0.1,5,28,3.2))
    return s.clean()


def pi_cover():
    s = box(0,0,3,124,132,PI_HEADROOM).cut(box(3,3,2,118,126,PI_HEADROOM-2))
    for x in (-10,121):
        for y in (0,120):
            s = s.fuse(box(x,y,3,13,12,3))
    for x,y in PI_LID_HOLES:
        s = s.cut(cyl(x,y,2.9,3.4,3.2))
    # Downward-facing (assembled Y-) exits and ventilation, no upper vent.
    for x,w in ((20,40),(80,24)):
        s = s.cut(box(x,-1,2.9,w,5,13.1))
    for x in range(12,116,12):
        s = s.cut(box(x,-1,30,5,5,20))
    return s.clean()


PSU_LID_HOLES = [(x,y) for x in (10,234) for y in (-5,155)]


def psu_base():
    s = box(0,0,0,244,150,3)
    for x in (4,228):
        for y in (-10,148):
            s = s.fuse(box(x,y,0,12,12,3))
    # Raised cross-rails keep metal above strap returns below the case.
    for x in (45,190):
        s = s.fuse(box(x,15,3,10,120,5))
    # Two 12 mm webbing straps restrain the existing closed metal case.
    for x in (62,186):
        for y in (10,126):
            s = s.cut(box(x,y,-0.1,14,5,3.2))
    # Ventilation under the metal case, clear of rails and strap slots.
    for x in range(86,174,11):
        s = s.cut(box(x,25,-0.1,5,100,3.2))
    return nut_holes(s, PSU_LID_HOLES, 3).clean()


def psu_cover():
    s = box(0,0,3,244,150,75).cut(box(3,3,2,238,144,73))
    for x in (4,228):
        for y in (-10,148):
            s = s.fuse(box(x,y,3,12,12,3))
    for x,y in PSU_LID_HOLES:
        s = s.cut(cyl(x,y,2.9,3.4,3.2))
    # Narrow slots in cage sides; this is deliberately NOT a rain enclosure.
    for x in range(42,226,12):
        for y in (-1,146):
            s = s.cut(box(x,y,18,5,5,40))
    # Separate AC/DC exit provisions in terminal end; fit proper glands.
    for y in (43,107):
        s = s.cut(cyl(-0.1,y,25,20.5,3.2,(1,0,0)))
    return s.clean()


def print_position(s, flip=False):
    if flip:
        s = s.rotate((0,0,0),(1,0,0),180)
    b = s.BoundingBox()
    return s.translate((-b.xmin,-b.ymin,-b.zmin))


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    parts = {
        'frame-left': (frame('left'),1,True),
        'frame-centre': (frame('centre'),1,True),
        'frame-right': (frame('right'),1,True),
        'seam-splice': (splice(),4,False),
        'stand': (foot(),2,False),
        'pi-base': (pi_base(),1,False),
        'pi-cover': (pi_cover(),1,True),
        'pi-spacer': (cyl(0,0,0,10,16).cut(cyl(0,0,-.1,3.4,16.2)),4,False),
        'psu-cradle': (psu_base(),1,False),
        'psu-guard': (psu_cover(),1,True),
    }
    report = {'status':'prototype','outdoor_use':'Sheltered dry use only; no IP rating',
              'psu_fit_envelope_mm':PSU_ENVELOPE,'pi_cover_height_mm':PI_HEADROOM,
              'parts':{},'interferences':[]}
    for name,(s,qty,flip) in parts.items():
        assert s.isValid() and len(s.Solids())==1, (name,'invalid or disconnected solid')
        printable=print_position(s,flip)
        b=printable.BoundingBox()
        dimensions=[b.xlen,b.ylen,b.zlen]
        assert max(dimensions)<250, (name,dimensions)
        cq.exporters.export(printable,str(out/(name+'.stl')),tolerance=.05,angularTolerance=.08)
        cq.exporters.export(s,str(out/(name+'.step')))
        report['parts'][name]={'quantity':qty,'print_bounds_mm':dimensions,'volume_cm3':s.Volume()/1000}
        print(name,qty,dimensions,flush=True)
    assembly=cq.Assembly(name='Y-Scores PETG sheltered-use prototype')
    instances=[]
    def add(name,part,position=(0,0,0),rotation=None,reference=False):
        shape=parts[part][0] if isinstance(part,str) else part
        if rotation:
            shape=shape.rotate(*rotation)
        shape=shape.translate(position)
        assembly.add(shape,name=name,color=cq.Color(.18,.32,.42) if not reference else cq.Color(.3,.65,.3,.35))
        if not reference:
            instances.append((name,shape))
    for i,name in enumerate(('frame-left','frame-centre','frame-right')):
        add(name,name,(160*i,0,0))
        add('REFERENCE-panel-'+str(i+1),box(.1,.1,-14.5,159.8,159.8,14.5),(160*i,0,0),reference=True)
    for x in (146,306):
        for y in (0,148):
            add('splice-%s-%s'%(x,y),'seam-splice',(x,y,4))
    for x in (14,RIGHT_STAND_X):
        add('stand-'+str(x),'stand',(x,0,4),((0,0,0),(0,1,0),-90))
    add('pi-base','pi-base',(PI_ASSEMBLY_X,14,20))
    add('pi-cover','pi-cover',(PI_ASSEMBLY_X,14,20))
    for x,y in PI_MOUNT_HOLES:
        add('spacer-%s-%s'%(x,y),'pi-spacer',(PI_ASSEMBLY_X+x,14+y,4))
    add('REFERENCE-Pi-board',box(30,30,8.4,85,56,1.6),(PI_ASSEMBLY_X,14,20),reference=True)
    add('REFERENCE-bonnet-cable-envelope',box(27,27,10,92,68,45),(PI_ASSEMBLY_X,14,20),reference=True)
    # PSU alongside display in the assembly; separate housing, not attached.
    add('psu-cradle','psu-cradle',(120,-205,0))
    add('psu-guard','psu-guard',(120,-205,0))
    add('REFERENCE-PSU-max-envelope',box(28,17.5,8,*PSU_ENVELOPE),(120,-205,0),reference=True)
    for i,(a,sa) in enumerate(instances):
        for b,sb in instances[i+1:]:
            overlap=sa.intersect(sb).Volume()
            if overlap>.01:
                report['interferences'].append({'a':a,'b':b,'volume_mm3':overlap})
    assert not report['interferences'],report['interferences']
    assembly.export(str(out/'Y-Scores-PETG-assembly.step'))
    # Re-open the assembly export to verify valid persisted solid geometry.
    restored=cq.importers.importStep(str(out/'Y-Scores-PETG-assembly.step'))
    assert all(s.isValid() for s in restored.solids().vals())
    report['assembly_solids']=len(restored.solids().vals())
    report['total_print_volume_cm3']=sum(p['quantity']*p['volume_cm3'] for p in report['parts'].values())
    (out/'verification.json').write_text(json.dumps(report,indent=2))
    return parts,instances


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    build(args.output)
