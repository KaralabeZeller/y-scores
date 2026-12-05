"""Validate persisted STL topology, dimensions and volume against Fusion solids."""
from collections import Counter
import json
from pathlib import Path
import struct
import sys

folder=Path(sys.argv[1])
report=json.loads((folder/'verification.json').read_text())
assert report['interference_count']==0
results={}
for name,part in report['parts'].items():
    data=(folder/(name+'.stl')).read_bytes()
    count=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*count,(name,'invalid binary STL')
    triangles=[[tuple(round(a,5) for a in struct.unpack_from('<3f',data,84+i*50+12+j*12)) for j in range(3)] for i in range(count)]
    vertices=[v for t in triangles for v in t]
    bounds=[max(v[a] for v in vertices)-min(v[a] for v in vertices) for a in range(3)]
    # Faceted round mounting pads need not include their analytic extrema.
    # Allow 0.05 mm bounding error while retaining manifold/volume checks.
    assert all(abs(a-b)<.05 for a,b in zip(bounds,part['print_bounds_mm'])),(name,bounds)
    assert min(v[2] for v in vertices)>-.001,(name,'below bed')
    edges=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in triangles for i in range(3))
    directed=Counter((t[i],t[(i+1)%3]) for t in triangles for i in range(3))
    assert all(n==2 for n in edges.values()),(name,'non-manifold')
    assert all(directed[(a,b)]==directed[(b,a)] for a,b in directed),(name,'winding')
    volume=0
    for a,b,c in triangles:
        volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6000
    assert volume>0,(name,'inverted mesh')
    assert abs(volume-part['volume_cm3'])/part['volume_cm3']<.005,(name,'volume mismatch')
    results[name]={'triangles':count,'bounds_mm':bounds,'volume_cm3':volume,'status':'pass'}
    print(name,'PASS',bounds)
for name in ('Pi-reinforced-hood-fit-assembly.f3d','Pi-reinforced-hood-fit-assembly.step'):
    assert (folder/name).stat().st_size>1000,name
(folder/'mesh-validation.json').write_text(json.dumps(results,indent=2))
