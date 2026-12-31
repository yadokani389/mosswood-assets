from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from valley import *

def verify_routes(scene):
    deps=bpy.context.evaluated_depsgraph_get()
    hits={}
    worst=0
    for path in paths:
        for i,(x,y,h) in enumerate(path):
            a,b,_=path[max(0,i-1)]
            c,d,_=path[min(i+1,len(path)-1)]
            across=V((b-d,c-a,0)).normalized()
            for off in (-.65,-.32,0,.32,.65):
                pos=V((x,y,h))+across*off
                hit,point,_,_,obj,_=scene.ray_cast(deps,pos+Z*2,-Z,distance=2.5)
                assert hit,(x,y,off)
                hits[obj.data.name]=hits.get(obj.data.name,0)+1
                assert obj.name in {'Kokedama • forest floor','Inset trail flags','Old cypress • footbridge'}, (obj.name,pos)
                worst=max(worst,abs(point.z-h))
    print('Route samples',hits,'largest vertical difference',worst)

    assert worst<.14
    bridge=scene.objects['Old cypress • footbridge']
    for k in range(25):
        for off in [-.65,0,.65]:
            hit,point,_,_,obj,_=scene.ray_cast(deps,(-7.4+(k-12)*.233,-6.1+off,2),-Z)
            assert hit and obj==bridge,(k,off,obj)
    print('All 25 boards pass at center and both sides')


if __name__=='__main__':
    area=flat=0
    for i in range(-230,231):
        for j in range(-180,260):
            x,y=i/10,j/10
            if radius(x,y)>1:
                continue
            area+=.01
            if edge(x,y)>.54 and height(x,y)<.65 and abs(x)<12 and -11<y<5:
                flat+=.01
    print('Horizontal footprint',round(area,2),'m², low basin',round(flat,2),'m² before props')
    for path in paths:
        length=sum(hypot(a-x,b-y) for (x,y,_),(a,b,_) in zip(path,path[1:]))
        error=max(abs(height(x,y)-z) for x,y,z in path)
        print('Path',round(length,2),'m, maximum height error',round(error,3),'min bank clearance',round(min(edge(x,y) for x,y,z in path),2))
        assert error<.06

    bpy.ops.wm.open_mainfile(filepath=str(Path(__file__).resolve().parent.parent/'output/forest.blend'))
    scene=bpy.context.scene
    bpy.context.view_layer.layer_collection.children['09 Studio'].exclude=True
    verify_routes(scene)
    floor_mesh=scene.objects['Kokedama • forest floor']
    flags=scene.objects['Inset trail flags'].data
    bases=[f for f in flags.polygons if f.normal.z<-.95 and len(f.vertices)==10]
    assert bases
    for face in bases:
        p=face.center
        hit,q,_,_=floor_mesh.ray_cast(p+Z,-Z)
        assert hit and q.z>p.z,(p,q)
    print('Embedded flagstone bases',len(bases))
