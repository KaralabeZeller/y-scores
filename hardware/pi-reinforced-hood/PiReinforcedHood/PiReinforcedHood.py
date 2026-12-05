"""Standalone Pi 5 open cradle. Existing LED assembly source is read-only."""
import adsk.core, adsk.fusion
import importlib.util, json, math, traceback
from pathlib import Path

OUTPUT=Path(r'C:/Users/gfert/.codex/visualizations/2026/10/09/01a121ed-b389-7492-890d-b7620f4e3ce3/pi-reinforced-hood')
SOURCE=Path(__file__).resolve().parents[2]/'petg-assembly/PetgAssembly/PetgAssembly.py'
MOUNTS=[(340,6),(460,6),(340,154),(460,154)]
# Board rotated +90 degrees: (u,v) -> (440-v,65+u).
HOLES=[(436.5,68.5),(436.5,126.5),(387.5,68.5),(387.5,126.5)]
SPACER=9
BASE_Z=4+SPACER
COVER_HOLES=[(365,64),(455,64),(365,132),(455,132)]


def run(context):
    OUTPUT.mkdir(parents=True,exist_ok=True)
    try:
        spec=importlib.util.spec_from_file_location('cradle_fusion_backend',SOURCE)
        b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
        app=adsk.core.Application.get()
        doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name='Pi slim hood - reinforced right feet and lower lip'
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
        # Full screw-to-screw plate. Same Pi position and height as the open cradle.
        s=b.box(334,0,0,132,160,3)
        # Retain the single ribbon notch; close the unused left-side opening.
        s=s.cut(b.box(444,74,-.1,23,41,3.2))
        # Under-board ventilation / central panel power connector reservation.
        s=s.cut(b.box(393,74,-.1,37,45,3.2))
        for x in (350,362,374,386,398,410,422,434,446):
            s=s.cut(b.box(x,22,-.1,4,24,3.2))
            s=s.cut(b.box(x,138,-.1,4,12,3.2))
        for x,y in HOLES:
            s=s.fuse(b.cyl(x,y,3,8,5.4))
        s=b.nut_holes(s,HOLES,8.4,2.8,5.3,2.1)
        # Separate frame spacers provide the 9 mm installed gap.
        for x,y in MOUNTS:
            s=s.cut(b.cyl(x,y,-.1,3.4,3.2))
        s=b.nut_holes(s,COVER_HOLES,3)
        # Confirm all cover mounts retain a full material collar above the nut pocket.
        for x,y in COVER_HOLES:
            collar=b.cyl(x,y,2.8,10,.1).cut(b.cyl(x,y,2.79,7,.12))
            overlap=b.MGR.copy(s.body)
            assert b.MGR.booleanOperation(overlap,collar.body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
            assert abs(overlap.volume-collar.body.volume)<1e-8,'Cover screw collar incomplete'
        # Open-bottom hood, 2.4 mm walls/roof, mounted on the tabs at local z=3.
        hood=b.box(370,59,3,80,99,40).cut(b.box(372.4,61.4,2.9,75.2,94.2,37.7))
        for x,y in COVER_HOLES:
            hood=hood.fuse(b.cyl(x,y,3,12,3))
            hood=hood.fuse(b.box(x if x<400 else 445,y-6,3,10,12,3))
        for x,y in COVER_HOLES:
            hood=hood.cut(b.cyl(x,y,2.9,3.4,3.2))
        # Wide access windows sized as reservations, not exact plug models.
        hood=hood.cut(b.box(447,68,2.9,5,25,29.1))       # USB-C
        hood=hood.cut(b.box(447,78,2.9,5,34,37.7))  # ribbon, open to bottom and roof underside
        hood=hood.cut(b.box(378,58,2.9,68,7,29.1))     # power button end
        hood=hood.cut(b.box(380,155,2.9,64,5,29.1))    # USB/Ethernet end
        for y in (80,92,104,116):
            hood=hood.cut(b.box(369,y,16,5,5,19))
        # Continuous 5 mm-high lower rail joins both right mounting feet to the wall.
        # Keep the screw seats 3 mm thick and the original M3 x 6 fasteners.
        # Rail ends at x=451, outside the 7.5 mm driver envelope at x=455.
        hood=hood.fuse(b.box(447.6,59,3,3.4,79,5))
        # Broaden both foot-to-wall roots without intruding into the port openings.
        for y in (58,126):
            hood=hood.fuse(b.box(445,y,3,6,10,7))
        spacer=b.cyl(0,0,0,10,SPACER).cut(b.cyl(0,0,-.1,3.4,SPACER+.2))
        # Read existing frame/stand geometry for checks only; no frame exports.
        existing={name:b.frame(which) for name,which in [('frame-left','left'),('frame-centre','centre'),('frame-right','right')]}
        existing['stand']=b.foot()
        existing['splice']=b.splice()
        scratch.deleteMe()
        report={'status':'prototype','frame_assembly_modified':False,
                'parts':{},'mount_centres_assembly_mm':MOUNTS,'pi_hole_centres_assembly_mm':HOLES,
                'pi_board_rotation_deg':90,'frame_spacer_height_mm':SPACER,'frame_spacers_integrated':False,'left_service_cutout_closed':True,
                'frame_fastener':{'screw':'M3 x 16, non-countersunk','backplate_mm':3,'spacer_mm':9,'frame_mm':4,'washer_mm':0,'nominal_tip':'flush with frame underside'},
                'board_underside_z_mm':BASE_Z+8.4,
                'physical_fit_verified':False,'ribbon_length_verified':False}
        exp=design.exportManager
        for name,shape,qty in [('pi-slim-hood',hood,1)]:
            assert shape.body.isSolid and shape.body.lumps.count==1,name
            oriented=shape.moved(angle=180 if name=='pi-slim-hood' else 0)
            bb=oriented.body.boundingBox
            printable=oriented.moved(-bb.minPoint.x*10,-bb.minPoint.y*10,-bb.minPoint.z*10)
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
        add('pi-flat-backplate',s,z=BASE_Z)
        for x,y in MOUNTS:add('pi-spacer-%s-%s'%(x,y),spacer,x,y,4)
        add('pi-slim-hood',hood,z=BASE_Z)
        add('REFERENCE-Pi5-PCB',b.box(384,65,BASE_Z+8.4,56,85,1.6),check=True)
        # Broad approximate bonnet envelope only, not a port-accurate model.
        add('REFERENCE-bonnet-envelope',b.box(382.8,64.5,BASE_Z+13,31.7,66,16.01),check=True)
        add('REFERENCE-single-IDC-and-bend-allowance',b.box(400,81,BASE_Z+29.1,44,32,9.5),check=True)
        # Check the cradle against open approach volumes. These are design
        # reservations, not measurements of the user's plugs or ribbon.
        checks=[]
        for name,zone in [('ribbon-side-corridor',b.box(444,80,BASE_Z+8.1,20,30,32.4)),
                          ('USB-C-plug-access',b.box(440.1,70,BASE_Z+8.5,35,20,20)),
                          ('power-button-access',b.box(380,50,BASE_Z+8.5,65,14.9,20)),
                          ('USB-Ethernet-end-access',b.box(380,150.1,BASE_Z+8.5,64,30,20))]:
            for part,placed in printed_shapes:
                overlap=b.MGR.copy(placed.body)
                assert b.MGR.booleanOperation(overlap,zone.body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                volume=overlap.volume*1000
                assert volume<.000001,name+' blocked by '+part
            checks.append({'name':name,'printed_part_overlap_mm3':0})
        for x,y in COVER_HOLES:
            zone=b.cyl(x,y,BASE_Z+6.01,7.5,70)
            for part,placed in printed_shapes:
                overlap=b.MGR.copy(placed.body)
                assert b.MGR.booleanOperation(overlap,zone.body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                assert overlap.volume<.000000001,'Cover screw access blocked: '+part
        for x,y in MOUNTS:
            zone=b.cyl(x,y,BASE_Z+3.01,7.5,80)
            for part,placed in printed_shapes:
                overlap=b.MGR.copy(placed.body)
                assert b.MGR.booleanOperation(overlap,zone.body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                assert overlap.volume<.000000001,'Frame screw access blocked: '+part
        report['panel_connector_reservations_only']=True
        report['reinforcement']={'right_foot_roots_mm':[6,10,7],'lower_rail_mm':[3.4,79,5],'lip_top_above_backplate_mm':5,'original_screw_seats_and_holes':True,'port_openings_above_lip_preserved':True}
        report['slim_hood']={'outer_height_mm':40,'previous_height_mm':62,'bonnet_cad_height_mm':16.01,'bonnet_pcb_mm':[65,30.7,1.57],'pi_pcb_thickness_assumed_mm':1.6,'gpio_male_body_allowance_mm':3.0,'bare_stack_above_pi_underside_mm':20.61,'inner_roof_above_pi_underside_mm':32.2,'single_cable_allowance_not_measured':True,'riser':False,'cooler':False}
        report['cover_mounts']={'centres_mm':COVER_HOLES,'screws':'4 x M3 x 6',
            'nuts':'4 x M3, 5.8 mm AF pockets','independent_from_pi_screws':True,
            'tool_diameter_checked_mm':7.5,'hood_wall_mm':2.4,'hood_roof_mm':2.4,
            'hood_outer_body_mm':[80,99,40],'cover_required_cradle':'pi-flat-backplate.stl'}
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
        assert exp.execute(exp.createSTEPExportOptions(str(OUTPUT/'Pi-reinforced-hood-fit-assembly.step')))
        assert exp.execute(exp.createFusionArchiveExportOptions(str(OUTPUT/'Pi-reinforced-hood-fit-assembly.f3d')))
        report['status']='geometry_checked'
        report['total_print_volume_cm3']=sum(v['quantity']*v['volume_cm3'] for v in report['parts'].values())
        (OUTPUT/'verification.json').write_text(json.dumps(report,indent=2))
    except Exception:
        error=traceback.format_exc();(OUTPUT/'error.txt').write_text(error)
        adsk.core.Application.get().userInterface.messageBox(error)

