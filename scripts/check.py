import bpy, json, struct, math, hashlib, sys
from mathutils import Vector
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import ROOT as root, MATERIALS, OUTPUT
from mesh import surfaces
from survey import verify_routes

path=OUTPUT/'forest.glb'
inventory={entry['name']:entry for entry in json.loads((root/'assets/polyhaven/sources.json').read_text())}
for name in set(surfaces.values()):
    entry=inventory[name]
    assert entry['license']=='CC0 1.0'
    for item in entry['maps'].values():
        source=MATERIALS/Path(item['file']).relative_to('assets/polyhaven')
        assert hashlib.sha256(source.read_bytes()).hexdigest()==item['sha256'],source
with path.open('rb') as f:
    magic, version, length, size, kind = struct.unpack('<4s4I', f.read(20))
    assert (magic, version, length) == (b'glTF', 2, path.stat().st_size)
    g = json.loads(f.read(size))
assert not g.get('cameras') and 'KHR_lights_punctual' not in g.get('extensionsUsed', [])
assert all('mesh' in n for n in g['nodes'])
for mesh in g['meshes']:
    for p in mesh['primitives']:
        mat=g['materials'][p['material']]
        scanned=mat['name'].startswith(('dead_tree_trunk','rock_moss_set_', 'pine_roots_', 'moss_01', 'pine_sapling_small_', 'fern_02'))
        required={'POSITION','NORMAL','TEXCOORD_0' if scanned else 'COLOR_0'}
        assert required <= p['attributes'].keys(), mesh['name']
        if mat['name']=='Needles':
            assert 'TEXCOORD_0' in p['attributes'] and 'baseColorTexture' in mat['pbrMetallicRoughness']
            assert mat['alphaMode']=='MASK' and mat['doubleSided']
        if scanned:
            assert 'normalTexture' in mat and {'baseColorTexture','metallicRoughnessTexture'} <= mat['pbrMetallicRoughness'].keys(),mat['name']
        assert 'material' in p and p.get('mode',4)==4
for m in g['materials']:
    if m['name'] in surfaces:
        assert 'normalTexture' in m and {'baseColorTexture','metallicRoughnessTexture'} <= m['pbrMetallicRoughness'].keys()
    print(m['name'], m['pbrMetallicRoughness'], m.get('normalTexture'))
assert all('bufferView' in image and 'uri' not in image for image in g['images'])
assert next(m for m in g['materials'] if m['name']=='fern_02')['alphaMode']=='MASK'
assert next(m for m in g['materials'] if m['name']=='moss_01')['alphaMode'] in ('MASK','BLEND')
assert any('normalTexture' in m for m in g['materials'])
bpy.ops.wm.read_factory_settings(use_empty=True)
assert bpy.ops.import_scene.gltf(filepath=str(path)) == {'FINISHED'}
scene=bpy.context.scene
scene.view_layers[0].update()
assert len(scene.objects)==len(g['nodes'])
verify_routes(scene)
for name,asset in surfaces.items():
    m=next(mat for mat in g['materials'] if mat['name']==name)
    size=1024*int(inventory[asset]['resolution'][:-1])
    pbr=m['pbrMetallicRoughness']
    for slot in [pbr['baseColorTexture'],m['normalTexture'],pbr['metallicRoughnessTexture']]:
        texture=g['textures'][slot['index']]
        if 'sampler' in texture:
            sampler=g['samplers'][texture['sampler']]
            assert all(sampler.get(key,10497)==10497 for key in ('wrapS','wrapT'))
        label=g['images'][texture['source']]['name']
        assert label.startswith(asset+'_') and tuple(bpy.data.images[label].size)==(size,size),label
    print(name,asset,size,'px, source hashes and repeat sampling verified')
for m in bpy.data.meshes:
    assert len(m.polygons) and not m.validate(verbose=True), m.name
    assert all(math.isfinite(x) for v in m.vertices for x in v.co)
corners=[o.matrix_world @ Vector(v) for o in scene.objects if not o.name.startswith("Woodland") for v in o.bound_box]
slopes=scene.objects['Woodland slopes'].data
park={tuple(v.co) for v in scene.objects['Kokedama • forest floor'].data.vertices}
assert len(park.intersection(tuple(v.co) for v in slopes.vertices))==640
assert scene.objects['Woodland slopes'].dimensions.x>300
dims=[round(max(axis)-min(axis),3) for axis in zip(*corners)]
assert 25<dims[0]<55 and 20<dims[1]<50 and 12<dims[2]<35, dims
print('Reimport OK',dims, 'objects',len(scene.objects),'meshes',len(bpy.data.meshes),'materials',len(bpy.data.materials),'triangles',sum(len(o.data.loop_triangles) for o in scene.objects),'unique',sum(len(m.loop_triangles) for m in bpy.data.meshes))

assert len(g['animations'])==1
clip=g['animations'][0]
assert len(clip['channels'])==2 and all(c['target']['path']=='weights' for c in clip['channels'])
for sampler in clip['samplers']:
    times=g['accessors'][sampler['input']]
    assert times['min']==[0] and times['max']==[2],times
print('Clip',clip['name'], '2 seconds')
water=next(m for m in g['materials'] if m['name']=='Current')
assert water['alphaMode']=='BLEND' and 'normalTexture' in water
import numpy as np
for name in ['River • jade current','Falls • whitewater']:
    obj=scene.objects[name]
    if name.startswith('River'):
        colors=obj.data.color_attributes[0]
        alpha=np.empty(len(colors.data)*4,'f')
        colors.data.foreach_get('color',alpha)
        a=alpha[3::4]
        print('Water opacity',a.min(),a.max())
        assert a.min()<.4 and a.max()>.85
    frames=[]
    for frame in [0,12,48]:
        scene.frame_set(frame)
        ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        xyz=np.empty(len(ob.data.vertices)*3,'f')
        ob.data.vertices.foreach_get('co',xyz)
        frames.append(xyz.reshape(-1,3))
    moved=np.linalg.norm(frames[0]-frames[1],axis=1)
    seam=np.max(np.abs(frames[0]-frames[2]))
    print(name,'vertices moving over 1 mm',int(sum(moved>.001)),'max displacement',moved.max(),'loop error',seam)
    assert (moved>.001).mean()>.25 and seam<.0001

if '--render' in sys.argv:
    with bpy.data.libraries.load(str(path.with_suffix('.blend'))) as (src,dst):
        dst.objects=['ground','Sunbreak','Skylight','Bounce','Gap in the canopy']
        dst.worlds=['Morning']
    for obj in dst.objects:
        scene.collection.objects.link(obj)
    scene.camera=dst.objects[0]
    scene.world=dst.worlds[0]
    scene.frame_set(13)
    scene.render.engine='CYCLES'
    scene.cycles.samples=6
    scene.cycles.use_denoising=True
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=960
    scene.render.resolution_y=540
    scene.render.filepath=str(path.parent.parent/'output/import.png')
    assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
