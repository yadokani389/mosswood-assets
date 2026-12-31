import bpy, numpy as np, random
from math import sin,cos,pi,tau,sqrt,hypot,atan2,exp,floor
from mathutils import Vector as V
from functools import lru_cache

R=random.uniform
pick=random.choice
Z=V((0,0,1))

def clamp(x):
    return max(0.,min(1.,x))

def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)

def direction(a,z=0):
    return V((cos(a),sin(a),z))

@lru_cache(None)
def rgb(code):
    return V(tuple((v/255)**2.2 for v in bytes.fromhex(code)))

def mix(a,b,t):
    return a.lerp(b,clamp(t))

def end_grain():
    size=2048
    rng=np.random.default_rng(804)
    def layer(h,w):
        a=rng.random((h,w),dtype='f')-.5
        def interp(t,axis):
            x=np.arange(size,dtype='f')*t/size
            f=x%1
            f=f*f*(3-2*f)
            if axis==0:
                f=f[:,None]
            return np.take(a,x.astype(int),axis,mode='wrap')*(1-f)+np.take(a,x.astype(int)+1,axis,mode='wrap')*f
        a=interp(h,0)
        return interp(w,1)
    v,u=np.mgrid[:size,:size].astype('f')/size
    x,y=u-.453,v-.531
    a=np.arctan2(y,x)
    r=np.hypot(x,y)
    fleck=layer(1024,1024)+.77*layer(size,size)
    mottling=layer(6,6)+.59*layer(19,19)+.39*layer(71,71)+.28*layer(241,241)
    r=r*(1+.042*np.sin(2*a)+.021*np.cos(5*a)+.012*np.sin(9*a))+.009*mottling
    age=r*207+1.73*np.sin(35*r)+.27*np.sin(113*r)+.08*fleck
    late=(.5+.5*np.cos(tau*age))**4
    rays=np.cos(712*a+4*np.sin(43*a)+r*24)
    saw=layer(size,17)*.66+layer(409,9)*.34
    cracks=np.zeros_like(u)
    for angle in rng.uniform(-pi,pi,13):
        outer=rng.uniform(.25,.43)
        distance=np.abs(y*cos(angle)-x*sin(angle)+mottling*.005+.001*fleck)
        width=rng.uniform(.00065,.0032)*np.clip((r-outer)*9,0,1)
        cracks=np.maximum(cracks,np.clip((width-distance)*1200,0,1)*(x*cos(angle)+y*sin(angle)>0))
    sap=np.clip((np.hypot(u-.5,v-.5)-.392+mottling*.014)*28,0,1)
    tone=.69+.15*mottling+.09*fleck+.074*saw+.036*rays+.12*sap-.14*late-.47*cracks
    tone-=.16*np.exp(-r*r*5200)
    def image(suffix,data):
        im=bpy.data.images.new('End grain '+suffix,width=size,height=size,alpha=False)
        if suffix=='relief':
            im.colorspace_settings.name='Non-Color'
        im.pixels.foreach_set(np.dstack([data,np.ones_like(u)]).astype('f').ravel())
        im.pack()
        return im
    color=np.clip(np.stack((tone,tone+.04*sap,tone+.13*sap),axis=2),.05,1.)
    relief=.025*fleck+.016*saw-.034*late-.34*cracks
    dx,dy=[np.roll(relief,1,i)-np.roll(relief,-1,i) for i in [1,0]]
    normals=np.dstack([dx,dy,np.ones_like(dx)])
    return image('fiber',color),image('relief',normals/np.linalg.norm(normals,axis=2,keepdims=True)*.5+.5)

surfaces={
    'Granite':'rock_face_03',
    'Wet basalt':'rock_face_03',
    'Loam':'forest_ground_04',
    'Gravel':'dry_river_pebbles',
    'Moss':'mossy_rock',
    'Timber':'weathered_brown_planks',
    'Bark':'bark_brown_02',
}

def detail(name):
    from paths import MATERIALS
    asset=surfaces[name]
    folder=MATERIALS/asset
    size=2 if name in ('Moss','Gravel') else 4
    maps=[]
    for channel in ('diff','nor_gl','rough'):
        image=bpy.data.images.load(str(folder/f'{asset}_{channel}_{size}k.jpg'),check_existing=True)
        assert tuple(image.size)==(size*1024,)*2
        if channel!='diff':
            image.colorspace_settings.name='Non-Color'
        maps.append(image)
    return maps

def needles():
    rng=random.Random(912)
    pixels=np.zeros((512,256,4),'f')
    def stroke(x,y,dx,dy,r,tone):
        u=np.arange(max(0,int(x+min(dx,0)-r)),min(256,int(x+max(dx,0)+r+1)))
        v=np.arange(max(0,int(y+min(dy,0)-r)),min(512,int(y+max(dy,0)+r+1)))[:,None]
        t=np.clip(((u-x)*dx+(v-y)*dy)/(dx*dx+dy*dy),0,1)
        mask=(u-x-t*dx)**2+(v-y-t*dy)**2<(r*(1-.68*t))**2
        rows,cols=mask.nonzero()
        pixels[v[rows,0],u[cols]]=[tone,tone,.89*tone,1]
    stroke(128,2,0,499,5,.36)
    for i in range(30):
        y=20+i*16
        dx=(-1)**i*(.28+.72*sin(pi*y/512)**.72)*rng.uniform(68,111)
        dy=min(500-y,rng.uniform(37,89))
        stroke(128,y,dx,dy,3.2,.52)
        for j in range(29):
            t=(j+1)/31
            a=atan2(dy,dx)+(-1)**j*rng.uniform(.45,1.18)*(1-.5*t)
            s=min(504-y-dy*t,rng.uniform(14,34)*(1-.44*t))
            stroke(128+dx*t,y+dy*t,s*cos(a),s*sin(a),rng.uniform(1.8,3.5),rng.uniform(.52,1))
    assert .25<pixels[:,:,3].mean()<.8
    image=bpy.data.images.new('Hinoki needles',width=256,height=512,alpha=True)
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image

def material(name,rough,shape=None,depth=1):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    p=t.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=rough
    if name in ('Leaves','Needles'):
        p.inputs['Subsurface Weight'].default_value=.035
        p.inputs['Specular IOR Level'].default_value=.24
    def node(kind,x,y):
        n=t.nodes.new('ShaderNode'+kind)
        n.location=x,y
        return n
    color=node('VertexColor',-770,410)
    color.layer_name='Tint'
    out=color.outputs[0]
    if name=='Needles':
        texture=node('TexImage',-900,160)
        texture.image=needles()
        clip=node('Math',-350,-120)
        clip.operation='GREATER_THAN'
        clip.inputs[1].default_value=.39
        t.links.new(texture.outputs['Alpha'],clip.inputs[0])
        t.links.new(clip.outputs[0],p.inputs['Alpha'])
    if shape:
        if name=='End grain':
            a,b=end_grain()
        else:
            a,b,r=detail(name)
            tex=node('TexImage',-900,-520)
            tex.image=r
            if name in ('Wet basalt','Gravel'):
                scale=node('Math',-370,-530)
                scale.operation='MULTIPLY'
                scale.inputs[1].default_value=.60 if name=='Wet basalt' else .56
                t.links.new(tex.outputs[0],scale.inputs[0])
                t.links.new(scale.outputs[0],p.inputs['Roughness'])
            else:
                t.links.new(tex.outputs[0],p.inputs['Roughness'])
    if shape or name=='Needles':
        if shape:
            texture=node('TexImage',-900,160)
            texture.image=a
        mul=node('MixRGB',-350,350)
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1
        t.links.new(texture.outputs[0],mul.inputs[1])
        t.links.new(out,mul.inputs[2])
        out=mul.outputs[0]
    if shape:
        normal=node('TexImage',-900,-200)
        normal.image=b
        nm=node('NormalMap',-370,-140)
        t.links.new(normal.outputs[0],nm.inputs['Color'])
        t.links.new(nm.outputs[0],p.inputs['Normal'])
    t.links.new(out,p.inputs['Base Color'])
    return m

@lru_cache(None)
def group(name):
    c=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

def place(collection,data,position=(0,0,0),scale=(1,1,1),angle=0):
    o=bpy.data.objects.new(data.name,data)
    group(collection).objects.link(o)
    o.location=position
    o.scale=scale
    o.rotation_euler.z=angle
    return o

class Mesh:
    def __init__(self):
        self.v,self.f,self.c,self.uv=[],[],[],[]
    def add(self,p,c,uv=(0,0)):
        self.v.append(tuple(p))
        self.c.append((*c,1))
        self.uv.append(uv)
        return len(self.v)-1
    def join(self,a,b,closed=False):
        for j in range(0 if closed else 1,len(a)):
            self.f.append((a[j-1],a[j],b[j],b[j-1]))
    def data(self,name,mat):
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.v,[],self.f,shade_flat=False)
        m.materials.append(bpy.data.materials[mat])
        colors=m.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
        tint=np.asarray(self.c,'f')
        if mat in surfaces:
            tint[:,:3]=np.sqrt(tint[:,:3])*.73+.31
            if mat=='Granite':
                tint[:,:3]*=(.61,.86,.76)
            if mat=='Loam':
                green=tint[:,1]>tint[:,0]*1.07
                x,y,z=np.asarray(self.v,'f')[green].T
                patch=.5+.23*np.sin(1.7*x+np.cos(3*y))+.17*np.cos(2*y+.7*x)+.10*np.sin(5*x-3*y)
                tint[green,:3]*=np.column_stack((.36+.13*patch,.33+.29*patch,.24+.1*patch))
        colors.data.foreach_set('color',tint.ravel())
        if mat not in ('Leaves','Spindrift'):
            uv=m.uv_layers.new()
            indices=np.empty(len(m.loops),'i')
            m.loops.foreach_get('vertex_index',indices)
            coords=np.asarray(self.uv,'f')[indices]
            if mat in ('Granite','Loam'):
                m.materials.append(bpy.data.materials['Moss'])
                xyz=np.asarray(self.v,'f')[indices]
                tint=np.asarray(self.c,'f')[indices]
                starts=np.array([p.loop_start for p in m.polygons])
                green=np.add.reduceat(tint[:,1]-1.14*tint[:,0],starts)
                m.polygons.foreach_set('material_index',(green>0).astype('i'))
                normals=np.array([p.normal[:] for p in m.polygons])
                axis=np.abs(normals).argmax(axis=1)
                axis=np.repeat(axis,np.diff(np.r_[starts,len(indices)]))
                coords=xyz[:,:2].copy()
                coords[axis==0]=xyz[axis==0,1:]
                coords[axis==1]=xyz[axis==1,::2]
                coords/=2.7 if mat=='Granite' else 3.15
            uv.data.foreach_set('uv',coords.ravel())
        m.update()
        return m
    def tube(self,path,radii,col,n=7,flute=0,repeat=.65):
        pts=list(map(V,path))
        d=0
        axis=None
        for i,(p,r) in enumerate(zip(pts,radii)):
            along=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            if axis is None:
                axis=along.orthogonal().normalized()
            else:
                d+=(p-pts[i-1]).length
            cross=along.cross(axis).normalized()
            axis=cross.cross(along)
            ring=[]
            for j in range(n+1):
                a=tau*j/n
                ridge=sin(9*a+d*.52)+.48*sin(15*a-d)+.29*sin(31*a+d)
                point=p+(axis*cos(a)+cross*sin(a))*r*(1+flute*ridge)
                c=col*(.86+.14*sin(3*a)+flute*1.9*ridge)
                ring.append(self.add(point,c,(j/n*max(.25,round(tau*radii[0]/repeat)),d/(repeat*2))))
            if i:
                self.join(last,ring)
            else:
                self.f.append(tuple(reversed(ring[:-1])))
            last=ring
        self.f.append(tuple(last[:-1]))
