"""Practice piece. The approved motion is one outward-swinging leaf.

Keep the plaster and cut stone in the wall. The opening goes through it.
Only the recessed boards and straps share the moving leaf's pivot.
"""
from geometry import Kit
from patterns import ArchedOpening


def build(arch=ArchedOpening(), *, leaf_name="Leaf"):
    kit = Kit("portal", "Arched passage")
    swatches = {
        "plaster":dict(kind="stone",color="#C9AD86",rough=.86),
        "sandstone":dict(kind="stone",color="#DDC79F",rough=.77),
        "limestone":dict(kind="stone",color="#F1E3BF",rough=.69),
        "shade":dict(kind="stone",color="#8E7657",rough=.83)}
    if leaf_name is not None:
        swatches.update(woodwork(arch))
    kit.palette("Entry",swatches)
    frame = kit.prop("Portal","Arched passage","Entry",view=(.42,.21,-1))
    arch.build(frame,leaf_name=leaf_name)
    return kit


def woodwork(arch):
    # U follows the vertical grain. The lock plate, screws and board joints
    # scale with the panel and do not break its outline.
    h,w = arch.panel_span
    u,v = h/2.048, w/.922
    r = min(u,v)
    timber = dict(kind="wood",color="#86472F",rough=.68,wear=.2)
    brass = dict(kind="metal",color="#C5853E",metal=.77,rough=.39)
    details = [dict(kind="line",along="u",offset=i*w/6,width=.007*v,height=-.0025*r)
               for i in range(-2,3)]
    for y in (-.80*u,.36*u):
        details.append(dict(kind="strip",center=(y,0),size=(.061*r,.89*v),bevel=.005*r,
                            height=.003*r,color="#323E3A",metal=.7,rough=.49))
        for i in (-2,-1,0,1,2):
            details.append(dict(kind="screw",center=(y,.19*i*v),radius=.011*r,height=.0038*r,
                                color=brass["color"],metal=.65))
    details.extend([
        dict(kind="strip",center=(-.18*u,-.36*v),size=(.18*r,.085*r),bevel=.015*r,
             height=.003*r,color="#373935",metal=.68),
        dict(kind="ring",center=(-.17*u,-.36*v),radius=.028*r,width=.012*r,height=.006*r,
             color=brass["color"],metal=.8)])
    return {
        "enamel":dict(kind="paint",color="#225653",metal=.19,rough=.48),
        "timber":timber, "brass":brass, "boards":dict(timber,span=(h,w),details=details)}
