"""A small print studio. Dimensions are in metres."""
from geometry import Kit, place, X, Y, Z


def build():
    kit=Kit("printshop","인쇄 공방 소품")
    kit.palette("Workshop",{
        "enamel":dict(kind="paint",color="#B8462F",rough=.41,metal=.28,wear=.23),
        "frame":dict(kind="paint",color="#214256",rough=.45,metal=.43,wear=.17),
        "rubber":dict(kind="rubber",color="#20272E",rough=.83,wear=.09),
        "zinc":dict(kind="metal",color="#AFB8B8",rough=.45,metal=.77),
        "black":dict(kind="metal",color="#343E4B",rough=.52),
        "ochre":dict(kind="paint",color="#FFB428",rough=.45,wear=.18),
        "oak":dict(kind="wood",color="#B67948",rough=.69,wear=.09),
        "lens":dict(kind="glass",color="#FFE4A6",rough=.26,relief=.06),
        "cream":dict(kind="paint",color="#E5DFCC",rough=.56,wear=.16),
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
    m.loft([station(*v) for v in ((.342,.54,.327),(.356,.55,.342),(.416,.66,.67),
            (.435,.68,.677),(.435,.68,.715),(.397,.639,.715),(.397,.639,.683),
            (.333,.529,.366))],["frame","frame","enamel","frame","frame","frame","enamel","enamel"])
    for side in (-1,1):
        m.box((.27*side,.3,0),(.063,.064,1.135),"frame",.006)
        for z in (-.435,.435):
            m.box((.282*side,.238,z),(.09,.146,.113),"frame",.013)
        for z in (-.368,.366):
            m.beam((.353*side,.334,z),(.421*side,.68,z),.038,.041,"frame",.003)
        m.box((side*.413,.648,0),(.01,.046,.326),"cream",.003)
    for z in (-.435,.435):
        m.rod((-.497,.183,z),(.497,.183,z),.027,"zinc",12)
    m.pipe([(-.282,.298,-.506),(-.282,.305,-.681),(-.282,.813,-1.155),
            (-.248,.863,-1.194),(.248,.863,-1.194),(.282,.813,-1.155),
            (.282,.305,-.681),(.282,.298,-.506)],.021,"frame",10)
    m.rod((-.219,.863,-1.194),(.219,.863,-1.194),.032,"rubber",14)
    for s in (-1,1):
        m.rod((s*.203,.863,-1.194),(s*.221,.863,-1.194),.033,"ochre",12)

    # Each tyre, recessed rim and hub is one continuous indexed shell. All four share data.
    wheel=m.part("WheelFL",(-.466,.183,-.435))
    wheel.lathe((0,0,0),X,[
        (-.078,.033,"zinc"),(-.059,.043,"zinc"),(-.059,.062,"ochre"),(-.027,.073,"frame"),
        (-.027,.108,"enamel"),(-.052,.119,"enamel"),(-.053,.137,"zinc"),
        (-.058,.159,"rubber"),(-.045,.183,"rubber"),(.045,.183,"rubber"),
        (.058,.159,"rubber"),(.053,.137,"rubber"),(.052,.119,"zinc"),
        (.027,.108,"enamel"),(.027,.073,"enamel"),(.059,.062,"frame"),
        (.059,.043,"ochre"),(.078,.033,"zinc")],20)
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
        m.box((0,y,-.285),(.868,height,.049),"enamel",.007)
        m.box((0,y+height*.18,-.329),(.69,.038,.055),"black",.006)
        m.box((0,y+height*.18,-.355),(.678,.021,.014),"zinc",.003)
        if not j:m.box((.317,y-.068,-.311),(.113,.049,.008),"cream")
    for side in (-1,1):
        m.pipe([(.465*side,.817,-.178),(.536*side,.817,-.178),(.536*side,.817,.178),
                (.465*side,.817,.178)],.014,"zinc",8)


def lamp(m):
    m.lathe((0,0,0),Y,[(0,.101,"rubber"),(.03,.105,"rubber"),(.103,.084,"ochre"),
            (.121,.085,"frame"),(.137,.066,"frame"),(.267,.066,"lens"),
            (.267,.084,"frame"),(.289,.084,"frame"),(.307,.061,"ochre")],16)
    m.pipe([(-.066,.278,0),(-.101,.317,0),(-.088,.403,0),(-.04,.426,0),
            (.04,.426,0),(.088,.403,0),(.101,.317,0),(.066,.278,0)],.008,"black",8)
    for s in (-1,1):
        for z in (-.048,.048):
            m.rod((s*.055,.118,z),(s*.055,.279,z),.005,"zinc",6)
    m.rod((0,.069,-.082),(0,.069,-.101),.021,"frame",10)


def rail(m):
    m.box((0,.325,-.026),(.667,.65,.052),"frame",.012)
    m.rod((0,.363,-.048),(0,.363,-.21),.149,"zinc",20)
    m.rod((0,.363,-.205),(0,.363,-.24),.202,"enamel",20)
    for j in range(3):
        m.ring((0,.363,-.086-.047*j),Z,.181,.026,"rubber",20,8)
    m.pipe([(.16,.45,-.181),(.22,.324,-.18),(.223,.15,-.157),(.266,.044,-.14)],
           .023,"rubber",10)
    m.rod((.251,.079,-.147),(.276,.031,-.135),.031,"ochre",10)
    for s in (-1,1):
        for y in (.067,.585):m.rod((s*.261,y,-.05),(s*.261,y,-.067),.019,"zinc",6)


def pendant(m):
    for x in (-.39,.39):
        m.box((x,-.019,0),(.129,.038,.13),"zinc",.005)
        m.rod((x,-.03,0),(x,-.233,0),.016,"black",8)
    m.box((0,-.239,0),(1.14,.072,.223),"frame",.014)
    m.box((0,-.285,0),(1.023,.061,.174),"lens",.018)
    for x in (-.537,.537):
        m.box((x,-.263,0),(.071,.11,.232),"ochre",.009)
