"""Standalone PSU strap cradle without external mounting ears."""
import adsk.core, adsk.fusion
import importlib.util,json,traceback
from pathlib import Path
OUTPUT=Path(r"C:/Users/gfert/.codex/visualizations/2026/10/09/01a121ed-b389-7492-890d-b7620f4e3ce3/psu-standalone")
SOURCE=Path(__file__).resolve().parents[2]/'petg-assembly/PetgAssembly/PetgAssembly.py'
def run(context):
    OUTPUT.mkdir(parents=True,exist_ok=True)
    try:
        spec=importlib.util.spec_from_file_location('psu_geometry_backend',SOURCE)
        b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
        app=adsk.core.Application.get()
        doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name='Standalone PSU holder - no mounting attachments'
        design=adsk.fusion.Design.cast(app.activeProduct)
        design.designType=adsk.fusion.DesignTypes.DirectDesignType
        root=design.rootComponent
        s=b.box(0,0,0,244,150,3)
        for x in (45,190):s=s.fuse(b.box(x,15,3,10,120,5))
        for x in (62,186):
            for y in (10,126):s=s.cut(b.box(x,y,-.1,14,5,3.2))
        for x in range(86,174,11):s=s.cut(b.box(x,25,-.1,5,100,3.2))
        assert s.body.isSolid and s.body.lumps.count==1
        occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name='psu-standalone-holder'
        body=occ.component.bRepBodies.add(s.body);body.name='psu-standalone-holder'
        bb=body.boundingBox
        dims=[(getattr(bb.maxPoint,k)-getattr(bb.minPoint,k))*10 for k in 'xyz']
        assert all(abs(a-c)<1e-6 for a,c in zip(dims,(244,150,8)))
        exp=design.exportManager
        opt=exp.createSTLExportOptions(body,str(OUTPUT/'psu-standalone-holder.stl'))
        opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        assert exp.execute(opt)
        assert exp.execute(exp.createSTEPExportOptions(str(OUTPUT/'PSU-standalone-holder.step')))
        assert exp.execute(exp.createFusionArchiveExportOptions(str(OUTPUT/'PSU-standalone-holder.f3d')))
        report={'status':'geometry_checked','interference_count':0,'parts':{'psu-standalone-holder':{'quantity':1,'print_bounds_mm':dims,'volume_cm3':body.volume}},'strap_width_mm':12,'strap_count':2,'psu_envelope_assumed_mm':[210,115,55],'physical_fit_verified':False,'external_mounting_ears':False,'hood_included':False}
        (OUTPUT/'verification.json').write_text(json.dumps(report,indent=2))
        app.activeViewport.fit()
    except Exception:
        err=traceback.format_exc();(OUTPUT/'error.txt').write_text(err)
        adsk.core.Application.get().userInterface.messageBox(err)
