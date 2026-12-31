from pathlib import Path
import bpy

import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import OUTPUT as folder
bpy.ops.wm.open_mainfile(filepath=str(folder/'forest.blend'))
scene=bpy.context.scene
scene.frame_end=48
water=bpy.data.materials['Current'].node_tree
water.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=0
tex=next(n for n in water.nodes if n.type=='TEX_IMAGE')
water.links.remove(tex.inputs[0].links[0])
for obj in scene.objects:
    obj.select_set(obj.type=='MESH' and obj.name not in bpy.data.collections['09 Studio'].objects and obj.visible_get() and not obj.hide_render)
meshes=bpy.context.selected_objects
assert meshes and all(o.type=='MESH' for o in meshes)
assert all(i.packed_file for i in bpy.data.images if i.type=='IMAGE')
print('Exporting',len(meshes),'nodes',len({o.data for o in meshes}),'meshes')
assert bpy.ops.export_scene.gltf(
    filepath=str(folder/'forest.glb'), export_format='GLB',
    use_selection=True, export_apply=False, export_yup=True,
    export_cameras=False, export_lights=False, export_animations=True, export_morph=True, export_morph_normal=True,
    export_animation_mode="SCENE", export_anim_scene_split_object=False, export_frame_range=True, export_force_sampling=True,
    export_vertex_color='ACTIVE', export_normals=True,
    export_materials='EXPORT', export_texcoords=True,
) == {'FINISHED'}
