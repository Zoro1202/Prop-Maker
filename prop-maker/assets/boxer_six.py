"""Air-cooled racing flat-six, in metres. This is a static exterior game prop.

Six cylinder axes are parallel to X. The crank runs along Z. The banks are
offset by 18 mm. Each barrel connects two open seats, one on the case and
one on the common head. The head's other edges feed the throttle plates,
header flanges and rocker covers. The crank, belt and fan share the case.
All named materials become one atlas. No user-supplied artwork is needed.
"""
from math import cos, sin, tau

from geometry import Kit
from patterns import fin_stack, transition_2to1
from surface import Surface

from boxer_drive import CRANK, drive
from boxer_headers import headers
from boxer_output import output
from boxer_induction import induction, return_lines
from boxer_rockers import rocker
from boxer_timing import timing


PITCH = .140
STAGGER = .009


def _palette():
    def metal(color,rough,amount=.83,wear=.04):
        return dict(kind="metal",color=color,rough=rough,metal=amount,wear=wear)

    return {
        "cast":metal("#5B6063",.51,.69,.11),
        "alloy":metal("#9DA29E",.40,.79),
        "finEdge":metal("#C5C8C6",.35,.79),
        "polished":metal("#E2E3DF",.205,.93),
        "silver":metal("#C9CBCB",.31,.84,.025),
        "steel":metal("#797E83",.33,.82),
        "shadow":metal("#373D43",.48,.58),
        "dark":metal("#161A1D",.59,.26),
        "bronze":metal("#956646",.36),
        "brass":metal("#C19454",.31),
        "gold":metal("#D5AD69",.31),
        "pipe":dict(metal("#B6A899",.323,.82,.055),relief=.21),
        "straw":metal("#A37849",.36),
        "blued":metal("#6E6370",.33),
        "weld":metal("#C8B69F",.39),
        "intake":dict(metal("#3D4145",.30,.81,.025),relief=.33),
        "rail":metal("#202628",.34,.70),
        "black":metal("#303236",.34,.65),
        "red":dict(kind="paint",color="#AA2112",metal=.19,rough=.315,wear=.058),
        "rubber":dict(kind="rubber",color="#202225",rough=.72,wear=.027),
        "belt":dict(kind="rubber",color="#2D2D2D",rough=.69,wear=.05),
        "gasket":dict(kind="rubber",color="#4E3330",rough=.8,wear=.06),
        "lead":dict(kind="rubber",color="#232325",rough=.5,wear=.034),
        "cap":dict(metal("#808689",.48,.71),span=(.069,.14),details=[
            dict(kind="screw",center=(x,y),radius=.0052,height=.0015,
                 color="#DBD6C9",metal=.82,angle=30)
            for x in (-.023,.023) for y in (-.054,.054)] + [
            dict(kind="line",along="v",offset=x,width=.004,height=.0015)
            for x in (-.009,0,.009)]),
        "sump":dict(metal("#62696C",.55,.67),span=(.155,.043),details=[
            dict(kind="line",along="v",offset=.018*i,width=.005,height=.0024)
            for i in range(-3,4)])}


def _cylinder(s, port, sign, z, x, direction):
    """Turn four outer corners into eight flats, then sixteen round rails."""
    def flange(x,w,h,c):
        return s.loop((sign*x,CRANK+v,z+u) for u,v in (
            (-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),
            (w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)))

    s.seam(port,closed=True)
    rim=flange(x,.064,.067,.024)
    transition_2to1(s,port,rim,"cast")
    for delta,w,h,c,material in ((.003,.064,.067,.024,"gasket"),(.007,.064,.067,.024,"alloy"),
                                  (.009,.062,.065,.023,"steel")):
        nxt=flange(x+direction*delta,w,h,c)
        s.bridge(rim,nxt,material,cut=0)
        rim=nxt
    s.seam(rim,closed=True)
    core=s.loop((sign*(x+direction*.009),CRANK+.046*sin(a),z+.046*cos(a))
                for a in ((i-4.5)*tau/16 for i in range(16)))
    transition_2to1(s,rim,core,"shadow")
    return core


def _barrel(s, block, head, sign, z):
    root=_cylinder(s,block,sign,z,.095,1)
    end=_cylinder(s,head,sign,z,.208,-1)
    outer=[(sign*.104,CRANK+.067*sin(a),z+.066*cos(a))
           for a in ((i-4.5)*tau/16 for i in range(16))]
    rim=fin_stack(s,root,outer,(sign,0,0),count=8,lead=.0085,pitch=.0108,thickness=.0038,
                  core="shadow",shoulder="alloy",edge="finEdge",cuts=(0,4,8,12))
    s.bridge(rim,end,"shadow",cut=0,smooth=True)


def _rear_cover(s, rim, sign):
    """Finish each rear casting with a gasket and a recessed service plate."""
    z=s.verts[rim[0]][2]
    s.seam(rim,closed=True)
    for d,w,mat in (
        (.004,0,"cast"),(.006,.002,"alloy"),(.008,.002,"shadow"),
        (.009,.004,"gasket"),(.021,.004,"cast"),(.024,.007,"silver"),
        (.024,.011,"steel"),(.021,.014,"cast")):
        nxt=s.loop((sign*x,y,z+d) for x,y in [
            (.208+w,.132+w),(.216+w,.123+w),(.302-w,.123+w),
            (.302-w,.285-w),(.216+w,.285-w),(.208+w,.276-w)])
        s.bridge(rim,nxt,mat,cut=1)
        rim=nxt
    s.seam(rim,closed=True)
    s.face(rim,"cap")


def _head(s, rows, front, sign, terminals):
    # Each of the three main strips along Z serves two neighboring sockets.
    def section(z):
        return s.loop((sign*x,y,z) for x,y in (
            (.208,.132),(.216,.123),(.302,.123),(.302,.285),(.216,.285),(.208,.276)))

    centers=[i*PITCH+sign*STAGGER for i in (-1,0,1)]
    sections=[section(k*PITCH+sign*STAGGER) for k in (-1.5,-.5,.5,1.5)]
    top,bottom=[],[]
    lower,upper=(2,3) if sign>0 else (7,6)
    for i,(a,b) in enumerate(zip(sections,sections[1:])):
        s.bridge(a,b,"cast",skip=(1,2,3,5))
        for j in (0,1,4,5):
            s.seam([a[j],b[j]])
        top.append([a[4],a[3],b[3],b[4]])
        bottom.append([a[1],a[2],b[2],b[1]])
        p,q=rows[i:i+2]
        _barrel(s,[p[lower],q[lower],q[upper],p[upper]],[a[0],b[0],b[5],a[5]],
                sign,centers[i])
    timing(s,sections[0],[front[lower],rows[0][lower],rows[0][upper],front[upper]],sign)
    _rear_cover(s,sections[-1],sign)
    guides,outlet=induction(s,top,sign)
    headers(s,bottom,sign)
    outer=[a[2] for a in sections]+[a[3] for a in reversed(sections)]
    s.seam(outer,closed=True)
    rocker(s,outer,sign,terminals,guides)
    return outlet


def _oil_pan(s,rim):
    # Carry the two side rails and the case split down to a flanged sump.
    s.seam(rim,closed=True)
    for y,w,length,mat in [
        (.098,.067,.199,"alloy"),(.094,.070,.197,"cast"),(.076,.071,.187,"cast"),
        (.068,.066,.176,"shadow"),(.065,.079,.180,"steel"),(.060,.081,.181,"cast"),
        (.057,.081,.181,"gasket"),(.054,.082,.182,"alloy"),(.048,.082,.182,"silver"),
        (.045,.078,.178,"steel"),(.006,.073,.152,"sump"),(0,.068,.147,"alloy")]:
        nxt=s.loop((xx,y,k*length) for xx,ks in (
            (-w,(-1,-1/3,1/3,1)),(w,(1,1/3,-1/3,-1))) for k in ks)
        s.bridge(rim,nxt,mat)
        for j in (0,3,4,7):
            s.seam([rim[j],nxt[j]])
        rim=nxt
    s.seam(rim,closed=True)
    for k in range(3):
        s.face([rim[k],rim[k+1],rim[6-k],rim[7-k]],"steel")


def _case(prop):
    s=Surface()
    def ring(z,stagger=0):
        return s.loop((x,y,z+(stagger if x>0 else -stagger)) for x,y in (
            (-.066,.104),(.066,.104),(.095,.123),(.095,.285),(.066,.304),
            (-.066,.304),(-.095,.285),(-.095,.123)))

    front,rear=ring(-.235),ring(.235)
    rows=[ring(k*PITCH,STAGGER) for k in (-1.5,-.5,.5,1.5)]
    for a,b in ((front,rows[0]),(rear,rows[-1])):
        s.bridge(a,b,"alloy",cut=0,skip=(2,6) if a is front else ())
        s.seam(a,closed=True)
        s.seam(b,closed=True)
    for a,b in zip(rows,rows[1:]):
        s.bridge(a,b,"cast",skip=(0,2,4,6))
        for j in range(8):
            s.seam([a[j],b[j]])
    _oil_pan(s,[r[0] for r in rows]+[r[1] for r in reversed(rows)])
    output(s,rear)
    packs,regulator=drive(s,front,[[r[i] for r in rows] for i in (5,4)])
    rails={sign:_head(s,rows,front,sign,packs[sign]) for sign in (1,-1)}
    return_lines(s,regulator,rails)
    s.finish(prop)


def build():
    kit=Kit("boxer-six","Air-cooled boxer six")
    kit.palette("Powertrain",_palette())
    engine=kit.prop("BoxerSix","Boxer six","Powertrain",view=(.78,.48,-1))
    _case(engine)
    return kit
