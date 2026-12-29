"""A small print studio. Dimensions, including relief profiles, are in metres."""
from math import hypot, tau
from geometry import Kit, place, X, Y, FRONT


def build():
    kit=Kit("printshop","인쇄 공방 소품")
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
        "coil":dict(rubber,span=(tau*.207,.116),details=[
            dict(kind="line",along="u",offset=y,width=.019,height=-.0046) for y in (-.0235,.0235)]),
        "cover":dict(paint,span=(.39,.39),details=[
            dict(kind="ring",radius=.169,width=.012,height=-.0025),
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
    cart(kit.prop("TypeCart","활자 운반 카트","Workshop","운반",view=(.84,.74,-1)))
    chest(kit.prop("InkChest","잉크 서랍장","Workshop","수납"))
    lamp(kit.prop("HandLamp","충전식 작업등","Workshop","조명",view=(.6,.32,-1)))
    rail(kit.prop("CordReel","벽걸이 전선 릴","Workshop","수납",mount="wall"))
    pendant(kit.prop("TaskBar","천장 작업등","Workshop","조명",mount="ceiling",view=(.6,-.68,-1)))
    kit.cluster("PrintCorner","공방 한쪽",[
        place("TypeCart",(-.51,0,-.87),-27),place("InkChest",(.78,0,-.42)),
        place("HandLamp",(.54,.98,-.42),-22),place("CordReel",(-.64,1.07,0)),
        place("TaskBar",(.27,2.35,-.54))],view=(.68,.49,-1),mount="wall")
    return kit


def cart(m):
    # A continuous section goes from the bottom, around the lip and into the pan.
    def station(w,z,y):
        cut=.039
        return [(x,y,v) for x,v in [(-w+cut,-z),(w-cut,-z),(w,-z+cut),(w,z-cut),
                (w-cut,z),(-w+cut,z),(-w,z-cut),(-w,-z+cut)]]
    sides=["side" if i in (2,6) else "enamel" for i in range(8)]
    m.loft([station(*v) for v in ((.342,.54,.327),(.356,.55,.342),(.416,.66,.67),
            (.435,.68,.677),(.435,.68,.715),(.397,.639,.715),(.397,.639,.683),
            (.333,.529,.366))],["frame","frame",sides,"frame","frame","frame","enamel","enamel"])
    for side in (-1,1):
        m.box((.27*side,.3,0),(.063,.064,1.135),"frame",.006)
        for z in (-.435,.435):
            m.box((.282*side,.238,z),(.09,.146,.113),"frame",.013)
        for z in (-.368,.366):
            m.beam((.353*side,.334,z),(.421*side,.68,z),.038,.041,"frame",.003)
    for z in (-.435,.435):
        m.rod((-.497,.183,z),(.497,.183,z),.027,"zinc",12)
    # The grip and its two collars share edge loops with the bent tube.
    left=[(-.282,.298,-.506),(-.282,.305,-.681),(-.282,.813,-1.155),
          (-.248,.863,-1.194),(-.221,.863,-1.194),(-.203,.863,-1.194)]
    m.pipe(left+[(-x,y,z) for x,y,z in reversed(left)],
           [.021]*4+[.033]*4+[.021]*4,
           ["frame"]*5+["ochre","rubber","ochre"]+["frame"]*4,12,up=Y,join_uv=True)

    # Each tyre, recessed rim and hub is one continuous indexed shell. All four share data.
    wheel=m.part("WheelFL",(-.466,.183,-.435))
    wheel.lathe((0,0,0),X,[
        (-.078,.033,"zinc"),(-.059,.043,"zinc"),(-.059,.062,"ochre"),(-.027,.073,"frame"),
        (-.027,.108,"enamel"),(-.052,.119,"enamel"),(-.053,.137,"zinc"),
        (-.058,.159,"rubber"),(-.045,.183,"rubber"),(.045,.183,"tread"),
        (.058,.159,"rubber"),(.053,.137,"rubber"),(.052,.119,"zinc"),
        (.027,.108,"enamel"),(.027,.073,"enamel"),(.059,.062,"frame"),
        (.059,.043,"ochre"),(.078,.033,"zinc")],20,join_uv=True)
    m.part("WheelFR",(.466,.183,-.435),like=wheel)
    m.part("WheelRL",(-.466,.183,.435),like=wheel)
    m.part("WheelRR",(.466,.183,.435),like=wheel)


def chest(m):
    for x in (-.423,.423):
        for z in (-.226,.226):
            m.box((x,.062,z),(.086,.124,.084),"black",.008)
    m.box((0,.512,0),(.959,.832,.568),"frame",.018)
    m.box((0,.943,0),(1.026,.074,.639),"oak",.013)
    for j,(y,height) in enumerate(((.265,.257),(.503,.183),(.697,.163),(.844,.103))):
        m.box((0,y,-.285),(.868,height,.049),"enamel",.007,
              face_mats={"-Z":"label"} if j==0 else None)
        m.box((0,y+height*.18,-.331),(.69,.038,.062),"black",.006,face_mats={"-Z":"trim"})
    for side in (-1,1):
        m.pipe([(.465*side,.817,-.178),(.536*side,.817,-.178),(.536*side,.817,.178),
                (.465*side,.817,.178)],.014,"zinc",8)


def lamp(m):
    m.lathe((0,0,0),Y,[(0,.101,"rubber"),(.03,.105,"rubber"),(.103,.084,"ochre"),
            (.121,.085,"frame"),(.137,.066,"frame"),(.267,.066,"lens"),
            (.267,.084,"frame"),(.289,.084,"frame"),(.307,.061,"ochre")],16,join_uv=True)
    m.pipe([(-.066,.278,0),(-.101,.317,0),(-.088,.403,0),(-.04,.426,0),
            (.04,.426,0),(.088,.403,0),(.101,.317,0),(.066,.278,0)],.008,"black",8)
    for s in (-1,1):
        for z in (-.048,.048):
            m.rod((s*.055,.118,z),(s*.055,.279,z),.005,"zinc",6)
    m.rod((0,.069,-.082),(0,.069,-.101),.021,"frame",10)


def rail(m):
    m.box((0,.325,-.026),(.667,.65,.052),"frame",.012,face_mats={"-Z":"plate"})
    # The shoulder, coil and front flange are a single silhouette. The two
    # shallow grooves are sampled only across the outside of the coil.
    m.lathe((0,.363,0),FRONT,[
        (.049,.149,"zinc"),(.058,.149,"zinc"),(.061,.186,"rubber"),
        (.075,.207,"rubber"),(.191,.207,"coil"),(.204,.189,"rubber"),
        (.205,.202,"enamel"),(.232,.202,"enamel"),(.24,.195,"enamel")],
        20,join_uv=True,caps=(None,"cover"))
    m.pipe([(.16,.45,-.181),(.22,.324,-.18),(.223,.15,-.157),
            (.249,.083,-.148),(.253,.075,-.146),(.276,.031,-.135)],
           [.023]*4+[.031]*2,["rubber"]*4+["ochre"]*2,10,join_uv=True)


def pendant(m):
    for x in (-.39,.39):
        m.box((x,-.019,0),(.129,.038,.13),"zinc",.005)
        m.rod((x,-.03,0),(x,-.233,0),.016,"black",8)
    m.box((0,-.239,0),(1.14,.072,.223),"frame",.014)
    m.box((0,-.285,0),(1.023,.061,.174),"lens",.018)
    for x in (-.537,.537):
        m.box((x,-.263,0),(.071,.11,.232),"ochre",.009)
