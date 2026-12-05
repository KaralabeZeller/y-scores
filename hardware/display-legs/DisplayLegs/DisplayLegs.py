"""Replacement display legs: unchanged mounting bores, straight tool tunnel."""
import adsk.core, adsk.fusion
import importlib.util,json,traceback
from pathlib import Path
OUTPUT=Path(r"C:/Users/gfert/.codex/visualizations/2026/10/09/01a121ed-b389-7492-890d-b7620f4e3ce3/display-legs-clear-access")
def run(context):
    OUTPUT.mkdir(parents=True,exist_ok=True)
    try:
        source=Path(__file__).resolve().parents[2]/'petg-assembly/PetgAssembly/PetgAssembly.py'
        spec=importlib.util.spec_from_file_location('leg_backend',source)
        b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b);b.load_geometry()
        app=adsk.core.Application.get();doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name='Display support leg - lower screw tool access - print two'
        design=adsk.fusion.Design.cast(app.activeProduct);design.designType=adsk.fusion.DesignTypes.DirectDesignType
        root=design.rootComponent;scratch=root.occurrences.addNewComponent(adsk.core.Matrix3D.create());b.SCRATCH=scratch.component
        original=b.foot()
        # Begin beyond the 4 mm mounting flange: both original bores and seats remain intact.
        leg=original.cut(b.cyl(4.001,45,7,8.5,102,(1,0,0)))
        assert leg.body.isSolid and leg.body.lumps.count==1
        checks=[]
        def overlap(a,c):
            body=b.MGR.copy(a.body)
            assert b.MGR.booleanOperation(body,c.body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
            return body.volume*1000
        for y in (45,75):
            volume=overlap(leg,b.cyl(4.01,y,7,8,105,(1,0,0)))
            assert volume<1e-6,('tool',y,volume)
            checks.append({'hole_y_mm':y,'tool_diameter_mm':8,'access_length_mm':105,'overlap_mm3':volume})
        flange=b.box(-.01,-3.4,-.01,4.01,88.4,14.02)
        assert abs(overlap(leg,flange)-overlap(original,flange))<1e-5
        # Verify installed legs against the unchanged outer frames and panel locating pins.
        for side,x,stand_x in (('left',0,14),('right',320,480)):
            mounted=leg.moved(stand_x,0,4,-90,(0,1,0))
            assert overlap(mounted,b.frame(side).moved(x))<1e-6
            for px,py in b.PANEL_PIN_POINTS:
                assert overlap(mounted,b.cyl(x+px,py,0,b.PANEL_PIN_DIAMETER,b.PANEL_PIN_HEIGHT))<1e-6
        scratch.deleteMe()
        bb=leg.body.boundingBox;printable=leg.moved(-bb.minPoint.x*10,-bb.minPoint.y*10,-bb.minPoint.z*10)
        occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create());occ.component.name='display-leg-print-two'
        body=occ.component.bRepBodies.add(printable.body);body.name='display-leg-clear-access'
        bb=body.boundingBox;dims=[(getattr(bb.maxPoint,k)-getattr(bb.minPoint,k))*10 for k in 'xyz']
        exporter=design.exportManager
        opt=exporter.createSTLExportOptions(body,str(OUTPUT/'display-leg-clear-access.stl'));opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        assert exporter.execute(opt)
        assert exporter.execute(exporter.createSTEPExportOptions(str(OUTPUT/'Display-legs-clear-access.step')))
        assert exporter.execute(exporter.createFusionArchiveExportOptions(str(OUTPUT/'Display-legs-clear-access.f3d')))
        report={'status':'geometry_checked','interference_count':0,'parts':{'display-leg-clear-access':{'quantity':2,'print_bounds_mm':dims,'volume_cm3':body.volume}},'tool_access_checks':checks,'mounting_flange_unchanged':True,'hole_centres_local_mm':[[45,7],[75,7]],'bore_diameter_mm':3.4,'brace_tunnel_diameter_mm':8.5,'minimum_side_ligament_mm':2.75,'physical_load_testing':False}
        (OUTPUT/'verification.json').write_text(json.dumps(report,indent=2));app.activeViewport.fit()
    except Exception:
        err=traceback.format_exc();(OUTPUT/'error.txt').write_text(err);adsk.core.Application.get().userInterface.messageBox(err)
