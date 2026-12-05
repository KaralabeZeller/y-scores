"""Arrange twelve closed spacer meshes using the verified 9 mm spacer profile."""
from pathlib import Path
from collections import Counter
import json, math, struct

ROOT=Path(r"C:/Users/gfert/.codex/visualizations/2026/10/09/01a121ed-b389-7492-890d-b7620f4e3ce3")
source=ROOT/"pi-flat-backplate-m3x16/pi-spacer-9mm.stl"
out=ROOT/"spacer-height-set"
out.mkdir(parents=True,exist_ok=True)
data=source.read_bytes()
n=struct.unpack_from("<I",data,80)[0]
assert len(data)==84+50*n
base=[[struct.unpack_from("<3f",data,96+50*i+12*j) for j in range(3)] for i in range(n)]
alltris=[]; parts=[]
for row,h in enumerate((7,8,9)):
    for col in range(4):
        ts=[[tuple((v[0]+16*col,v[1]+16*row,v[2]*h/9)) for v in tri] for tri in base]
        edges=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in ts for i in range(3))
        directed=Counter((t[i],t[(i+1)%3]) for t in ts for i in range(3))
        assert all(c==2 for c in edges.values())
        assert all(directed[(a,b)]==directed[(b,a)] for a,b in directed)
        verts=[v for t in ts for v in t]
        bounds=[(min(v[k] for v in verts),max(v[k] for v in verts)) for k in range(3)]
        assert abs(bounds[2][0])<1e-6 and abs(bounds[2][1]-h)<1e-6
        volume=sum(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]) for a,b,c in ts)/6
        expected=math.pi*(5**2-1.7**2)*h
        assert abs(volume-expected)/expected<.005
        # Assert each spacer is one connected mesh shell.
        graph={}
        for a,b in edges:
            graph.setdefault(a,set()).add(b);graph.setdefault(b,set()).add(a)
        seen=set(); todo=[next(iter(graph))]
        while todo:
            v=todo.pop()
            if v in seen:continue
            seen.add(v);todo.extend(graph[v]-seen)
        assert len(seen)==len(graph)
        parts.append({"height_mm":h,"row":row+1,"column":col+1,"bounds_mm":bounds,"volume_mm3":volume,"closed_connected_shell":True})
        alltris.extend(ts)
# Rectangular bounds are disjoint; twelve independent printable shells.
for i,a in enumerate(parts):
    for b in parts[i+1:]:
        assert any(a["bounds_mm"][k][1]<b["bounds_mm"][k][0] or b["bounds_mm"][k][1]<a["bounds_mm"][k][0] for k in (0,1))
path=out/"spacers-7-8-9mm-four-each.stl"
with path.open("wb") as f:
    f.write(b"12 spacers; 4 each 7/8/9 mm; OD10 bore3.4; rows ascending Y".ljust(80,b" "))
    f.write(struct.pack("<I",len(alltris)))
    for a,b,c in alltris:
        u=[b[k]-a[k] for k in range(3)];v=[c[k]-a[k] for k in range(3)]
        normal=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        length=math.sqrt(sum(x*x for x in normal));assert length>0
        f.write(struct.pack("<12fH",*(x/length for x in normal),*a,*b,*c,0))
assert path.stat().st_size==84+50*len(alltris)
(out/"validation.json").write_text(json.dumps({"parts":parts,"count":12,"outer_diameter_mm":10,"bore_diameter_mm":3.4,"layout_pitch_mm":16,"overall_bounds_mm":[58,41.99868,9],"status":"passed"},indent=2))
print(path)
print("PASS: 12 closed connected spacers; four each at 7, 8, 9 mm; all flat on bed; no overlaps.")
