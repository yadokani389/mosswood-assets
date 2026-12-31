import bpy, sys, os
from pathlib import Path

import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import OUTPUT as folder
view=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(folder/'forest.blend'))
scene=bpy.context.scene
if os.getenv("MOSSWOOD_OPTIX")=="1":
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type="OPTIX"
    prefs.get_devices()
    for device in prefs.devices:
        device.use=device.type=="OPTIX"
    assert any(d.use for d in prefs.devices), "No OptiX GPU available"
    scene.cycles.device="GPU"
scene.camera=scene.objects[view]
scene.render.filepath=str(folder/(view+'.png'))
if view!='preview':
    scene.render.resolution_x=1280
    scene.render.resolution_y=720
    scene.cycles.samples=16
if len(sys.argv)>sys.argv.index('--')+2:
    frame=int(sys.argv[sys.argv.index('--')+2])
    scene.frame_set(frame)
    scene.render.resolution_x=768
    scene.render.resolution_y=432
    scene.cycles.samples=4
    scene.render.filepath=str(folder/f'frame-{sys.argv[-1]}-{view}.png')
assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
