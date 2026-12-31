from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import ROOT as root, MATERIALS, OUTPUT
from valley import *

start=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
random.seed(5225)
for name,rough,shape,depth in [('Granite',.83,1,1.1),('Loam',.94,1,1.6),('Bark',.89,.25,1.8),('Timber',.72,.25,.8),('End grain',.68,1,.48)]:
    material(name,rough,shape,depth)
material('Leaves',.79)
material('Needles',.83)
material('Moss',.86,1)
material('Wet basalt',.26,1,.42)
material('Gravel',.42,1)
material('Spindrift',.34)
boundary=terrain()
crags()
from water import river
river()
scene.frame_start=0
scene.frame_end=47
scene.render.fps=24
scene.frame_set(0)
random.seed(332)
from craft import furniture,bridge,trails
furniture()
bridge()
trails()
from forest import ancient,groves,meadow,foothills
ancient()
random.seed(292)
trees=groves()
from forest import maples,understory,fallen_cedar
random.seed(37)
deciduous=maples()
random.seed(224)
understory()
random.seed(198)
meadow()
near_stones()
fallen_cedar()
foothills(boundary,trees,deciduous)

world=bpy.data.worlds.new('Morning')

scene.world=world
tree=world.node_tree
bg=tree.nodes.get('Background')
bg.inputs[0].default_value=(.38,.51,.68,1)
env=tree.nodes.new('ShaderNodeTexEnvironment')
env.image=bpy.data.images.load(str(MATERIALS/'mossy_forest/mossy_forest_2k.hdr'))
tree.links.new(env.outputs[0],bg.inputs[0])
bg.inputs[1].default_value=.51
lightpath=tree.nodes.new('ShaderNodeLightPath')
mixnode=tree.nodes.new('ShaderNodeMixShader')
sky=tree.nodes.new('ShaderNodeBackground')
sky.inputs[0].default_value=(1.74,1.42,1.22,1)
tree.links.new(lightpath.outputs[0],mixnode.inputs[0])
tree.links.new(bg.outputs[0],mixnode.inputs[1])
tree.links.new(sky.outputs[0],mixnode.inputs[2])
tree.links.new(mixnode.outputs[0],tree.nodes.get('World Output').inputs[0])
sun=bpy.data.lights.new('Sunbreak','SUN')
sun.energy=14.8
sun.angle=.027
sun.color=(1,.78,.46)
ob=place('09 Studio',sun,(8,3,16))
ob.rotation_euler=V((-.77,.4,-1.33)).to_track_quat('-Z','Y').to_euler()

def fill(name,pos,aim,power,size,color):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power
    data.shape="DISK"
    data.size=size
    data.color=color
    lamp=place("09 Studio",data,pos)
    lamp.rotation_euler=(V(aim)-V(pos)).to_track_quat("-Z","Y").to_euler()

fill("Skylight",(-3,2,11),(-1,8,3),1340,7,(.84,.94,1))
fill("Gap in the canopy",(8.4,3,9),(2,8,3),1850,4,(1,.78,.42))
fill("West sky",(-12,-1,12),(-15,9,5),1420,9,(.66,.83,1))
fill("East sky",(14,0,14),(15,10,6),1350,8,(.75,.88,1))
fill("Ridge light",(9,12,14),(3,6,3),4500,4,(1,.8,.46))
fill("Rim bounce",(0,-24,1),(0,-12,0),1850,16,(1,.78,.52))
fill("East opening",(11,-3,8),(12,5,2),1840,6,(1,.84,.56))
fill("Bounce",(-6,-10,6),(0,4,3),1260,10,(1,.91,.75))

def camera(name,p,target,lens):
    cam=bpy.data.cameras.new(name)
    cam.lens=lens
    obj=place('09 Studio',cam,p)
    obj.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return obj

scene.camera=camera('preview',(2.8,-34,28),(0,1.3,4.75),30)
camera('overview',(-7,-29,76),(0,5,4),26)
camera('ground',(-5.28,-6.1,2),(.11,8,4.49),17.54)
camera('water',(-6.2,.8,1.34),(-1.6,9,3.08),21)
camera('bark',(.97,.74,2.41),(4.1,7.9,4.99),24)
camera('rear',(22,36,27),(0,1,6),32)
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.max_bounces=6
scene.cycles.volume_bounces=1
scene.cycles.use_denoising=True
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.resolution_percentage=100
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.cycles.samples=24
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.filepath='//preview.png'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.file.pack_all()
out=OUTPUT
out.mkdir(exist_ok=True)
assert bpy.ops.wm.save_as_mainfile(filepath=str(out/'forest.blend')) == {'FINISHED'}
objs=[o for o in scene.objects if o.type=='MESH' and o.name not in group('09 Studio').objects]
print('Saved in',time.monotonic()-start,'seconds, objects',len(objs),'meshes',len({o.data for o in objs}),'triangles',sum(len(o.data.loop_triangles) for o in objs),'unique',sum(len(m.loop_triangles) for m in {o.data for o in objs}))
