from craft import *

def shoot(m,p,vec,side,drop,col,n=5):
    for i in range(n+1):
        t=i/n
        width=(.06+.94*sin(pi*t)**.63)*(1 if i%2 else .86)
        pt=p+vec*t+Z*(drop*(.78*t-t*t))
        c=col*(.52+.66*t)
        row=[m.add(pt+side*width*j-Z*abs(j)*width*side.length*.52,c*(1 if j else 1.16)) for j in (-1,0,1)]
        if i:
            m.join(row,last)
        last=row

def fan(m,p,a,length,c,rich):
    for i in range(-3,4):
        q=direction(a+i*.286+R(-.13,.13),R(-.38,.32)+.16-.09*abs(i))
        s=length*R(.79,1.31)*(1-abs(i)*.13)
        drop=R(.48,.96)
        tint=c*R(.76,1.25)
        side=Z.cross(q)+Z*(.58*sin(a+4*i))
        steps=4 if rich else 2
        for j in range(steps+1):
            t=j/steps
            center=p+q*s*t+Z*s*drop*t*(.63-t)
            row=[m.add(center+side*s*.185*(2*u-1),tint*(.55+.68*t),(u,t)) for u in (0,1)]
            if j:
                m.join(row,last)
            last=row

def evergreen(index,stump=None):
    giant=stump is not None
    wood,leaf=Mesh(),Mesh()
    h=19.8 if giant else R(8,12.6)
    wide=2.46 if giant else R(.21,.38)
    col=rgb('705039' if giant else '704429')
    color=rgb('486a24' if giant else pick(['406338','607b38','345c39','4d7136','385c32']))
    lean=direction(R(0,tau))*R(.29,1.18)
    def center(t):
        if giant:
            return lean*t+V((.84*sin(8*t)-1.55*t+.32*sin(21*t),.32*sin(13*t),t*h))
        return lean*t+V((.13*sin(9*t),.12*sin(13*t),t*h))
    def radius_at(t):
        return wide*(1-t**1.56)*(.83+(.18 if giant else .97)*exp(-15*t))+.03
    count=82 if giant else 17
    points=[center(j/count) for j in range(count+1)]
    radii=[radius_at(j/count) for j in range(count+1)]
    points.insert(0,-Z*(2.8 if giant else 1.03))
    radii.insert(0,wide*(.61 if giant else 2.05))
    if giant:
        for i,(p,r) in enumerate(zip(points,radii)):
            ring=[]
            for k in range(161):
                a=tau*k/160
                b=a+.14*sin(.63*p.z+2*a)+.067*p.z
                swell=(.5+.5*cos(7*b+sin(3*b)))**3
                ridge=.08*sin(5*b)+.042*sin(19*b)+.022*sin(47*b)+.018*cos(81*b)
                scale=r*(1+ridge+.32*swell*exp(-max(0,p.z)*.33))
                q=p+direction(a)*scale
                c=col*(1+.28*sin(19*b)+.14*swell+.16*cos(47*b))
                moss=smooth((1.05-p.z+.93*wave(q.x,q.y))/1.7)
                ring.append(wood.add(q,mix(c,rgb('526024'),moss*.65),(k/10,p.z/1.1)))
            if i:
                wood.join(last,ring)
            else:
                wood.f.append(tuple(reversed(ring[:-1])))
            last=ring
        stump.v.extend(wood.v)
        stump.f.extend(wood.f)
        stump.f.append(tuple(last[:-1]))
        wood=Mesh()
    else:
        wood.tube(points,radii,col,24,.072,1.02)
        for i in range(7):
            f=direction(i*tau/7)
            wood.tube([Z*1.2,f*wide*1.1+Z*.25,f*wide*2.2-Z*.12,f*wide*2.9-Z*.58],[wide*.42,wide*.55,wide*.27,.025],col)
    many=40 if giant else 26
    for j in range(many):
        a=j*2.4+.5+R(-.52,.52)
        t=(.235 if giant else .31)+(.745 if giant else .67)*(j/many)
        if not giant and index%2==0:
            t=.32+.68*t
        p=center(t)
        q=direction(a)
        side=Z.cross(q)
        length=(8.38 if giant else h*.28)*(.15+(1-t)**.58)*R(.68,1.15)
        if giant and j<6:
            if sin(a)<-.32:
                continue
            length*=.87
        r=radius_at(t)*R(.21,.35)
        off=R(-.19,.28)
        bend=sin(j*3.7)
        path=[p,p+q*length*.21+Z*r*1.92,p+q*length*.44+side*off+Z*(r+.02),
              p+q*length*.73-side*off+Z*length*(.02+.12*bend),p+q*length+Z*length*(.13+.17*bend)]
        if giant:
            for k in range(1,5):
                path[k]+=side*length*.078*sin(2*j+k)+Z*length*.064*cos(3*j+k)
        wood.tube(path,[r*1.48,r,r*.68,r*.39,.014],col,12 if giant else 6,.051)
        for k in range(8 if giant else 5):
            base=path[1+k%3].lerp(path[2+k%3],.5+.42*sin(k*4+j))
            b=a+(-1)**k*R(.46,1.3)
            size=length*R(.19,.43)
            slope=R(.17,.52)
            if giant and k%3==1:
                slope-=.76
            tip=base+direction(b,slope)*size
            mid=base.lerp(tip,.52)+Z*size*(.035+.09*cos(k+j))
            wood.tube([base,mid,tip],[r*.36,r*.21,.009],col,7 if giant else 4)
            s=(1.04 if giant else .92)*R(.76,1.18)*(.63+.61*(1-t))
            c=color*R(.58,1.3)*(.64+t*.72)
            fan(leaf,tip,b,s,c,giant)
            fan(leaf,mid,b+(-1)**k*.62,s*.78,c*.78,giant)
            if k%2==0:
                fork=mid+direction(b-1.12,.26)*size*.55
                wood.tube([mid,fork],[r*.16,.005],col,4)
                fan(leaf,fork,b-1.12,s*.76,c*.83,False)
            if giant:
                fork=mid+direction(b+.88,-.38)*size*.74
                wood.tube([mid,fork],[r*.14,.006],col,5)
                fan(leaf,fork,b+.88,s*.94,c*1.03,True)
        fan(leaf,path[-1],a,length*.23+.29,color,giant)
        if giant and j<18:
            state=random.getstate()
            for k in range(5 if j%3 else 3):
                base=path[1].lerp(path[2],R(.36,1)) if k<2 else path[2].lerp(path[3],R(.08,.89))
                b=a+(-1)**k*R(.58,1.42)
                size=R(.94,2.16)
                joint=base+direction(b,-.32)*size*.63
                tip=joint+direction(b+.26,-.84)*size*.53
                wood.tube([base,joint,tip],[.096,.054,.007],col,6)
                c=color*R(.62,1.23)
                for n in range(5):
                    stem=joint.lerp(tip,n*.24)
                    angle=b+(-1)**n*R(.39,1.28)
                    end=stem+direction(angle,R(-.74,-.12))*size*(.54-.07*n)
                    wood.tube([stem,end],[.026,.004],col,4)
                    fan(leaf,end,angle,R(.82,1.31),c,False)
                fan(leaf,tip,b,1.17,c,True)
            random.setstate(state)
    state=random.getstate()
    for k in range(12):
        t=.88+.01*k
        tip=center(t)+direction(k*2.4,.68)*h*(.043-.003*k)
        wood.tube([center(t),tip],[radius_at(t)*.46,.005],col,5)
        fan(leaf,tip,k*2.4,h*(.109-.005*k),color,giant)
    random.setstate(state)
    name='Sennen sugi' if giant else ('Hinoki' if index%2 else 'Sugi')
    return wood.data(name+' • bole','Bark'),leaf.data(name+' • sprays','Needles')

def surface(x,y):
    p,_,_,_=ground.ray_cast(V((x,y,18)),-Z)
    return p.z if p else height(x,y)

def ancient():
    bpy.context.view_layer.update()
    from mathutils.bvhtree import BVHTree
    global ground
    vs,fs=[],[]
    for name in ('01 Ravine','02 Crags'):
        for ob in group(name).objects:
            if name=='02 Crags' and max(ob.scale)<.35:
                continue
            n=len(vs)
            vs.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
            fs.extend(tuple(j+n for j in f.vertices) for f in ob.data.polygons)
    ground=BVHTree.FromPolygons(vs,fs)
    base=V((4.14,7.26,surface(4.14,7.26)-.25))
    roots=Mesh()
    crown=evergreen(0,roots)
    roots.v=[V(v)+base for v in roots.v]
    face=V((0,-1,1)).normalized()
    def drape(xs,width,phase,parent=None):
        points=[]
        radii=[]
        for k in range(61):
            t=k/60
            x=np.interp(t,np.linspace(0,1,len(xs)),xs)+.08*sin(15*t+phase)
            u=(10.4 if parent is None else parent.y+parent.z)*(1-t)+3.22*t
            hit,n,_,_=ground.ray_cast(V((x,0,u)),-face)
            assert hit
            r=width*(1-.93*t)**1.12*(1+.137*sin(14*t+phase))
            target=hit+(face+n).normalized()*(.54*r-.36*t**10)
            target.z+=(min(target.z,height(x,target.y)-.21)-target.z)*smooth((t-.88)/.12)
            if parent is None:
                anchor=V((x,6.72-3.35*t,base.z+3.96-10*t))
                target=anchor.lerp(target,smooth((t-.01)/.34))
            else:
                target=parent.lerp(target,smooth(t/.19))
            points.append(target)
            radii.append(r)
        for _ in range(7):
            points=[points[0]]+[(a+2*b+c)/4 for a,b,c in zip(points,points[1:],points[2:])]+[points[-1]]
        assert points[-1].z<height(points[-1].x,points[-1].y),points[-1]
        roots.tube(points,radii,rgb('755437'),18,.135)
        return points
    for i,(w,xs,k,tip) in enumerate([
        (1.03,[3.81,2.46,1.67,1.15,1.25,.72,.41],26,2.16),
        (.63,[4.1,3.44,3.27,2.95,2.49,2.66,1.97],28,3.81),
        (.67,[4.4,4.78,4.52,4.02,4.32,5.12,5.6],26,3.33),
        (.92,[4.96,5.42,5.82,6.22,6.45,6.87,7.49],29,5.33),
        (.58,[5.16,5.93,6.44,7.05,7.68,7.7,8.12],34,6.63)]):
        limb=drape(xs,w,i)
        start=limb[k]
        drape([start.x,(start.x+tip)*.5+.26*sin(4*i),tip,tip-.21],w*.52,i+1,start)
    for i,(x,y,a) in enumerate([(2.26,5.23,.25),(4.1,4.56,-.32),(5.92,5.17,.8)]):
        data=scans('pine_roots',5500)[i%2].copy()
        center=surface(x,y)
        for v in data.vertices:
            u,t,h=v.co
            p=V((x,y,0))+direction(a)*u*1.36+direction(a+pi/2)*t
            level=sum(surface(p.x+du,p.y+dv) for du in (-.12,0,.12) for dv in (-.12,0,.12))/9
            p.z=max(center-.28,min(center+.28,level))+h*1.56-.055
            v.co=p
        import bmesh
        bm=bmesh.new()
        bm.from_mesh(data)
        outside=[v for v in bm.verts if v.co.z-surface(v.co.x,v.co.y)>.17]
        bmesh.ops.delete(bm,geom=outside,context='VERTS')
        bm.to_mesh(data)
        bm.free()
        data.update()
        assert data.polygons
        place('05 Grand cedar',data)
    root=fuse_cedar(roots,base)
    for m in crown:
        place('05 Grand cedar',m,base)
    moss_cover(root,base)

def fuse_cedar(roots,base):
    import bmesh
    data=bpy.data.meshes.new('Sennen sugi • living buttresses')
    data.from_pydata(roots.v,[],roots.f)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    obj=place('05 Grand cedar',data)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    data.remesh_voxel_size=.055
    assert bpy.ops.object.voxel_remesh()=={'FINISHED'}
    relax=obj.modifiers.new('Blend forks','SMOOTH')
    relax.factor=.74
    relax.iterations=9
    bpy.ops.object.modifier_apply(modifier=relax.name)
    simplify=obj.modifiers.new('Preserve ridges','DECIMATE')
    simplify.ratio=min(1,65000/len(data.loop_triangles))
    bpy.ops.object.modifier_apply(modifier=simplify.name)
    data=obj.data
    bm=bmesh.new()
    bm.from_mesh(data)
    stack=[max(bm.verts,key=lambda v:v.co.z)]
    while stack:
        v=stack.pop()
        if not v.tag:
            v.tag=True
            stack.extend(e.other_vert(v) for e in v.link_edges)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.tag],context='VERTS')
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(bpy.data.materials['Bark'])
    tint=data.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
    colors=[]
    coords=[]
    for v in data.vertices:
        x,y,z=v.co-base
        a=atan2(y,x)
        noise=wave(x*1.6,y*1.2+z*.27)
        moss=smooth(.47+.67*noise+.58*v.normal.z-.14*z+.28*wave(3*x,2*y)+.12*wave(8*x,7*y))
        bark=rgb('725039')*(.89+.17*sin(23*a+z)+.17*noise)
        dry=V([sqrt(c)*.77+.38 for c in bark])
        colors.append((*mix(dry,V((.23,.49,.072))*(.86+.28*noise),moss),1))
        coords.append((a*14/tau+.038*noise,z-.83*hypot(x,y)))
    rgba=np.asarray(colors,'f')
    tint.data.foreach_set('color',rgba.ravel())
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),bool))
    indices=np.empty(len(data.loops),'i')
    data.loops.foreach_get('vertex_index',indices)
    uv=np.asarray(coords,'f')[indices]
    first=np.repeat([f.loop_start for f in data.polygons],[f.loop_total for f in data.polygons])
    uv[:,0]+=14*np.round((uv[first,0]-uv[:,0])/14)
    data.uv_layers.new().data.foreach_set('uv',uv.ravel())
    assert not data.validate()
    print('Cedar remesh',len(data.loop_triangles))
    return obj

def moss_cover(root,base):
    from mathutils.bvhtree import BVHTree
    bark=BVHTree.FromPolygons([v.co for v in root.data.vertices],[f.vertices[:] for f in root.data.polygons])
    plants=scans('moss_01')
    rng=random.Random(220)
    verts,faces,uv=[],[],[]
    for _ in range(4200):
        a=rng.uniform(2.8,6.25)
        p=base+direction(a)*rng.uniform(1.9,4.72)
        p.z=14
        hit,n,_,_=max((bark.ray_cast(p,-Z),ground.ray_cast(p,-Z)),key=lambda h:h[0].z if h[0] else -100)
        if not hit or n.z<.38 or wave(hit.x,hit.y)<-.14:
            continue
        plant=rng.choice(plants[:7])
        rot=Z.rotation_difference(n)
        size=rng.uniform(4.2,9.8)
        if hit.z<channel(hit.y)[2]+.07:
            continue
        offset=len(verts)
        verts.extend(hit-n*.012+rot@v.co*size for v in plant.vertices)
        faces.extend(tuple(offset+j for j in f.vertices) for f in plant.polygons)
        uv.extend(tuple(loop.uv) for loop in plant.uv_layers.active.data)
    data=bpy.data.meshes.new('Moss on cedar and granite')
    data.from_pydata(verts,[],faces)
    data.uv_layers.new().data.foreach_set('uv',np.asarray(uv,'f').ravel())
    data.materials.append(plants[0].materials[0])
    place('05 Grand cedar',data)

def groves():
    templates=[evergreen(i) for i in range(6)]
    for x,y,h,a in [(17,1,1.72,2),(18.7,4.6,1.58,3),(15.7,8,1.65,4),(11,11,1.6,5),
                    (-10,11,1.46,2),(-13,9,1.54,4),(-15.8,4,1.65,1),(-5,16,1.41,0),(5.2,17,1.35,4)]:
        for m in templates[a]:
            place('06 High forest',m,(x,y,height(x,y)-.42),(1.64,1.64,h),a)
    sites=[]
    for i in range(1250):
        x,y=R(-21,21),R(-7,23)
        if radius(x,y)>.977 or edge(x,y)<1.95 or (y<10.5 and abs(x)<14.5) or (y<5 and abs(x)<16):
            continue
        if trail(x,y)[0]<2.31 or hypot(x-4.14,y-8.52)<5.2 or any(hypot(x-X,y-Y)<1.85 for X,Y in sites):
            continue
        sites.append((x,y))
        scale=R(.82,1.42)*(.52+.48*smooth((y+6)/13))
        a=R(0,tau)
        for m in pick(templates):
            place('06 High forest',m,(x,y,height(x,y)-.16),(scale*.99,scale*.99,scale),a)

    rng=random.Random(427)
    for i in range(36):
        a=pi*(1.05+.89*i/35)
        f=outline(a)*rng.uniform(.897,.969)
        x,y=21.55*f*cos(a),.75+reach(sin(a))*f*sin(a)
        if trail(x,y)[0]<2.12 or edge(x,y)<1.32 or -9.4<x<-.2 or 1.1<x<6.6:
            continue
        scale=rng.uniform(.45,.79) if abs(x)>10 else rng.uniform(.24,.37)
        for m in rng.choice(templates):
            place('06 High forest',m,(x,y,height(x,y)-.11),(scale,)*3,a)

    return templates

def maple(index,red):
    wood,leaf=Mesh(),Mesh()
    bark=rgb('594124')
    tint=rgb(pick(['ac5522','995025','bb6325']) if red else pick(['84a328','87a92d','a5b52e','599027']))
    def plume(p,a,s):
        for j in range(12):
            b=j*2.4
            dist=s*sqrt((j+.5)/12)
            v=p+direction(b)*dist+Z*(s*.27-.31*dist+R(-.058,.058))
            c=tint*R(.63,1.28)*(1.12-.34*dist/s)
            for k in range(5):
                theta=b+k*tau/5
                l=s*R(.31,.58)
                q=direction(theta,R(-.59,.12))*l
                d=Z.cross(q).normalized()*l*.28
                stem=leaf.add(v,c*.66)
                mid=leaf.add(v+q*.52+Z*.06,c)
                points=[leaf.add(v+q*t+d*w+Z*(.035 if t<.8 else 0),c*R(.83,1.21)) for w,t in [(-.64,.28),(-1,.65),(-.38,.54),(0,1),(.38,.54),(1,.65),(.64,.28)]]
                ring=[stem]+points
                for k in range(8):
                    leaf.f.append((mid,ring[k-1],ring[k]))
    def limb(p,a,l,z,r,level):
        end=p+direction(a,z)*l
        mid=p.lerp(end,.46)+direction(a+pi*.5,R(-.31,.51))*l*.21
        path=[p,p.lerp(mid,.65)-Z*l*.078,mid,mid.lerp(end,.58)+Z*l*.074,end]
        wood.tube(path,[r,r*.86,r*.75,r*.64,r*.49],bark,9 if level>0 else 5,.067)
        if level:
            limb(end,a+R(-.54,.5),l*R(.54,.8),R(.11,.57),r*.58,level-1)
            limb(mid,a+pick([-1,1])*R(.89,1.53),l*R(.62,.89),R(.22,.75),r*.51,level-1)
        else:
            plume(end,a,R(.54,.85))
            plume(mid,a,R(.43,.62))
    trunk=[(0,0,-.55),(-.14,.1,.34),(-.04,.16,.96),(.49,0,1.66),(.63,-.12,2.12),(1.26,0,2.57),(1.34,.18,3.22),(1.69,.3,3.61)]
    wood.tube(trunk,[.69,.454,.355,.32,.268,.205,.134,.073],bark,28,.101)
    for j in range(9):
        a=j*tau/9
        q=direction(a)
        wood.tube([V(trunk[2]),q*.37+Z*.25,q*.77+Z*.066,q*1.28-Z*.35],[.22,.21,.142,.035],bark,9,.086)
    for j in range(8):
        k=[3,4,4,5,5,6,7,7][j]
        limb(V(trunk[k]),j*2.4+R(-.23,.23),R(1.16,1.78),R(.22,.66),.175-(k-3)*.022,2)
    return wood.data('Momiji • fork','Bark'),leaf.data('Momiji • '+str(index),'Leaves')

def maples():
    types=[maple(i,i<2) for i in range(5)]
    for m in types[1]:
        place("07 Maples",m,(-9.27,1.66,height(-9.27,1.66)-.1),(.72,.72,1.06),-.18)
    sites=[(-11.14,-3.18,1.12,.13,0),(11.6,-2.4,.74,2.86,1),(-12.6,1.58,1.14,.75,3),(-10.24,3,.68,2.6,2),(-7.91,6.92,.47,2.5,4),(9.7,3.7,.68,3.1,2),(12,6.1,.82,2.71,3),(-8.9,8,.82,2,4),(6.28,8,.68,.09,3),(-10.9,-5.1,.38,3.6,4),(11.84,-4.48,.39,2.19,2),(-4.86,4.26,.32,2.3,3),(-9.2,6.3,.7,.22,4),(-12,4.7,.72,1.21,2),(-6.6,8.1,.86,1,3),(1.34,12,1.23,2,4),(-2.34,11.1,.98,3,4),(9.05,6.4,.78,1,3),(11.9,1.9,.58,2,2)]
    sites.extend([(7.5,8.5,1.1,2,4),(9.8,7.8,.82,4,2),(5.9,6,.69,0,3),
                  (-4.6,8,.71,3,2),(-5.25,9,.95,1,4),(10.91,-5.45,.7,2,2),
                  (-9.7,-6.7,.47,2,4),(8.7,-7.2,.49,1,3)])
    for x,y,s,a in [(-7.6,5,.57,2.6),(-5.8,9.65,.65,1.2),(-5,11.6,.74,2.4),
                    (7.15,4.84,.5,2.5),(8.65,7.2,.68,.7),(14.9,8.9,1.1,2.4),
                    (16.7,3.3,.93,1.2),(14,-7.7,.66,2.8),(-13.25,-8.66,.77,4.9)]:
        if trail(x,y)[0]>1.49 and edge(x,y)>.7:
            for m in types[2+int(abs(x))%3]:
                place('07 Maples',m,(x,y,height(x,y)-.12),(s,s,s),a)
    for x,y,s,a,i in sites:
        x*=1.435
        y*=1.32
        s*=1.38 if i==0 else 1.16
        if trail(x,y)[0]<1.88:
            x+=2.35 if x>0 else -2.35
        if radius(x,y)>.99 or trail(x,y)[0]<1.82:
            continue
        for m in types[i]:
            place('07 Maples',m,(x,y,height(x,y)-.08),(s,s,s),a)

    return types[2:]

def understory():
    ferns=scans('fern_02')
    pines=scans('pine_sapling_small',9400)
    for i in range(4700):
        x,y=R(-21,21),R(-16,17)
        if radius(x,y)>.988 or trail(x,y)[0]<1.82 or edge(x,y)<.19:
            continue
        if abs(x)<12.6 and -11.8<y<4.55 and edge(x,y)>1.36:
            continue
        if abs(y+6.1)<1.24 and -10.6<x<-4:
            continue
        hit,n,_,_=ground.ray_cast(V((x,y,24)),-Z)
        if not hit or n.z<.38 or hit.z<channel(y)[2] and edge(x,y)<.8:
            continue
        pine=i%21==0 and (y>5 or abs(x)>14) and edge(x,y)>1
        size=R(1.12,2.72) if not pine else R(1.4,3.45)
        data=pick(pines if pine else ferns if y<7 else ferns[::3])
        ob=place('08 Fern banks',data,hit-Z*.036*size,(size,)*3,R(0,tau))
        if not pine:
            ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.62).normalized()))

    for _ in range(1000):
        x,y=R(-10,14),R(3,13)
        if trail(x,y)[0]<1.72 or edge(x,y)<.22 or hypot(x-4.14,y-7.26)<1.82:
            continue
        hit,n,_,_=ground.ray_cast(V((x,y,24)),-Z)
        if hit and n.z>.42:
            size=R(1.36,2.95)
            ob=place('08 Fern banks',pick(ferns[::3]),hit-Z*.035,(size,)*3,R(0,tau))
            ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.65).normalized()))

    for i in range(520):
        x,y=R(-8.6,7.25),R(3.36,6.95)
        if trail(x,y)[0]<1.52 or edge(x,y)<.15 or -5.25<x<1.25:
            continue
        hit,n,_,_=ground.ray_cast(V((x,y,1.03)),V((0,1,-.23)),2.4)
        if hit and n.y<-.24 and trail(hit.x,hit.y)[0]>1.38:
            size=R(1.26,2.57)
            ob=place('08 Fern banks',pick(ferns[::3]),hit-n*.05,(size,)*3,R(0,tau))
            ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.53).normalized()))
    for i in range(560):
        y=R(-2,7.5)
        p,n,_,_=ground.ray_cast(V((12,y,R(1.28,5.9))),V((1,0,-.14)),7)
        if p and n.x<-.25 and trail(p.x,p.y)[0]>1.36:
            size=R(1.1,2.48)
            ob=place('08 Fern banks',pick(ferns[::3]),p-n*.04,(size,)*3,R(0,tau))
            ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.62).normalized()))

    for _ in range(670):
        x,y=R(-10,9),R(-10,10)
        if not (.18<edge(x,y)<1.65 or y>3.3 or 1.6<trail(x,y)[0]<2.5 and wave(x*.6,y*.7)>.08):
            continue
        for j in range(4):
            u,v=x+R(-.46,.46),y+R(-.46,.46)
            if trail(u,v)[0]<1.85 or edge(u,v)<.12 or hypot(u-3.3,v+2.57)<2.5:
                continue
            hit,n,_,_=ground.ray_cast(V((u,v,18)),-Z)
            if not hit or n.z<.33 or hit.z<channel(v)[2]:
                continue
            size=R(1.4,2.95) if not j else R(.65,1.75)
            ob=place('08 Fern banks',pick(ferns),hit-n*.034*size,(size,)*3,R(0,tau))
            ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.52).normalized()))

    for _ in range(620):
        x,z=R(-9,8),R(.4,10.5)
        hit,n,_,_=ground.ray_cast(V((x,2.8,z)),V((0,1,-.21)),12)
        if not hit or n.y>-.31 or n.z<-.12 or edge(hit.x,hit.y)<.05 or trail(hit.x,hit.y)[0]<1.8:
            continue
        size=R(1.12,3.21)
        ob=place('08 Fern banks',pick(ferns[::3]),hit-n*.026*size,(size,)*3,R(0,tau))
        ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.59).normalized()))

    rng=random.Random(76)
    for path in paths:
        for x,y,z in path[::3]:
            if wave(x*.76,y*.58)<rng.uniform(-.56,.28):
                continue
            angle=rng.uniform(0,tau)
            for j in range(5):
                q=direction(angle+.39*j)*rng.uniform(1.3,2.25)
                u,v=x+q.x,y+q.y
                if trail(u,v)[0]<1.11 or edge(u,v)<.13 or hypot(u-3.3,v+2.57)<2.55:
                    continue
                hit,n,_,_=ground.ray_cast(V((u,v,z+1.3)),-Z,2.1)
                if not hit or n.z<.51 or hit.z<channel(v)[2]:
                    continue
                size=rng.uniform(.51,1.17)
                ob=place('08 Fern banks',rng.choice(ferns[::3]),hit-n*.028*size,(size,)*3,rng.uniform(0,tau))
                ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.5).normalized()))

    for _ in range(460):
        y=rng.uniform(-11.3,5.2)
        cx,w,z=channel(y)
        x=cx+rng.choice((-1,1))*(w+rng.uniform(.22,1.12))
        if trail(x,y)[0]<1.36 or abs(y+6.1)<1.32:
            continue
        hit,n,_,_=ground.ray_cast(V((x,y,3.2)),-Z,4)
        if not hit or hit.z<z+.07 or n.z<.27:
            continue
        size=rng.uniform(.45,1.23)
        ob=place('08 Fern banks',rng.choice(ferns[::3]),hit-n*.028*size,(size,)*3,rng.uniform(0,tau))
        ob.rotation_euler.rotate(Z.rotation_difference(Z.lerp(n,.48).normalized()))

    for plant in group('08 Fern banks').objects:
        x,y,_=plant.location
        if not plant.data.name.startswith('fern'):
            continue
        if 0<x<7 and 3.1<y<7:
            plant.scale*=.55
        if edge(x,y)<.55 and y<2:
            plant.scale*=min(1,1.16/plant.scale.x)
        if trail(x,y)[0]<2.45:
            plant.scale*=min(1,max(.45,trail(x,y)[0]-.87)/plant.scale.x)

def meadow():
    blades=Mesh()
    rng=random.Random(866)
    for _ in range(21500):
        x,y=rng.uniform(-13,14),rng.uniform(-15,6)
        distance=trail(x,y)[0]
        if radius(x,y)>.93 or edge(x,y)<.25 or distance<.91 or hypot(x-3.3,y+2.57)<2.2:
            continue
        patch=wave(x*.85,y*.69)
        if patch<rng.uniform(-1,.34):
            continue
        p,n,_,_=ground.ray_cast(V((x,y,3.8)),-Z,4.4)
        if not p or n.z<.61 or p.z<channel(y)[2] or p.z>height(x,y)+.3:
            continue
        broad=(patch>.02 or p.z>.76) and rng.random()<.32
        col=mix(rgb('1c5020'),rgb('80a526'),rng.uniform(.06,.89))
        tuft=min(rng.uniform(.096,.193)*(1+.42*patch),(distance-.74)/2.12)
        for j in range(8):
            q=direction(j*2.4+3*x)
            h=tuft*rng.uniform(.72,1.28)
            reach=h*rng.uniform(.82,1.65)
            if broad:
                shoot(blades,p-Z*.022,q*reach+Z*h*(.21+.063*j),Z.cross(q)*reach*.19,h*1.26,col,5)
            else:
                base=p+q*rng.uniform(.012,.074)-Z*.026
                side=Z.cross(q)*rng.uniform(.002,.006)
                joint=base+q*reach*.38+Z*h*.78
                a=blades.add(base-side,col*.23)
                b=blades.add(base+side,col*.31)
                c=blades.add(joint+side*.69,col*.86)
                d=blades.add(joint-side*.69,col*.72)
                tip=blades.add(base+q*reach+Z*h,col*1.2)
                blades.f.extend([(d,c,b,a),(tip,c,d)])
    sedges=blades.data('Meadow • woodland groundcover','Leaves')
    sedges.normals_split_custom_set_from_vertices([(v.normal+Z*1.45).normalized() for v in sedges.vertices])
    place('08 Fern banks',sedges)
    litter=Mesh()
    for path in paths:
        for (x,y,_),(u,v,_) in zip(path,path[1:]):
            side=V((y-v,u-x,0)).normalized()
            for sign in [-1,1]:
                p=V((x,y,0))+side*sign*R(.74,1.16)
                if trail(p.x,p.y)[0]<.83 or edge(p.x,p.y)<.42:
                    continue
                p.z=height(p.x,p.y)
                if R(0,1)<.32:
                    s=R(.035,.136)
                    rock(*p,s,s*.74,s*.53,bare=s<.085)
                for j in range(4):
                    q=direction(R(0,tau))
                    a=p+q*.042+Z*.016
                    b=Z.cross(q)*.006
                    c=pick([rgb('ce8436'),rgb('ae733a'),rgb('deb45a')])
                    litter.f.append(tuple(litter.add(w,c) for w in (a-b,a+b,a+q*R(.07,.15))))
    place('08 Fern banks',litter.data('Needles','Leaves'))
    gravel=Mesh()
    for bank,side in [(-10.6,1),(-7.6,-1),(-4.7,1),(-2.1,-1),(.7,1),(2.4,-1),(4.1,1)]:
        for _ in range(135):
            y=rng.gauss(bank,.62)
            cx,w,level=channel(y)
            x=cx+side*(w-rng.gauss(.29,.32)-.22*cos(4*y))
            if trail(x,y)[0]<1.18:
                continue
            p,n,_,_=ground.ray_cast(V((x,y,level+.42)),-Z,1.05)
            if not p or n.z<.66 or p.z>level+.13 or p.z>height(x,y)+.075:
                continue
            radius_xy=.025+.13*rng.random()**2
            along=n.cross(direction(rng.uniform(0,pi))).normalized()*radius_xy
            across=n.cross(along)*rng.uniform(.54,.93)
            up=n*radius_xy*rng.uniform(.39,.76)
            tone=rng.choice(['e6d7ba','b5aa93','c6c5b7','949897','716e61'])
            col=rgb(tone)*rng.uniform(.86,1.36)
            for k,(z,r) in enumerate([(-.72,.63),(.14,1),(.84,.62)]):
                row=[]
                for j in range(7):
                    a=j*tau/7
                    q=p+up*z+(along*cos(a)+across*sin(a))*r*rng.uniform(.83,1.14)
                    row.append(gravel.add(q,col*(.75+.36*z),(q.x+.4*q.z,q.y+.6*q.z)))
                if k:
                    gravel.join(last,row,True)
                else:
                    gravel.f.append(tuple(reversed(row)))
                last=row
            gravel.f.append(tuple(last))
    place('02 Crags',gravel.data('Shingle • gravel bars','Wet basalt'))

def foothills(edge_points,trees,maples):
    rng=random.Random(195)
    mesh=Mesh()
    from mathutils.bvhtree import BVHTree
    for i in range(56):
        row=[]
        distance=.58*i+.018*i*i+.14*max(0,i-30)**2
        for p in edge_points:
            outward=V((p.x,p.y-.75,0)).normalized()
            q=p+outward*distance
            x,y=q.xy
            fold=wave(x*.093,y*.081)
            ridge=wave(.032*x,.037*y)
            slope=smooth(distance/18)
            high=smooth((distance-18)/48)
            elevation=5+6*fold+3*ridge+high*(14+13*ridge+6*fold)
            rough=1.24*wave(.28*x,.3*y)+.34*wave(x,y)
            q.z=p.z*(1-smooth(distance/7))+slope*elevation+smooth(distance/3)*rough
            shade=.84+.19*fold+.18*wave(x*.43,y*.44)
            col=mix(rgb('66533e'),rgb('496327'),smooth(shade-.12))
            row.append(mesh.add(q,col*(.4+.63*shade)))
        if i:
            mesh.join(row,last,True)
        last=row
    land=BVHTree.FromPolygons(mesh.v,mesh.f)
    place('10 Woodland',mesh.data('Woodland slopes','Loam'))
    from valley import scree
    ferns=scans('fern_02')
    pines=scans('pine_sapling_small',9400)
    sites=[]
    for i in range(1750):
        x,y=rng.uniform(-55,55),rng.uniform(-55,55)
        d=hypot(x,y)
        if radius(x,y)<1.05 or d>54:
            continue
        hit,n,_,_=land.ray_cast(V((x,y,60)),-Z)
        if not hit:
            continue
        a=rng.uniform(0,tau)
        if i<700 and n.z>.68 and all(hypot(x-u,y-v)>5.4 for u,v in sites):
            sites.append((x,y))
            scale=rng.uniform(.76,1.73)
            if y<-16 and abs(x)<8:
                scale*=.43
            scale*=.54+.46*smooth(hypot(x+17,y+13)/6)
            parts=rng.choice(maples if i%6==0 else trees)
            height_scale=scale*rng.uniform(.85,1.35)
            for part in parts:
                place('10 Woodland',part,hit-Z*.38,(scale,scale,height_scale),a).name='Woodland tree'
        elif d<39:
            size=rng.uniform(.58,2.25)
            if n.z<.75 or i%3==0:
                ob=place('10 Woodland',rng.choice(scree),hit-Z*.34*size,(size,size*.83,size*.78),a)
            else:
                ob=place('10 Woodland',rng.choice(pines if i%7==0 else ferns),hit-Z*.08,(size*1.6,)*3,a)
            ob.name='Woodland bank'
    assert len(sites)>70
    distant=[]
    for i in range(3):
        trunk,crown=Mesh(),Mesh()
        h=11+2*i
        trunk.tube([Z*z for z in (-1,2,h)],[.48,.31,.02],rgb('634837'),6)
        for k in range(33):
            t=k/34
            p=Z*(h*(.16+.84*t))
            fan(crown,p,2.4*k+i,(3.9-2.85*t)*R(.76,1.22),rgb('365638')*(.57+t),False)
        distant.append((trunk.data('Ridge cedar','Bark'),crown.data('Ridge foliage','Needles')))
    for _ in range(460):
        x,y=rng.uniform(-86,86),rng.uniform(-86,86)
        d=hypot(x,y)
        if not 34<d<86 or wave(.12*x,.12*y)<-.49:
            continue
        hit,n,_,_=land.ray_cast(V((x,y,60)),-Z)
        if hit and n.z>.53:
            s=rng.uniform(.6,1.62)
            a=rng.uniform(0,tau)
            for part in rng.choice(distant):
                place('10 Woodland',part,hit,(s,s,s),a).name='Woodland ridge'

def fallen_cedar():
    log=scans('dead_tree_trunk',8400)[0]
    trunk=place('08 Fern banks',log,(-8.75,-3.08,-.1),(1.09,1.53,1.52),.35)
    trunk.rotation_euler.y=.23
    bpy.context.view_layer.update()
    local=trunk.matrix_world.inverted()
    moss=scans('moss_01')
    rng=random.Random(325)
    for i in range(47):
        x=rng.uniform(-10.07,-8.18)
        y=-3.03+(x+8.75)*.36+rng.uniform(-.13,.13)
        hit,p,n,_=trunk.ray_cast(local@V((x,y,2)),local.to_3x3()@-Z)
        if hit:
            size=rng.uniform(3,6)
            ob=place('08 Fern banks',rng.choice(moss[:7]),trunk.matrix_world@p-Z*.016,(size,)*3,rng.uniform(0,tau))
            ob.rotation_euler.rotate(Z.rotation_difference(local.to_3x3().transposed()@n))
