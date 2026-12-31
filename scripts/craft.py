from valley import *

def slab(side,face,p,r,h,c,n):
    waves=[R(.964,1.036) for _ in range(n)]
    waves=[(waves[i-1]+2*w+waves[(i+1)%n])*.25+.021*sin(3*tau*i/n) for i,w in enumerate(waves)]
    for k,(t,s) in enumerate([(-.25,1.17 if h>.2 else 1.01),(.23,1.03),(.72,.98),(.92,1),(1,.982)]):
        row=[]
        for j in range(n+1):
            a=j*tau/n
            u=waves[j%n]*s
            q=p+direction(a)*(r*u)+Z*h*t
            row.append(side.add(q,rgb('70472c')*R(.55,1.35),(.8*r*a,t*h)))
        if k:
            side.join(last,row)
        else:
            side.f.append(tuple(reversed(row[:-1])))
        last=row
    face.f.append(tuple(face.add(side.v[j],c,((side.v[j][0]-p.x)/r*.47+.5,(side.v[j][1]-p.y)/r*.47+.5)) for j in row[:-1]))

def furniture():
    base=V((3.3,-2.57,height(3.3,-2.57)))
    legs,top=Mesh(),Mesh()
    for j in range(4):
        q=direction(j*pi*.5+.63)
        legs.tube([q*.69-Z*.15,q*.6+Z*.48],[.154,.125],rgb('805131'),10,.08)
    slab(legs,top,Z*.49,1.08,.16,rgb('c39a72'),66)
    collection='04 Council'
    for m,mat in [(legs,'Bark'),(top,'End grain')]:
        place(collection,m.data('Low table • '+mat,mat),base)
    for i in range(3):
        side,face=Mesh(),Mesh()
        slab(side,face,V(),.376,.427,rgb('b68b64'),26)
        for j in range(5):
            q=direction(j*tau/5)
            side.tube([q*.43-Z*.08,q*.31+Z*.17,q*.29+Z*.35],[.117,.094,.028],rgb('684222'),7)
        bark=side.data('Stool • fluted stump','Bark')
        seat=face.data('Stool • heartwood','End grain')
        for j in [i,i+3]:
            a=.16+j*tau/6+R(-.09,.09)
            x,y,_=base+direction(a)*R(1.85,1.97)
            for part in (bark,seat):
                place(collection,part,(x,y,height(x,y)-.008),angle=a)

def bridge():
    b=Mesh()
    c=rgb('a27950')
    for y in (-.64,.64):
        b.tube([(x,y,.16-.029*x*x) for x in np.linspace(-2.98,2.98,18)],[.126]*18,rgb('58422c'),9)
    for j in range(25):
        x=(j-12)*.233
        width=R(.102,.114)
        for i,y in enumerate([-1,-.97,.97,1]):
            Y=y*(R(.935,.963) if abs(y)==1 else R(.916,.943))
            row=[]
            for dx,dz in [(-.87,-.065),(-1,-.043),(-1,.036),(-.86,.059),(.86,.059),(1,.036),(1,-.043),(.87,-.065)]:
                X=x+width*dx
                z=.331-.029*X*X+dz+.007*sin(8*X+Y)
                row.append(b.add((X,Y,z),c*R(.79,1.21),(Y/1.8+j*.381966,(j%13+.5-dx*.426)/13)))
            if i:
                b.join(last,row,True)
            else:
                b.f.append(tuple(reversed(row)))
            last=row
        b.f.append(tuple(row))
        for y in [-.64,.64]:
            b.tube([(x,y,.36-.029*x*x),(x,y,.403-.029*x*x)],[.022,.019],rgb('49311d'),6)
    place('04 Crossing',b.data('Old cypress • footbridge','Timber'),(-7.4,-6.1,.163))

def trails():
    paving=Mesh()
    for path in paths:
        for j in range(3,len(path)-2,5):
            x,y,h=path[j]
            if R(0,1)<.14 or hypot(x-3.3,y+2.57)<2.43 or (abs(x+7.4)<3.28 and abs(y+6.1)<1.3):
                continue
            a=atan2(path[j+1][1]-y,path[j+1][0]-x)
            offset=direction(a+pi/2)*R(-.16,.16)
            a+=R(-.38,.38)
            width,length=R(.23,.396),R(.17,.257)
            color=mix(rgb('525b55'),rgb('a0aaa4'),R(.08,.85))
            shape=[R(.74,1.19) for _ in range(10)]
            for k,(scale,dz) in enumerate([(1,-.18),(1,.012),(.83,.038)]):
                row=[]
                for i in range(10):
                    b=tau*i/10
                    p=offset+(direction(a)*cos(b)*length+direction(a+pi/2)*sin(b)*width)*shape[i]*scale
                    X,Y=x+p.x,y+p.y
                    z=height(X,Y)+dz+R(-.008,.008)
                    row.append(paving.add((X,Y,z),color*(.56+.21*k),(X,Y)))
                if k:
                    paving.join(last,row,True)
                else:
                    paving.f.append(tuple(reversed(row)))
                last=row
            paving.f.append(tuple(last))
    place('04 Crossing',paving.data('Inset trail flags','Granite'))
