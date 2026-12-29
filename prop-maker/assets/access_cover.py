"""Static pressure-station access cover. Metres, +Y up, rear face at Z = 0.

One closed casting. Continue four flange corners to the smaller rectangular
core, run those rails through all five fins and the front bevel, then return
inside the seal to one gauge face. Cut each corner of the flange and rim
for UVs and continue those cuts along the fin stack. The gauge and screws
are printed or shallow detail. No movable parts, openings or buried caps.
"""
from geometry import FRONT, Kit
from patterns import fin_stack, panel_profile
from surface import Surface


def gauge_markings():
    cream, amber, red = "#E8EBCE", "#EAB04B", "#DE513C"
    def strip(x, y, w, h, color):
        return dict(kind="strip", center=(x,y), size=(w,h), bevel=.0006,
                    height=0, color=color, rough=.41)
    marks = [strip(0,.006,.158,.002,cream)]
    for i in range(-8,9):
        height = .014 if i%4 == 0 else .007
        marks.append(strip(i*.0097, .006 + height/2, .002, height,
                           red if i > 5 else cream))
    for i in range(12):
        marks.append(strip((i-7.5)*.0097,-.008,.0075,.014,amber))
    marks.extend([strip(.034,.004,.003,.041,red),
                  strip(-.052,-.036,.052,.003,cream),
                  strip(.065,-.036,.025,.003,amber)])
    for x in (-.099,.099):
        for y in (-.059,.059):
            marks.append(dict(kind="screw", center=(x,y), radius=.004,
                              angle=30, height=.0006, color="#BAC9C7", metal=.85))
    return marks


def build(*, count=5):
    kit = Kit("monitor", "Pressure station cover", unwrap=True)
    kit.palette("Gauge", {
        "case":dict(kind="paint",color="#245252",rough=.41,wear=.05),
        "cooler":dict(kind="metal",color="#597279",rough=.45),
        "edge":dict(kind="metal",color="#B2C6BE",rough=.33),
        "seal":dict(kind="rubber",color="#192328",rough=.73),
        "meter":dict(kind="glass",color="#17252B",rough=.29,span=(.222,.142),
                     details=gauge_markings())})
    body = kit.prop("AccessCover", "Wall monitor cover", "Gauge",
                    mount="wall", view=(.91,.43,-1))
    s = Surface()
    corners = (0,1,2,3)
    def ring(inset, z):
        w = .153 - inset
        return [(-w,inset,z), (w,inset,z), (w,.226-inset,z), (-w,.226-inset,z)]

    back = s.loop(ring(0,0))
    s.face(back,"case")
    root = panel_profile(s,back,FRONT,[
        (0,.005,"case"), (.002,.007,"edge"), (.012,.007,"case")], cuts=corners)
    end = fin_stack(s,root,ring(.003,-.007),FRONT,count=count,
                    lead=.006,pitch=.010,thickness=.004,
                    core="case",shoulder="cooler",edge="edge")
    meter = panel_profile(s,end,FRONT,[
        (0,.008,"case"), (.004,.012,"case"), (.018,.012,"case"),
        (.022,.016,"edge"), (.026,.016,"edge"), (.030,.012,"seal"),
        (.030,.002,"seal")], cuts=corners)
    s.face(meter,"meter",uv=[(0,0),(1,0),(1,1),(0,1)])
    s.finish(body)
    return kit
