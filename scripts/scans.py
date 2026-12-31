from pathlib import Path
from mesh import *
from mathutils import Matrix
import bmesh

from paths import MATERIALS as library

@lru_cache(None)
def scans(name,budget=None):
    source=next((library/name).glob('*.gltf'))
    assert bpy.ops.import_scene.gltf(filepath=str(source))=={'FINISHED'}
    if name in ('fern_02','moss_01'):
        nodes=bpy.data.materials[name].node_tree.nodes
        color=next(n for n in nodes if n.type=='TEX_IMAGE' and 'diff' in n.image.name)
        arm=next(n.image for n in nodes if n.type=='TEX_IMAGE' and 'arm' in n.image.filepath)
        w,h=arm.size
        if name=='moss_01':
            for node in nodes:
                if node.type=='TEX_IMAGE':
                    node.image.scale(1024,1024)
                    node.image.pack()
            w,h=arm.size
            bpy.data.materials[name].surface_render_method='DITHERED'
        rgba=np.empty((w*h,4),'f')
        arm.pixels.foreach_get(rgba.ravel())
        mask=rgba[:,1]<.95

        color.image.pixels.foreach_get(rgba.ravel())
        if name=='moss_01':
            mask=rgba[:,1]>.063
            rgba[:,:3]*=1.48
        assert .015<mask.mean()<.5, mask.mean()
        rgba[:,3]=mask
        color.image=bpy.data.images.new(name+' cutout',width=w,height=h,alpha=True)
        color.image.pixels.foreach_set(rgba.ravel())
        color.image.pack()
    results=[]
    for obj in sorted(bpy.context.selected_objects,key=lambda o:o.name):
        if obj.type=='MESH':
            data=obj.data
            if name.startswith('rock') and budget:
                joined=bmesh.new()
                joined.from_mesh(data)
                bmesh.ops.remove_doubles(joined,verts=joined.verts[:],dist=.00001)
                boundary=[edge for edge in joined.edges if edge.is_boundary]
                if boundary:
                    bmesh.ops.holes_fill(joined,edges=boundary,sides=3)
                joined.to_mesh(data)
                joined.free()
            if budget and len(data.loop_triangles)>budget:
                dec=obj.modifiers.new('Distance','DECIMATE')
                dec.ratio=budget/len(data.loop_triangles)
                deps=bpy.context.evaluated_depsgraph_get()
                data=bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
            if name.startswith('rock'):
                lo,hi=V(obj.bound_box[0]),V(obj.bound_box[6])
                data.transform(Matrix.Diagonal([2/d for d in hi-lo]+[1]) @ Matrix.Translation(-(lo+hi)/2))
            data.validate()
            if name.startswith('rock') and budget:
                reduced=bmesh.new()
                reduced.from_mesh(data)
                assert not any(e.is_boundary for e in reduced.edges),obj.name
                reduced.free()
                data.materials[0]=bpy.data.materials[name]
            data.name=obj.name
            assert data.uv_layers.active
            results.append(data)
        bpy.data.objects.remove(obj,do_unlink=True)
    assert results
    return results

@lru_cache(None)
def stone_detail(source,scale):
    data=source.copy()
    material=source.materials[0]
    albedo=next(n.image for n in material.node_tree.nodes if n.type=='TEX_IMAGE' and 'diff' in n.image.name)
    w,h=albedo.size
    pixels=np.empty((h,w,4),'f')
    albedo.pixels.foreach_get(pixels.ravel())
    layer=data.uv_layers.active.data
    uv=np.empty((len(layer),2),'f')
    layer.foreach_get('uv',uv.ravel())
    u,v=(uv%1*[w,h]).astype(int).T
    color=pixels[v,u].copy()
    color[:,:3]=np.clip(np.sqrt(color[:,:3])*(.73,1.04,1.2)+(.13,.18,.22),0,1)
    xyz=np.array([v.co[:] for v in data.vertices])
    slope=np.array([v.normal.z for v in data.vertices])
    x,y,z=xyz.T
    patch=.21*np.sin(6*x+3*y)+.15*np.cos(7*y-4*z)+.14*np.sin(12*z+5*x)
    patch+=.16*np.cos(11*x-13*y+18*z)*np.sin(15*y+6*z)
    growth=np.clip(.19+.58*slope+.32*z+1.48*patch,0,1)
    cover=growth[[loop.vertex_index for loop in data.loops],None]
    color[:,:3]*=(.36,.62,.81)*(1-cover)+cover*(.205,.575,.079)
    tint=data.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER')
    tint.data.foreach_set('color',color.ravel())
    triangles=np.array([t.loops[:] for t in data.loop_triangles])
    a,b,c=uv[triangles].transpose(1,0,2)
    ab,ac=b-a,c-a
    area=.5*np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]).sum()
    meters=sqrt(sum(p.area for p in data.polygons)/area)
    data.uv_layers.active.data.foreach_set('uv',(uv*(meters*scale/2.7)).astype('f').ravel())
    data.materials[0]=bpy.data.materials['Granite']
    return data
