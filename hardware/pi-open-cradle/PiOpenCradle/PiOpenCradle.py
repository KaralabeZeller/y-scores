"""Standalone Pi 5 open cradle. Existing LED assembly source is read-only."""
import adsk.core, adsk.fusion
import importlib.util, json, math, traceback
from pathlib import Path

OUTPUT=Path(r'C:/Users/gfert/.codex/visualizations/2026/10/09/01a121ed-b389-7492-890d-b7620f4e3ce3/pi-open-cradle')
SOURCE=Path(__file__).resolve().parents[2]/'petg-assembly/PetgAssembly/PetgAssembly.py'
MOUNTS=[(340,6),(460,6),(340,154),(460,154)]
# Board rotated +90 degrees: (u,v) -> (440-v,65+u).
HOLES=[(436.5,68.5),(436.5,126.5),(387.5,68.5),(387.5,126.5)]
SPACER=5
BASE_Z=4+SPACER


def run(context):
    OUTPUT.mkdir(parents=True,exist_ok=True)
    try:
        spec=importlib.util.spec_from_file_location('cradle_fusion_backend',SOURCE)
        b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
        app=adsk.core.Application.get()
        doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name='Pi 5 open cradle - fit prototype - existing frame unchanged'
        design=adsk.fusion.Design.cast(app.activeProduct)
        design.designType=adsk.fusion.DesignTypes.DirectDesignType
        root=design.rootComponent
        scratch=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        b.SCRATCH=scratch.component
        b.load_geometry()
        def beam(a,c,width):
            dx,dy=c[0]-a[0],c[1]-a[1]
            length=math.hypot(dx,dy); nx,ny=-dy*width/length/2,dx*width/length/2
            return b.prism([(a[0]+nx,a[1]+ny),(c[0]+nx,c[1]+ny),
                            (c[0]-nx,c[1]-ny),(a[0]-nx,a[1]-ny)],3)
        # Open ring beneath the four board mounting positions; no solid floor.
        s=b.box(383.5,64.5,0,57,66,3).cut(b.box(391.5,72.5,-.1,41,50,3.2))
        for mount,hole in zip(MOUNTS,[HOLES[2],HOLES[0],HOLES[3],HOLES[1]]):
            s=s.fuse(beam(mount,hole,10)).fuse(b.cyl(*mount,0,12,3))
        for x,y in HOLES:
            s=s.fuse(b.cyl(x,y,3,8,5.4))
        s=b.nut_holes(s,HOLES,8.4,2.8,5.3,2.1)
        for x,y in MOUNTS:
            s=s.cut(b.cyl(x,y,-.1,3.4,3.2))
        spacer=b.cyl(0,0,0,10,SPACER).cut(b.cyl(0,0,-.1,3.4,SPACER+.2))
        # Read existing frame/stand geometry for checks only; no frame exports.
        existing={name:b.frame(which) for name,which in [('frame-left','left'),('frame-centre','centre'),('frame-right','right')]}
        existing['stand']=b.foot()
        existing['splice']=b.splice()
        scratch.deleteMe()
        report={'status':'prototype','frame_assembly_modified':False,
                'parts':{},'mount_centres_assembly_mm':MOUNTS,'pi_hole_centres_assembly_mm':HOLES,
                'pi_board_rotation_deg':90,'frame_spacer_height_mm':SPACER,
                'board_underside_z_mm':BASE_Z+8.4,
                'physical_fit_verified':False,'ribbon_length_verified':False}
        exp=design.exportManager
        for name,shape,qty in [('pi-open-cradle',s,1),('pi-spacer-5mm',spacer,4)]:
            assert shape.body.isSolid and shape.body.lumps.count==1,name
            bb=shape.body.boundingBox
            printable=shape.moved(-bb.minPoint.x*10,-bb.minPoint.y*10,-bb.minPoint.z*10)
            occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            body=occ.component.bRepBodies.add(printable.body)
            bb=body.boundingBox
            dims=[(getattr(bb.maxPoint,k)-getattr(bb.minPoint,k))*10 for k in 'xyz']
            assert max(dims)<250
            opt=exp.createSTLExportOptions(body,str(OUTPUT/(name+'.stl')))
            opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            assert exp.execute(opt)
            report['parts'][name]={'quantity':qty,'print_bounds_mm':dims,'volume_cm3':body.volume}
            occ.deleteMe()
        entities=adsk.core.ObjectCollection.create()
        printed_shapes=[]
        def add(name,shape,x=0,y=0,z=0,angle=0,axis=(1,0,0),check=True):
            occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name=name
            placed=shape.moved(x,y,z,angle,axis)
            body=occ.component.bRepBodies.add(placed.body)
            if not name.startswith('REFERENCE'):printed_shapes.append((name,placed))
            body.name=name
            if name.startswith('EXISTING') or name.startswith('REFERENCE'):body.opacity=.3
            if check:entities.add(occ)
        for i,name in enumerate(('frame-left','frame-centre','frame-right')):
            add('EXISTING-'+name,existing[name],160*i)
            add('REFERENCE-panel-'+str(i),b.box(.1,.1,-14.5,159.8,159.8,14.5),160*i,check=False)
            for j,(x,y) in enumerate(b.PANEL_PIN_POINTS):
                add('REFERENCE-pin-%s-%s'%(i,j),b.cyl(x,y,0,3,4.5),160*i)
        for x in (14,480):add('EXISTING-stand-'+str(x),existing['stand'],x,0,4,-90,(0,1,0))
        for x in (146,306):
            for y in (0,148):add('EXISTING-splice-%s-%s'%(x,y),existing['splice'],x,y,4)
        add('pi-open-cradle',s,z=BASE_Z)
        for x,y in MOUNTS:add('pi-spacer-%s-%s'%(x,y),spacer,x,y,4)
        add('REFERENCE-Pi5-PCB',b.box(384,65,BASE_Z+8.4,56,85,1.6),check=False)
        # Broad approximate bonnet envelope only, not a port-accurate model.
        add('REFERENCE-bonnet-envelope',b.box(375,62,BASE_Z+10,68,92,35),check=False)
        # Check the cradle against open approach volumes. These are design
        # reservations, not measurements of the user's plugs or ribbon.
        checks=[]
        for name,zone in [('ribbon-side-corridor',b.box(444,80,BASE_Z-.1,20,30,65)),
                          ('USB-C-plug-access',b.box(440.1,70,BASE_Z+8.5,35,20,20)),
                          ('power-button-access',b.box(380,50,BASE_Z+8.5,65,14.9,20))]:
            for part,placed in printed_shapes:
                overlap=b.MGR.copy(placed.body)
                assert b.MGR.booleanOperation(overlap,zone.body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                volume=overlap.volume*1000
                assert volume<.000001,name+' blocked by '+part
            checks.append({'name':name,'printed_part_overlap_mm3':0})
        report['reserved_access_checks']=checks
        inp=design.createInterferenceInput(entities); inp.areCoincidentFacesIncluded=False
        result=design.analyzeInterference(inp)
        assert result is not None
        report['interference_count']=result.count
        report['interferences']=[{'a':r.entityOne.parentComponent.name,'b':r.entityTwo.parentComponent.name,'volume_mm3':r.interferenceBody.volume*1000} for r in result]
        (OUTPUT/'verification.json').write_text(json.dumps(report,indent=2))
        assert result.count==0,'Assembly collision; inspect verification.json'
        cam=app.activeViewport.camera
        cam.eye=b.pt(590,260,330);cam.target=b.pt(400,80,20)
        cam.upVector=adsk.core.Vector3D.create(0,1,0);cam.isFitView=True
        app.activeViewport.camera=cam;app.activeViewport.fit();adsk.doEvents()
        assert exp.execute(exp.createSTEPExportOptions(str(OUTPUT/'Pi-open-cradle-fit-assembly.step')))
        assert exp.execute(exp.createFusionArchiveExportOptions(str(OUTPUT/'Pi-open-cradle-fit-assembly.f3d')))
        report['status']='geometry_checked'
        report['total_print_volume_cm3']=sum(v['quantity']*v['volume_cm3'] for v in report['parts'].values())
        (OUTPUT/'verification.json').write_text(json.dumps(report,indent=2))
    except Exception:
        error=traceback.format_exc();(OUTPUT/'error.txt').write_text(error)
        adsk.core.Application.get().userInterface.messageBox(error)
