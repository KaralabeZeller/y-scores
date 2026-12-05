"""Fusion-native backend for ../build.py's shared part definitions.

Run through Fusion Scripts and Add-Ins. No third-party Python packages required.
Creates a new direct-model assembly; source dimensions drive regeneration.
"""
import adsk.core
import adsk.fusion
import ast
import json
import math
from pathlib import Path
import traceback

OUTPUT = Path(r'C:\Users\gfert\.codex\visualizations\2026\10\09\01a121ed-b389-7492-890d-b7620f4e3ce3\petg-assembly-leg-access')
MGR = adsk.fusion.TemporaryBRepManager.get()
SCRATCH = None


def pt(x,y,z=0):
    return adsk.core.Point3D.create(x/10,y/10,z/10)


class Shape:
    def __init__(self,body):
        if not body:
            raise RuntimeError('Geometry creation failed')
        self.body=body

    def boolean(self,other,kind):
        result=MGR.copy(self.body)
        if not MGR.booleanOperation(result,other.body,kind):
            raise RuntimeError('Boolean operation failed')
        return Shape(result)

    def fuse(self,other):
        return self.boolean(other,adsk.fusion.BooleanTypes.UnionBooleanType)

    def cut(self,other):
        return self.boolean(other,adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def clean(self):
        return self

    def moved(self,x=0,y=0,z=0,angle=0,axis=(1,0,0)):
        result=MGR.copy(self.body)
        matrix=adsk.core.Matrix3D.create()
        if angle:
            matrix.setToRotation(math.radians(angle),adsk.core.Vector3D.create(*axis),pt(0,0,0))
        matrix.translation=adsk.core.Vector3D.create(x/10,y/10,z/10)
        assert MGR.transform(result,matrix)
        return Shape(result)


def box(x,y,z,w,d,h):
    bounds=adsk.core.OrientedBoundingBox3D.create(pt(x+w/2,y+d/2,z+h/2),
        adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),w/10,d/10,h/10)
    return Shape(MGR.createBox(bounds))


def cyl(x,y,z,diameter,depth,direction=(0,0,1)):
    end=pt(x+direction[0]*depth,y+direction[1]*depth,z+direction[2]*depth)
    return Shape(MGR.createCylinderOrCone(pt(x,y,z),diameter/20,end,diameter/20))


def prism(points,depth,z=0):
    plane=SCRATCH.xYConstructionPlane
    if z:
        inp=SCRATCH.constructionPlanes.createInput()
        inp.setByOffset(plane,adsk.core.ValueInput.createByReal(z/10))
        plane=SCRATCH.constructionPlanes.add(inp)
    sketch=SCRATCH.sketches.add(plane)
    for a,b in zip(points,points[1:]+points[:1]):
        sketch.sketchCurves.sketchLines.addByTwoPoints(pt(*a),pt(*b))
    feat=SCRATCH.features.extrudeFeatures.addSimple(sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(depth/10),adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    result=Shape(MGR.copy(feat.bodies.item(0)))
    feat.bodies.item(0).deleteMe()
    sketch.deleteMe()
    return result


def load_geometry():
    source=Path(__file__).resolve().parent.parent/'build.py'
    tree=ast.parse(source.read_text(encoding='utf-8'))
    names={'hexagon','nut_holes','frame','splice','foot','pi_base','pi_cover','psu_base','psu_cover'}
    nodes=[n for n in tree.body if isinstance(n,ast.Assign) or isinstance(n,ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),globals())


def run(context):
    global SCRATCH
    app=adsk.core.Application.get()
    OUTPUT.mkdir(parents=True,exist_ok=True)
    try:
        load_geometry()
        doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name='Y-Scores PETG - accessible leg screws - sheltered use prototype'
        design=adsk.fusion.Design.cast(app.activeProduct)
        design.designType=adsk.fusion.DesignTypes.DirectDesignType
        root=design.rootComponent
        scratch_occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        SCRATCH=scratch_occ.component
        parts={
            'frame-left':(frame('left'),1,True),'frame-centre':(frame('centre'),1,True),
            'frame-right':(frame('right'),1,True),'seam-splice':(splice(),4,False),
            'stand':(foot(),2,False),'pi-base':(pi_base(),1,False),'pi-cover':(pi_cover(),1,True),
            'pi-spacer':(cyl(0,0,0,10,16).cut(cyl(0,0,-.1,3.4,16.2)),4,False),
            'psu-cradle':(psu_base(),1,False),'psu-guard':(psu_cover(),1,True)}
        scratch_occ.deleteMe()
        exporter=design.exportManager
        report={'status':'prototype','outdoor_use':'Sheltered dry use only; no IP rating',
            'psu_fit_envelope_mm':PSU_ENVELOPE,'pi_cover_height_mm':PI_HEADROOM,'parts':{}}
        for name,(shape,qty,flip) in parts.items():
            assert shape.body.isSolid and shape.body.lumps.count==1,name
            printable=shape.moved(angle=180 if flip else 0)
            bb=printable.body.boundingBox
            printable=printable.moved(-bb.minPoint.x*10,-bb.minPoint.y*10,-bb.minPoint.z*10)
            bb=printable.body.boundingBox
            dims=[(getattr(bb.maxPoint,a)-getattr(bb.minPoint,a))*10 for a in ('x','y','z')]
            assert max(dims)<250,(name,dims)
            occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name='PRINT-'+name
            body=occ.component.bRepBodies.add(printable.body)
            options=exporter.createSTLExportOptions(body,str(OUTPUT/(name+'.stl')))
            options.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            options.sendToPrintUtility=False
            assert exporter.execute(options),name
            report['parts'][name]={'quantity':qty,'print_bounds_mm':dims,'volume_cm3':body.volume}
            occ.deleteMe()
        physical=[]
        def add(name,shape,x=0,y=0,z=0,angle=0,axis=(1,0,0),reference=False):
            transformed=shape.moved(x,y,z,angle,axis)
            occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name=name
            body=occ.component.bRepBodies.add(transformed.body)
            body.name=name
            if reference:
                body.opacity=.25
            else:
                physical.append((name,transformed))
        for i,name in enumerate(('frame-left','frame-centre','frame-right')):
            add(name,parts[name][0],160*i)
            add('REFERENCE-panel-'+str(i+1),box(.1,.1,-14.5,159.8,159.8,14.5),160*i,reference=True)
            for j,(px,py) in enumerate(PANEL_PIN_POINTS):
                add('REFERENCE-pin-%s-%s'%(i+1,j+1),cyl(px,py,0,PANEL_PIN_DIAMETER,PANEL_PIN_HEIGHT),160*i,reference=True)
        for x in (146,306):
            for y in (0,148):
                add('splice-%s-%s'%(x,y),parts['seam-splice'][0],x,y,4)
        for x in (14,RIGHT_STAND_X):
            add('stand-'+str(x),parts['stand'][0],x,0,4,-90,(0,1,0))
        # Local leg coordinates: unchanged bores at y=45/75, z=7.
        # Check upper straight tool access and both screw-head envelopes
        # against the leg itself, without adding non-printable export bodies.
        access_checks=[]
        for label,clearance in [('lower-head',cyl(4.01,45,7,7.5,4,(1,0,0))),
                                ('upper-head-and-tool',cyl(4.01,75,7,7.5,101,(1,0,0)))]:
            overlap=MGR.copy(parts['stand'][0].body)
            assert MGR.booleanOperation(overlap,clearance.body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
            volume=overlap.volume*1000
            access_checks.append({'name':label,'overlap_mm3':volume})
            assert volume<0.000001, 'Stand screw access blocked: '+label
        report['stand_screw_access']={'hole_centres_local_mm':[[45,7],[75,7]],
            'bore_diameter_mm':3.4,'head_clearance_diameter_mm':7.5,'checks':access_checks}
        add('pi-base',parts['pi-base'][0],PI_ASSEMBLY_X,14,20)
        add('pi-cover',parts['pi-cover'][0],PI_ASSEMBLY_X,14,20)
        for x,y in PI_MOUNT_HOLES:
            add('spacer-%s-%s'%(x,y),parts['pi-spacer'][0],PI_ASSEMBLY_X+x,14+y,4)
        add('REFERENCE-Pi-board',box(30,30,8.4,85,56,1.6),PI_ASSEMBLY_X,14,20,reference=True)
        add('REFERENCE-bonnet-cable-envelope',box(27,27,10,92,68,45),PI_ASSEMBLY_X,14,20,reference=True)
        add('psu-cradle',parts['psu-cradle'][0],120,-205)
        add('psu-guard',parts['psu-guard'][0],120,-205)
        add('REFERENCE-PSU-max-envelope',box(28,17.5,8,*PSU_ENVELOPE),120,-205,reference=True)
        # Fusion's own interference analysis; ignore face-to-face contact.
        entities=adsk.core.ObjectCollection.create()
        for occ in root.occurrences:
            if not occ.component.name.startswith('REFERENCE') or occ.component.name.startswith('REFERENCE-pin-'):
                entities.add(occ)
        interference_input=design.createInterferenceInput(entities)
        interference_input.areCoincidentFacesIncluded=False
        interference=design.analyzeInterference(interference_input)
        if interference is None:
            raise RuntimeError('Fusion did not return interference results')
        report['interference_count']=interference.count
        report['pin_clearance']={'positions_per_panel':PANEL_PIN_POINTS,'pin_diameter_mm':PANEL_PIN_DIAMETER,
            'pin_height_mm':PANEL_PIN_HEIGHT,'clearance_diameter_mm':PIN_CLEARANCE_DIAMETER,
            'stand_relief_depth_mm':1.5,'reference_pins_checked':24}
        report['interferences']=[{
            'a':result.entityOne.parentComponent.name,
            'b':result.entityTwo.parentComponent.name,
            'volume_mm3':result.interferenceBody.volume*1000,
        } for result in interference]
        report['status']='interference_failed' if interference.count else 'geometry_checked'
        # Preserve diagnostics even when the export is deliberately stopped.
        (OUTPUT/'verification.json').write_text(json.dumps(report,indent=2))
        assert report['interference_count']==0, 'Assembly overlaps: '+ '; '.join(
            item['a']+' / '+item['b'] for item in report['interferences'])
        camera=app.activeViewport.camera
        camera.eye=pt(620,330,550)
        camera.target=pt(240,0,25)
        camera.upVector=adsk.core.Vector3D.create(0,1,0)
        camera.isFitView=True
        app.activeViewport.camera=camera
        app.activeViewport.fit()
        adsk.doEvents()
        assert exporter.execute(exporter.createSTEPExportOptions(str(OUTPUT/'Y-Scores-PETG-assembly.step')))
        assert exporter.execute(exporter.createFusionArchiveExportOptions(str(OUTPUT/'Y-Scores-PETG-assembly.f3d')))
        report['total_print_volume_cm3']=sum(p['quantity']*p['volume_cm3'] for p in report['parts'].values())
        (OUTPUT/'verification.json').write_text(json.dumps(report,indent=2))
    except Exception:
        error=traceback.format_exc()
        (OUTPUT/'error.txt').write_text(error)
        app.userInterface.messageBox(error)
