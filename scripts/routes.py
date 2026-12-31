from math import hypot, floor
from collections import defaultdict

entrance=(4,-15.7,.48)
fork=(5.7,-8.9,.29)
landing=(-4.72,-6.1,.31)
lookout=(10.65,7.2,1.88)
routes=[
    [entrance,(4.4,-13.6,.42),(5.9,-11.2,.35),fork],
    [fork,(8.45,-6.55,.32),(10.25,-4.1,.39),(11.6,-.8,.56),(11.4,2.5,.93),(10.35,5.1,1.53),lookout,(12.65,8.45,2.27),(13.56,6.23,2.01),(14.04,3.72,1.31),(13.48,1.36,.81),(11.6,-.8,.56)],
    [fork,(2.45,-7.94,.27),(-.85,-7.03,.26),landing],
    [landing,(-3.52,-3.92,.23),(-2.72,-1.42,.22),(-1.03,.54,.24),(1.6,1.44,.29),(4.91,1.74,.33),(7.55,.81,.39),(9.36,-1.47,.45),(10.25,-4.1,.39)],
    [(-10.03,-6.1,.31),(-11.93,-5.27,.39),(-12.29,-2.44,.65),(-11.14,.62,.86),(-10.61,3.48,1.32),(-9.02,5.99,1.82),(-7.63,7.74,2.28)],
    [(5.9,-11.2,.35),(8.25,-10.42,.48),(11.76,-8.15,.69),(13.92,-5.76,.78),(13.12,-2.89,.55),(11.6,-.8,.56)],
]
def samples(points):
    for i in range(len(points)-1):
        a,b,c,d=points[max(0,i-1)],points[i],points[i+1],points[min(len(points)-1,i+2)]
        count=int(hypot(c[0]-b[0],c[1]-b[1])*9)+1
        for k in range(count):
            t=k/count
            yield tuple(B+.5*t*(C-A+t*(2*A-5*B+4*C-D+t*(3*(B-C)+D-A))) for A,B,C,D in zip(a,b,c,d))
    yield points[-1]

paths=[list(samples(p)) for p in routes]
cells=defaultdict(list)
for path in paths:
    for p in path:
        x,y,z=p
        for i in range(floor(x-2.44),floor(x+2.44)+1):
            for j in range(floor(y-2.44),floor(y+2.44)+1):
                cells[i,j].append(p)

def trail(x,y):
    best=6.25
    level=0
    for a,b,h in cells.get((floor(x),floor(y)),()):
        dx,dy=x-a,y-b
        d=dx*dx+dy*dy
        if d<best:
            best=d
            level=h
    return best**.5,level
