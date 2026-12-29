"""A small print studio. Dimensions, including relief profiles, are in metres."""
from math import hypot, tau
from geometry import Kit, place, X
from printshop_cart import body
from printshop_chest import chest
from printshop_lights import lamp, pendant
from printshop_reel import COVER_RADIUS, rail


def build():
    kit=Kit("printshop","Print studio props",unwrap=True)
    paint=dict(kind="paint",color="#B8462F",rough=.41,metal=.28,wear=.23)
    frame=dict(kind="paint",color="#214256",rough=.45,metal=.43,wear=.17)
    rubber=dict(kind="rubber",color="#20272E",rough=.83,wear=.09)
    black=dict(kind="metal",color="#343E4B",rough=.52)
    kit.palette("Workshop",{
        "enamel":paint, "frame":frame, "rubber":rubber, "black":black,
        "zinc":dict(kind="metal",color="#AFB8B8",rough=.45,metal=.77),
        "ochre":dict(kind="paint",color="#FFB428",rough=.45,wear=.18),
        "oak":dict(kind="wood",color="#B67948",rough=.69,wear=.09),
        "lens":dict(kind="glass",color="#FFE4A6",rough=.26,relief=.06),
        # Only the mapped faces receive these details. The other sides keep the base tile.
        "plate":dict(frame,span=(.643,.626),details=[
            dict(kind="screw",center=(x,y),radius=.019,height=.0028,angle=angle,
                 color="#B9C2BD",metal=.81,rough=.36)
            for x,y,angle in ((-.261,-.258,30),(.261,-.258,65),(-.261,.26,121),(.261,.26,8))]),
        "cord":dict(rubber,color="#303A45",rough=.41,relief=.38,wear=.04),
        "cover":dict(paint,span=(2*COVER_RADIUS,2*COVER_RADIUS),details=[
            dict(kind="ring",radius=COVER_RADIUS-.026,width=.012,height=-.0025),
            dict(kind="ring",radius=.055,width=.014,height=.0028),
            dict(kind="screw",radius=.027,height=.003,angle=27,
                 color="#BCC5BE",metal=.8,rough=.37)]),
        "tread":dict(rubber,span=(tau*.183,.09),details=[
            dict(kind="line",along="u",offset=y,width=.008,height=-.0016) for y in (-.018,.018)]),
        "trim":dict(black,span=(.678,.026),details=[
            dict(kind="strip",size=(.67,.021),bevel=.003,height=.0015,
                 color="#B4C2C0",metal=.76,rough=.38)]),
        "label":dict(paint,span=(.854,.243),details=[
            dict(kind="strip",center=(.317,-.068),size=(.113,.049),height=.0006,
                 bevel=.003,color="#E5DFCC",metal=0,rough=.56)]),
        "side":dict(paint,span=(1.242,hypot(.328,.06)),details=[
            dict(kind="strip",center=(0,.123),size=(.326,.046),height=.0008,
                 bevel=.003,color="#E5DFCC",metal=0,rough=.56)]),
    })
    cart(kit.prop("TypeCart","Type cart","Workshop","Transport",view=(.84,.74,-1)))
    chest(kit.prop("InkChest","Ink cabinet","Workshop","Storage"))
    lamp(kit.prop("HandLamp","Rechargeable work light","Workshop","Lighting",view=(.6,.32,-1)))
    rail(kit.prop("CordReel","Wall-mounted cable reel","Workshop","Storage",mount="wall",view=(1.1,.53,-1)))
    pendant(kit.prop("TaskBar","Overhead work light","Workshop","Lighting",mount="ceiling",view=(.6,-.68,-1)))
    kit.cluster("PrintCorner","Print studio corner",[
        place("TypeCart",(-.51,0,-.87),-27),place("InkChest",(.78,0,-.42)),
        place("HandLamp",(.54,.98,-.42),-22),place("CordReel",(-.64,1.07,0)),
        place("TaskBar",(.27,2.35,-.54))],view=(.68,.49,-1),mount="wall")
    return kit


def cart(m):
    # Plan the five rigid bodies before building the first surface.
    wheel=m.part("WheelFL",(-.466,.183,-.435),joint=("rotate",X))
    m.part("WheelFR",(.466,.183,-.435),like=wheel)
    m.part("WheelRL",(-.466,.183,.435),like=wheel)
    m.part("WheelRR",(.466,.183,.435),like=wheel)
    body(m)
    # Each tyre, recessed rim and hub is one continuous indexed shell. All four share data.
    wheel.lathe((0,0,0),X,[
        (-.078,.033,"zinc"),(-.059,.043,"zinc"),(-.059,.062,"ochre"),(-.027,.073,"frame"),
        (-.027,.108,"enamel"),(-.052,.119,"enamel"),(-.053,.137,"zinc"),
        (-.058,.159,"rubber"),(-.045,.183,"rubber"),(.045,.183,"tread"),
        (.058,.159,"rubber"),(.053,.137,"rubber"),(.052,.119,"zinc"),
        (.027,.108,"enamel"),(.027,.073,"enamel"),(.059,.062,"frame"),
        (.059,.043,"ochre"),(.078,.033,"zinc")],20,join_uv=True)
    # Separate the two hub faces, dish and tread. The long cut faces the floor.
    for k in (0, 2, 3, 4, 6, 8, 9, 11, 13, 14, 15, 17):
        wheel.seam(range(k*20,(k+1)*20), closed=True)
    wheel.seam(range(10,18*20,20))
