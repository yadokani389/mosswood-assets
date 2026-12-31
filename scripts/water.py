from valley import *

def water_material():
    m=material('Current',.195)
    m.surface_render_method='BLENDED'
    t=m.node_tree
    p=t.nodes.get('Principled BSDF')
    p.inputs['IOR'].default_value=1.333
    p.inputs['Transmission Weight'].default_value=.19
    t.links.new(next(n for n in t.nodes if n.type=='VERTEX_COLOR').outputs['Alpha'],p.inputs['Alpha'])
    n=512
    v,u=np.mgrid[:n,:n]/n
    rng=np.random.default_rng(366)
    f=np.zeros_like(v)
    for i in range(88):
        a,b=rng.integers(-22,23),rng.integers(4,38)
        f+=np.sin(tau*(a*u+b*v)+rng.uniform(0,tau)+1.8*np.sin(tau*(3*u-v)+i)+.7*np.cos(tau*(2*u+5*v)-i))/hypot(a,b)
    dx,dy=[np.roll(f,1,i)-np.roll(f,-1,i) for i in [1,0]]
    vec=np.dstack([dx*1.24,dy*1.32,np.ones_like(v)])
    vec=.5+.5*vec/np.linalg.norm(vec,axis=2,keepdims=True)
    image=bpy.data.images.new('Downstream ripples',width=n,height=n,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(np.dstack([vec,np.ones_like(u)]).astype('f').ravel())
    image.pack()
    uv=t.nodes.new('ShaderNodeTexCoord')
    shift=t.nodes.new('ShaderNodeMapping')
    tex=t.nodes.new('ShaderNodeTexImage')
    tex.image=image
    normal=t.nodes.new('ShaderNodeNormalMap')
    for node,x in zip([uv,shift,tex,normal],[-1420,-1150,-850,-380]):
        node.location=(x,-160)
    t.links.new(uv.outputs['UV'],shift.inputs[0])
    t.links.new(shift.outputs[0],tex.inputs[0])
    t.links.new(tex.outputs[0],normal.inputs['Color'])
    t.links.new(normal.outputs[0],p.inputs['Normal'])
    for k in range(49):
        shift.inputs['Location'].default_value[1]=k/48
        shift.inputs['Location'].keyframe_insert('default_value',index=1,frame=k)

def animate(mesh,name,mat,motion):
    obj=place('03 Water',mesh.data(name,mat))
    obj.shape_key_add(name='Rest')
    base=np.asarray(mesh.v,dtype='f')
    a,b=np.asarray(motion,dtype='f').transpose(1,0,2)
    for j in range(4):
        key=obj.shape_key_add(name='Flow '+str(j),from_mix=False)
        phase=j*pi/2
        key.data.foreach_set('co',(base+a*cos(phase)+b*sin(phase)).astype('f').ravel())
        for k in range(49):
            key.value=max(0,cos(k*tau/48-phase))**2
            key.keyframe_insert(data_path='value',frame=k)
    return obj

def sheet(t,y):
    cx,w,z=channel(y)
    x=cx+w*t
    drop=0
    for start,span,h in falls[:-3]:
        if start-.28<y<start+span+.35:
            k=(y-start)/span
            drop=smooth((k+.28)*4)*smooth((1.3-k)*3.5)*min(1,h)
            y-=drop*.42
            z+=drop*.23*wave(4*x,3*y)
            break
    return V((x,y,z+.009*sin(y*17+3*sin(x*3))+.006*wave(x*3,y*5))),drop

def landing(t,start):
    return .66+.19*sin(6.4*t+start)+.096*sin(13*t-1.8*start)

def cascades(mesh,motion):
    rng=random.Random(906)
    for start,run,h in falls[-3:]:
        top,wide,z1=channel(start+run)
        foot,lower,z0=channel(start)
        bounds=[-1,-.74,-.28,.09,.61,1]
        for i in range(14):
            sheet=i<5
            if sheet:
                center=(bounds[i]+bounds[i+1])*.5
                width=(bounds[i+1]-bounds[i])*.546
            else:
                center=rng.uniform(-.97,.97)
                width=rng.uniform(.026,.08)
            seed=rng.uniform(0,tau)
            leap=0 if sheet else rng.uniform(.06,.34)
            segments=28 if sheet else 6
            for k in range(61):
                t=k/60
                row=[]
                for j in range(segments+1):
                    f=2*j/segments-1
                    lane=center+width*f
                    fluting=sin(21*lane+start)+.44*sin(41*lane-start)
                    breakup=sin(seed+19*t+6*f)*sin(seed*5+12*t+9*f)
                    throw=landing(lane,start)+leap
                    neck=1-.083*sin(pi*t)+.04*breakup*t
                    x=top+(foot-top)*t+lane*(wide+(min(lower,wide*1.1)-wide)*t)*neck
                    x+=.12*sin(7*lane+start)*t+.14*sin(seed)*sin(pi*t)+.061*breakup*t*t
                    y=start+run+.18-(run+.18+throw)*t+.043*fluting+.065*t*t*breakup
                    z=z1-(z1-z0+.21)*t*t+.019*fluting+.045*t*t*breakup-.057*exp(-t*48)
                    p=V((x,y,z))
                    aeration=clamp(.22+.19*fluting+.43*t+.16*cos(9*lane)+.32*breakup*t)
                    c=mix(rgb('244342'),rgb('accac9'),aeration)
                    row.append(mesh.add(p,c,(lane*wide*.86,17.3-(run+throw)*t*.29-(z1-z)*.23)))
                    veil=1-abs(f)**4
                    opacity=(.56+.47*aeration+.16*breakup)*(.41+.59*veil)
                    mesh.c[-1]=(*c,clamp(opacity if sheet else opacity*.74))
                    phase=seed-6*pi*t+fluting+.7*breakup
                    amp=V((.033,.038,.065))*(.11+.89*t)
                    motion.append((amp*sin(phase),amp*cos(phase)))
                if k:
                    mesh.join(row,last)
                last=row

def river():
    water_material()
    m=Mesh()
    motion=[]
    stones=[(o.location.x,o.location.y,o.scale.x) for o in group('02 Crags').objects
            if o.data.name.startswith('Polished basalt') and o.location.z+o.scale.z>channel(o.location.y)[2]-.02]
    last=None
    for y in np.linspace(-15.23,17.13,601).tolist():
        if any(start+.002<y<start+span-.16 for start,span,h in falls[-3:]):
            last=None
            continue
        cx,w,z=channel(y)
        nearby=[(x,sy-y,r) for x,sy,r in stones if -r-.12<sy-y<r*3.2]
        row=[]
        for j in range(81):
            t=(j/40-1)*(1+.31/max(w,.55))
            if y>6:
                p,drop=V((cx+w*t,y,z+.018*wave(cx+w*t,y))),0
            else:
                p,drop=sheet(t,y)
            depth=clamp((z-height(p.x,y))/.83)
            c=mix(rgb('699775'),rgb('10473b'),depth**.62)
            c*=.88+.16*wave(p.x*.6,y*.7)
            boil=wave(p.x*5,p.y*6)
            froth=drop*clamp(.62+.29*sin(t*19+y*2)+.26*boil+.14*sin(t*62-y*4))
            for lip,_,_ in falls[-3:]:
                impact=exp(-((lip-y-landing(t,lip)-.12*boil)/.54)**2)
                froth=max(froth,impact*clamp(1.08+.54*boil-.52*abs(t)))
            for sx,down,r in nearby:
                dx=abs(p.x-sx)
                if dx>1.6*r:
                    continue
                wake=abs(dx-r*.86+.16*down+.045*boil)
                strength=smooth((down+r)/r)*smooth(1.05-down/(3.2*r))
                froth=max(froth,strength*exp(-(wake/.071)**2)*(.55+.43*boil))
            c=mix(c,rgb('c3e4e1'),froth)
            row.append(m.add(p,c,((p.x-cx)*.42,y*.38)))
            m.c[-1]=(*c,min(.988,.31+.56*depth+.74*froth))
            phase=y*6.9+1.52*sin(3.1*p.x+.4*y)+.62*sin(6*p.x)+drop*boil
            amp=V((.024*drop,-.073*drop,.008+.046*drop))
            motion.append((amp*sin(phase),amp*cos(phase)))
        if last:
            m.join(last,row)
        last=row
    cascades(m,motion)
    animate(m,'River • jade current','Current',motion)
    foam=Mesh()
    spray=[]
    for start,run,h in falls:
        heavy=h>1
        for j in range(2260 if heavy else 185):
            d=R(.21,1.29) if heavy else R(.08,.66)
            y=start-d
            cx,w,z=channel(y)
            t=R(-.93,.93)
            x=cx+w*t*(1-.16*d)
            if heavy:
                if abs(t+.21 if start<8 else t-.17)<.105:
                    continue
                x=cx+w*t*.94
            impact=exp(-((d-landing(t,start))/.32)**2)
            r=R(.005,.027)*(1.22-.6*d)*(1 if heavy else .48)
            air=heavy and j%3==0
            if air:
                r*=.44
            phase=R(0,tau)
            rise=impact*R(.034,.24) if heavy else 0
            p=V((x,y,z+(.017+rise if not air else R(.08,.62)*(.35+.8*impact))))
            if not heavy:
                p.z-=.012
            move=V((.092*sin(7*t),-.17,.28 if air else .034+rise*.54))
            a=move*sin(phase)
            b=move*cos(phase)
            b.z*=-1
            ids=[]
            for off in [(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)]:
                offset=V(off)*r
                if not air:
                    offset.x*=1.65
                    offset.z*=.33+.57*impact
                ids.append(foam.add(p+offset,rgb('def7f0')*R(.72,1.02)))
                spray.append((a,b))
            for k in range(4):
                foam.f.extend([(ids[k-1 if k else 3],ids[k],ids[4]),(ids[k],ids[k-1 if k else 3],ids[5])])
    animate(foam,'Falls • whitewater','Spindrift',spray)
    for x,y,z,w,d,h in [
        (-3.26,7.71,.67,.53,.74,1.29),(-3.53,7.34,.33,.42,.55,.69),
        (-.8,7.64,.49,.51,.77,1.08),(-1.25,7.94,.72,.26,.36,1.16),
        (-.98,10.41,2.8,.37,.6,1.41),(-2.65,10.33,2.49,.58,.78,1.18),
        (-1.22,13.41,4.96,.42,.72,1.68),(.59,13.55,5.06,.56,.68,1.01)]:
        rock(x,y,z,w,d,h,0)
    for y,run,h in falls[-3:]:
        cx,w,z=channel(y+run)
        split=-.21 if y<8 else .17
        x=cx+w*split
        lip=y+.49*run
        rock(x,lip+.22,z-h*.8,.37,.46,min(.61,h*.2),.67)
        rock(x+.21,lip-.18,z-h*.8,.29,.33,min(.55,h*.21),1.3)
        x=cx
        for off,size in [(-.84,.46),(-.28,.31),(.54,.35),(.9,.42)]:
            rock(x+off*w,y+run-.18,z-size*.69,size,size*.94,size*.83,off)
    rock(-.27,15.95,10.02,1.54,.84,1.1,.3)
    rock(1.38,16.18,10.01,1.53,.69,1.36,-.2)
    mist=bpy.data.materials.new('Plunge mist')
    mist.use_nodes=True
    tree=mist.node_tree
    tree.nodes.remove(tree.nodes.get('Principled BSDF'))
    scattering=tree.nodes.new('ShaderNodeVolumeScatter')
    coordinates=tree.nodes.new('ShaderNodeTexCoord')
    distance=tree.nodes.new('ShaderNodeVectorMath')
    distance.operation='DISTANCE'
    distance.inputs[1].default_value=(.5,.5,.5)
    fade=tree.nodes.new('ShaderNodeMapRange')
    fade.inputs['From Max'].default_value=.49
    fade.inputs['To Min'].default_value=1.04
    fade.inputs['To Max'].default_value=0
    tree.links.new(coordinates.outputs['Generated'],distance.inputs[0])
    tree.links.new(distance.outputs['Value'],fade.inputs['Value'])
    tree.links.new(fade.outputs[0],scattering.inputs['Density'])
    scattering.inputs['Color'].default_value=(.77,.95,1,1)
    tree.links.new(scattering.outputs[0],tree.nodes.get('Material Output').inputs['Volume'])
    for y,span,h in falls[-3:]:
        cx,w,z=channel(y)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=(cx,y-.43,z+.14))
        ob=bpy.context.object
        ob.name='Plunge mist'
        ob.scale=(w*1.18,1.04,.67)
        ob.data.materials.append(mist)
        for collection in list(ob.users_collection):
            collection.objects.unlink(ob)
        group('09 Studio').objects.link(ob)
    haze=mist.copy()
    haze.name='Canopy air'
    haze.node_tree.nodes.get('Map Range').inputs['To Min'].default_value=.037
    air=ob.copy()
    air.data=ob.data.copy()
    air.data.materials[0]=haze
    air.name='Canopy air'
    air.location=(3,15,11)
    air.scale=(23,13,15)
    group('09 Studio').objects.link(air)
