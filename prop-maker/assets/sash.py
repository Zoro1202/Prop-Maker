"""A fixed two-light window for an exterior wall. The panes are opaque.

The trim, centre mullion and two rebates share one wall. Terminate both
pane loops on the flat frame. No sash, hinge or glass moves in this example.
"""
from geometry import FRONT, Kit
from patterns import panel_profile
from surface import Surface


def build(*, width=1.52, height=1.72):
    if min(width,height)<.8:
        raise ValueError("This trim needs at least .8 m in each direction")
    kit = Kit("sash","Recessed window")
    kit.palette("Window",{
        "wall":dict(kind="stone",color="#C7BFA8",rough=.85),
        "stone":dict(kind="stone",color="#EFE4C8",rough=.8),
        "trim":dict(kind="paint",color="#37625C",rough=.49),
        "highlight":dict(kind="paint",color="#709488",rough=.53),
        "seal":dict(kind="rubber",color="#192628",rough=.71),
        "pane":dict(kind="metal",color="#325366",metal=.56,rough=.22)})
    panel = kit.prop("Sash","Recessed window","Window",mount="wall",view=(.66,.3,-1))
    s = Surface()

    def rectangle(x0,x1,pad,z):
        return s.loop([(x0,pad,z),(x1,pad,z),(x1,height-pad,z),(x0,height-pad,z)])

    rear = rectangle(-width/2,width/2,0,0)
    s.face(rear,"wall")
    surround = panel_profile(s,rear,FRONT,[
        (0,.18,"wall"), (.115,.18,"wall"), (.115,.217,"stone"),
        (.13,.231,"stone"), (.173,.231,"stone"), (.182,.222,"stone"),
        (.182,.155,"stone"), (.196,.155,"trim")],cuts=(0,1,2,3))
    # Split the flat frame locally. Both panes reuse the four outer corners.
    a,b,c,d = surround
    side = width/2-.243
    left = rectangle(-side,-.037,.243,-.155)
    right = rectangle(.037,side,.243,-.155)
    l0,l1,l2,l3 = left
    r0,r1,r2,r3 = right
    for f in ([a,b,r0,l1],[a,l1,l0],[b,r1,r0],[d,c,r3,l2],[d,l2,l3],[c,r2,r3],
              [a,l0,l3,d],[b,r1,r2,c],[l1,r0,r3,l2]):
        s.face(f,"trim")
    for root in (left,right):
        glass = panel_profile(s,root,FRONT,[
            (0,.012,"trim"),(.01,.022,"highlight"),(.025,.022,"trim"),
            (.037,.01,"trim"),(.037,-.019,"seal"),(.044,-.019,"seal")],cuts=(0,1,2,3))
        s.face(glass,"pane")
    s.finish(panel)
    return kit
