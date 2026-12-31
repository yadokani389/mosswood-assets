from mesh import *
from scans import scans
from bisect import bisect_right

from routes import trail, paths

course=[(-15.25,-1.5,.04),(-14.5,-1.83,1.61),(-13.35,-2.42,2.48),
        (-11.7,-4.67,2.65),(-10.62,-6.42,2.09),(-9,-7.89,1.68),
        (-7.4,-7.65,1.6),(-6.1,-7.4,1.54),(-4.5,-7.46,1.67),
        (-2.34,-8.22,1.59),(-.6,-7.85,1.49),(.9,-6.58,1.88),
        (2.8,-4.73,3.37),(4.65,-3.6,4.14),(5.91,-3.04,3.4),
        (7.1,-2.35,2.58),(8.65,-2.38,2.23),(9.7,-2.18,2.14),
        (10.86,-1.62,1.92),(12.04,-.72,1.89),(13.1,-.58,1.65),
        (14.44,-.36,1.59),(16.48,.59,1.23),(17.15,.74,.02)]
falls=[(-12.13,.55,.158),(-8.89,.48,.177),(-3.83,.48,.106),(.39,.67,.146),
       (6.8,1.54,2.68),(9.42,1.21,2.15),(12.06,2.14,5.38)]

@lru_cache(8192)
def channel(y):
    i=max(0,min(len(course)-2,bisect_right(course,(y,100))-1))
    a,b,c,d=course[max(0,i-1)],course[i],course[i+1],course[min(len(course)-1,i+2)]
    t=clamp((y-b[0])/(c[0]-b[0]))
    def cubic(j):
        return b[j]+.5*t*(c[j]-a[j]+t*(2*a[j]-5*b[j]+4*c[j]-d[j]+t*(3*(b[j]-c[j])+d[j]-a[j])))
    z=-.637+.004*y
    for start,run,h in falls:
        z+=h*(1-(1-clamp((y-start)/run))**2.65)
    return cubic(1),cubic(2),z

def wave(x,y):
    return .46*sin(2.17*x+sin(y*2.6))+.37*sin(2*y+.83*x)+.17*sin(5*x-5*y)

def edge(x,y):
    cx,w,_=channel(y)
    return abs(x-cx)-w

def height(x,y):
    cx,w,z=channel(y)
    bank=abs(x-cx)-w
    noise=wave(x,y)
    slope=smooth((y-4.45+noise*.43+.12*x)/10.2)
    side=smooth((abs(x+.45)-10.85+1.09*sin(.4*y)+.62*noise)/8.85)
    crown=exp(-((x-4.35)**2/11+(y-8.45)**2/6))
    ridge=side*smooth((y+11)/10)*(5.3+1.6*sin(.41*x+.73*y)+.63*noise)
    ridge+=slope*(7.1+2.85*sin(.49*x+.31*y)+noise+3.6*smooth((-x-3)/6)+4*smooth((y-16)/6))
    land=.27+.056*noise+.064*sin(x*.8+y*.76)+ridge+1.8*crown+.25*smooth((-y-9)/4)
    rear=smooth((radius(x,y)-.82)/.18)*smooth((abs(x)-4)/4+(y-13)/3)
    land=land*(1-.29*rear)+.24*rear
    d,h=trail(x,y)
    land+=(h+.014*noise-.022*d-land)*smooth((2.28-d)/1.11)
    if y<-15.25 or y>17.15:
        return land
    if y>6.25:
        land=max(land,z+.54+.29*noise-(max(0,bank-1.32)*2.55))
    depth=.29+.44*smooth((w-1.45)/2.23)+.09*noise
    if y<1:
        depth=min(depth,.245+.097*noise+.055*sin(x*3+y))
    cut=z-depth*(.36+.64*smooth(-bank/1.17))
    return cut+(land-cut)*smooth((bank+.24+.125*noise)/(.94+.24*smooth(y-5)))

def outline(a):
    return 1+.023*sin(5*a+.8)+.018*cos(9*a)+.014*sin(17*a)+.009*sin(31*a)

def reach(dy):
    return 23.6 if dy>0 else 17.68

def radius(x,y):
    return hypot(x/21.55,(y-.75)/reach(y-.75))/outline(atan2((y-.75)/reach(y-.75),x/21.55))

def terrain():
    m=Mesh()
    n=640
    for i in range(182):
        row=[]
        for j in range(n):
            a=tau*j/n
            r=(i+.4)/181.4*outline(a)
            x,y=21.55*r*cos(a),.75+reach(sin(a))*r*sin(a)
            z=height(x,y)
            f=.52+wave(x*.63,y*.63)*.44+.22*wave(2*x,2*y)+R(-.19,.19)
            c=mix(rgb('314f24'),rgb('84a23c'),f)
            c=mix(c,rgb('454329'),.57*smooth((z-.42)/1.6))
            c=mix(c,rgb('6c6147'),smooth((.21-edge(x,y))*3))
            d,_=trail(x,y)
            tread=smooth((.625+.135*wave(x,y)+R(-.076,.076)-d)/.315)
            earth=mix(rgb('795a44'),rgb('9d8b64'),.38+f*.32+R(-.2,.21))
            c=mix(c,earth,tread*(.24+.76*smooth((hypot(x-3,y+3)-5)/4)))
            bed=mix(rgb('203e34'),rgb('817656'),f)
            c=mix(c,bed,smooth((channel(y)[2]-z)*6))
            row.append(m.add((x,y,z),c,(x*.56,y*.56)))
        if i:
            m.join(row,last,True)
        else:
            m.f.append(tuple(row))
        last=row
    boundary=[V(m.v[j]) for j in last]
    for k in range(1,10):
        row=[]
        for j in range(n):
            x,y,h=m.v[181*n+j]
            t=k/9
            f=1-.073*t**3+R(-.006,.006)
            z=h*(1-t)-t*(1.52+.21*sin(j*.12))+.06*sin(j*1.46+k)*sin(pi*t)
            c=mix(rgb('372619'),rgb('846047'),R(.12,.8))
            if k==1:
                c=rgb('414921')
            row.append(m.add((x*f,y*f,z),c,(j*.1,z*.55)))
        m.join(row,last,True)
        last=row
    center=m.add((0,0,-1.84),rgb('392920'))
    for j in range(n):
        m.f.append((last[j],last[j-1],center))
    data=m.data('Kokedama • forest floor','Loam')
    data.materials.append(bpy.data.materials['Gravel'])
    data.materials.append(bpy.data.materials['Wet basalt'])
    tint=data.color_attributes['Tint'].data
    uv=data.uv_layers.active.data
    for face in data.polygons:
        x,y,z=face.center
        chute=any(start-.05<y<start+run+.13 for start,run,h in falls[-3:])
        if chute and edge(x,y)<.34:
            face.material_index=3
            for i in face.loop_indices:
                j=data.loops[i].vertex_index
                q=data.vertices[j].co
                uv[i].uv=(q.x*.52,(q.y+q.z)*.47)
                tint[j].color=(.115,.255,.29,1)
        elif -15.23<y<16.98 and edge(x,y)<.13 and z<channel(y)[2]+.06 and face.normal.z>.2:
            face.material_index=2
            for i in face.loop_indices:
                q=data.vertices[data.loops[i].vertex_index].co
                uv[i].uv=(q.x*.5,q.y*.5)
    place('01 Ravine',data)
    return boundary

def stone(name,moss=True):
    m=Mesh()
    n=18
    tone=mix(rgb('897e72'),rgb('828784'),R(0,1))
    mosscol=mix(rgb('52712f'),rgb('96a73c'),R(0,1))
    angles=[j*tau/n+R(-.065,.065) for j in range(n)]
    radii=[R(.77,1.19) for _ in angles]
    tops=[R(-.18,.13) for _ in angles]
    skew=R(-.32,.32)
    for k,(z,r) in enumerate([(-1,.6),(-.77,.96),(-.16,1),(.44,1.01),(.78,.94),(.95,.78),(.99,.45),(1,.12)]):
        row=[]
        for j,a in enumerate(angles):
            s=r*radii[j]*R(.87,1.09)
            x=s*cos(a)+skew*z
            y=s*sin(a)
            h=z+tops[j]*r+R(-.055,.055)
            c=tone*(.69+.26*z+R(-.14,.25))
            if moss:
                c=mix(c,mosscol*R(.62,1.14),smooth((h-.27+.32*sin(3*a)+R(-.18,.15))*2.6))
            row.append(m.add((x,y,h),c,(x+.73*h,y+.5*h)))
        if k:
            m.join(last,row,True)
        else:
            m.f.append(tuple(reversed(row)))
        last=row
    m.f.append(tuple(last))
    return m.data(name,'Granite')

@lru_cache(None)
def scaled_stone(mesh,scale):
    if scale==1:
        return mesh
    result=mesh.copy()
    for loop in result.uv_layers.active.data:
        loop.uv*=scale
    return result

def rock(x,y,z,w,d,h,a=None,bare=False,collection='02 Crags'):
    if not bare and w>.23:
        pool=outcrops if max(w,h)>1.32 and abs(x)<12 and y<14 else scree
        return place(collection,pick(pool),(x,y,z),(w,d,h),R(0,tau) if a is None else a)
    scale=2**round(np.log2(max(w,d,h)))
    return place(collection,scaled_stone(pick(stones[bare]),scale),(x,y,z),(w,d,h),R(0,tau) if a is None else a)

def crags():
    global stones,outcrops,scree
    outcrops=scans('rock_moss_set_01')+scans('rock_moss_set_02')
    scree=scans('rock_moss_set_02',850)
    stones=[[stone('Velvet schist',True) for _ in range(10)],[stone('River stone',False) for _ in range(7)]]
    for x,y,z,w,d,h in [(3.8,6.7,1.74,3,2.36,2.09),(3,5.64,1.42,1.96,1.82,2.08),(2.1,5.3,1.08,1,1.4,1.84),(4.75,5.3,1.28,1.69,1.15,1.65),(5.87,6,1.49,1.27,1.64,1.8),(1.55,6.81,2.08,1.24,1.46,1.61)]:
        rock(x+.51,y+2.14,z,w*1.13,d*1.12,h,0)

    for i in range(450):
        x,y=R(-21,21),R(-8.5,18)
        if trail(x,y)[0]<2.45:
            continue
        if radius(x,y)>.98 or edge(x,y)<1.46 or (abs(x)<12.25 and y<5.25):
            continue
        s=R(.44,1.53)
        rock(x,y,height(x,y)-s*.26,s,s*R(.6,1.3),s*R(.44,1.08))
    for side in [-1,1]:
        for i in range(177):
            y=R(-14.85,16.55)
            cx,w,z=channel(y)
            s=R(.12,.57)*(1+.85*smooth((y-3)/3))
            x=cx+side*(w+R(-.28,.53)+.58*smooth((y-3)/2))
            if abs(y+6.1)<1.36 or trail(x,y)[0]<1.45:
                continue
            rock(x,y,max(min(height(x,y),z+.34),z)-.10*s,s,s*R(.71,1.38),s*R(.5,1.25),bare=i%5==0)
    wet=[]
    for m in stones[True][:4]:
        item=m.copy()
        item.name='Polished basalt'
        item.materials[0]=bpy.data.materials['Wet basalt']
        for v,color in zip(item.vertices,item.color_attributes['Tint'].data):
            r,g,b,a=color.color
            x,y,h=v.co
            lichen=smooth((h+.47*wave(x,y+len(wet))-.63)*2.8)
            color.color=(r*(.32+.07*lichen),g*(.52+.37*lichen),b*(.69-.38*lichen),a)
        wet.append(item)
    for i,ob in enumerate(group('02 Crags').objects):
        x,y,z=ob.location
        if ob.data.name.startswith('River stone') and edge(x,y)<.25 and y<6:
            ob.data=scaled_stone(wet[i%len(wet)],2**round(np.log2(max(ob.scale))))
    for j in range(260):
        y=R(-14.7,6.32)
        cx,w,z=channel(y)
        x=cx+w*pick([-1,1])*R(.03 if y<2 else .46,1.02)
        r=R(.09,.38)
        if abs(y+6.1)<2.5:
            r*=.71
        place('02 Crags',scaled_stone(pick(wet),2**round(np.log2(r))),(x,y,height(x,y)+r*.24),(r,r*.82,r*.68),R(0,tau))
    for y,run,h in falls:
        for i in range(11):
            cx,w,z=channel(y+run)
            s=R(.14,.36)
            x=cx+R(-1.08,1.08)*w
            wall=rock(x,y+run+.14,z-h*.53-.29,s,s*.86,h*.5+.14,bare=i%3==0)
            if h>1:
                wall.data=scaled_stone(wet[i%len(wet)],2**round(np.log2(h*.48)))
                wall.location.y+=.19
    rng=random.Random(472)
    for y,run,h in falls[:-3]:
        cx,w,z=channel(y+run)
        for lane in (-.87,-.48,.13,.58,.97):
            r=rng.uniform(.145,.28)
            mesh=scaled_stone(rng.choice(wet),.25)
            pos=(cx+lane*w,y+run*rng.uniform(.32,.76),z-.195)
            place('02 Crags',mesh,pos,(r,r*.87,rng.uniform(.19,.31)),rng.uniform(0,tau))
    for j in range(160):
        a=j*tau/160
        f=outline(a)*.972
        x,y=21.55*f*cos(a),.75+reach(sin(a))*f*sin(a)
        s=R(.21,.66)
        rock(x,y,R(-.88,-.42),s,s*.77,s*.61,a+pi*.5,True)

    for side in [-1,1]:
        for i in range(95):
            y=R(5.3,17)
            cx,w,z=channel(y)
            x=cx+side*(w+R(.75,10))
            s=min(R(.87,2.8),trail(x,y)[0]-.96,edge(x,y)+.28)
            if s<.63 or radius(x,y)>.92:
                continue
            ob=rock(x,y,height(x,y)-.45*s,s,s*.86,s*R(.62,1.18))
            ob.rotation_euler.x=R(-.37,.44)
    for x,y,z,w,d,h in [(4,6.4,1.48,3,1.93,2.28),(6.1,6.8,1.17,2.2,2,1.7),(2.2,6,1.27,1.61,1.32,1.72),
                        (-5,10.8,3.44,2.1,2.3,2.56),(-2.7,13.2,5.5,2.15,2.1,3.7),(3.45,13.1,6.6,2,1.77,3.71)]:
        rock(x,y,z,w,d,h,0)
    for i in range(90):
        x,y=R(7.2,17),R(4,13)
        s=min(trail(x,y)[0]-.99,R(.58,2.04))
        if s>.45 and radius(x,y)<.95:
            rock(x,y,height(x,y)-s*.21,s,s*.88,s*R(.74,1.17))
    for x,y,z,w,d,h in [(-2.97,8.02,1.13,.58,.57,1.06),(-1.14,7.7,.58,.45,.7,1.26),
                        (-1.85,10,2.85,.6,.89,1.16),(.04,13.76,7.09,.55,.91,.85)]:
        rock(x,y,z,w,d,h,.2)
    for x,y,s in [(-8.72,3.6,.8),(-8.44,4.5,.66),(-8.23,5,.89),(-7.98,5.7,.6),
                  (-7.65,6.5,.94),(-7.21,6.57,.61),(8.2,3.33,.78),(7.7,3.36,.7),
                  (-8.5,-12.4,.93),(-9.51,-12,.68),(-7.6,-12.9,.47),(9.1,-13,.72),
                  (10,-12.4,.64),(-2.5,-10.42,.53),(-3.4,-10,.34)]:
        if trail(x,y)[0]>s+1 and edge(x,y)>.18 and radius(x,y)<.96:
            rock(x,y,height(x,y)-s*.27,s,.93*s,.91*s)
    for y,x,s in [(-1,15.8,.88),(.3,15.54,1.17),(1.65,15.94,.87),(2.6,15.83,.67),
                  (3.45,16,1.03),(4.6,15.62,.72),(5.8,15.53,.83),(7,15.23,.74)]:
        for z in (1.7,3.26,4.31):
            if height(x+.44,y)>z-.66:
                rock(x,y,z,s,.98*s,.9*s)
    for x,y,z,w,d,h,a in [(3.85,5.65,1.92,2.45,1.52,1.94,.28),
                          (4.71,4.6,1.24,1.49,1.17,1.32,-.51),
                          (2.88,4.83,1.38,1.53,1.12,1.27,.92),
                          (6.18,5.32,1.34,1.64,1.27,1.32,.33),
                          (1.88,5.57,1.81,1.48,1.07,1.43,-.4),
                          (3.6,3.85,.59,1.12,.81,.87,.1)]:
        ob=rock(x,y,z,w,d,h,a)
        if x==3.85:
            ob.data=outcrops[3]
            ob.scale=(2.26,1.58,1.92)
        elif x==4.71:
            ob.data=outcrops[5]

def near_stones():
    from scans import stone_detail
    originals={mesh.name:mesh for mesh in outcrops}
    for ob in group('02 Crags').objects:
        name=ob.data.name.split('.')[0]
        if name not in originals:
            continue
        x,y,z=ob.location
        size=max(ob.scale)
        distance=trail(x,y)[0]
        if z>12 or (abs(x)>13 and distance>3 and abs(edge(x,y))>2.5):
            continue
        source=originals[name] if size>.72 and distance<2.5 else ob.data
        scale=2**round(np.log2(size))
        ob.data=stone_detail(source,scale)
